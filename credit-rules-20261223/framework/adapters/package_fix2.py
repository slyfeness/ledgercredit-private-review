from pathlib import Path
import csv,json,os,re,shutil,sys
output=Path("delivery")
speed=output/"SPEED_V2/GPU_GO2_FIX2"
wire=output/"WIRING_DUMP_V2"
fast=output/"FAST_PIPE"
prior=Path(os.environ["f"])
root=Path.cwd()

def copy(source,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,dest)

def load(path):
    return json.loads(path.read_text())

def jsonlines(path):
    return [json.loads(s) for s in path.read_text().splitlines()] if path.exists() else []

def source_excerpt(file,start,end):
    path=Path("work/verl-agent")/file
    lines=path.read_text().splitlines()
    return ['```']+[f"{i} {lines[i-1]}" for i in range(start,end+1)]+['```']

for p in Path("code").iterdir():
    if p.suffix in (".py",".sh",".yaml") and not p.name.startswith("fast_"):
        copy(p,speed/"CODE"/p.name)
for n in ["CW-POSPAD.patch","AUDIT.patch","CPU.json","DIAG_INPUTS.sha256","ORIGINAL_PADMASK.sha256"]:
    copy(Path("proof")/n,speed/n)
for p in Path("proof/ENV").glob("*.sha256"):
    copy(p,speed/"ENV"/p.name)
path=prior/"patch/files.json"
pad=load(path)
import hashlib
for row in pad:
    assert hashlib.sha256(Path(row["path"]).read_bytes()).hexdigest()==row["after"]
copy(prior/"patch/QWEN35-PADMASK.patch",speed/"PADMASK.patch")
(speed/"HASHES.md").write_text(Path("proof/HASHES.md").read_text()+"\n"+Path("proof/POSPAD_SHA.md").read_text()+
    "\n## PADMASK 复查\n\n"+"\n".join(f'- `{r["path"]}` · `{r["after"]}`' for r in pad)+"\n")
for name in ["gpu-idle-final.json","job-final.txt","steps-final.txt","lifecycle.txt","TERMINAL.json"]:
    p=Path("logs")/name
    if p.exists():copy(p,speed/"LOGS"/p.name)
gate_only="--gate-only" in sys.argv
terminal={"reason":"验收批次已结束，正式测速运行中"} if gate_only else load(Path("logs/TERMINAL.json"))
cpu=load(Path("proof/CPU.json"))
header=["|任务|步骤|总计秒|生成 ID|位置对齐|Δlogp 均值|P95|最大|",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
overall={}
phase_rows=[]
for status_path in sorted(Path("cases/gate" if gate_only else "cases").rglob("STATUS.json")):
    case=status_path.parent
    label=str(case.relative_to("cases"))
    dest=(wire if case.parent.name.startswith("WIRE-") else fast if "fast" in case.parts else speed)/"CASES"/label
    known={"STATUS.json","STEP","START","RESOLVED_CONFIG.yaml","LAUNCH.json","gpu.csv",
           "judge-events.jsonl","cw-advantage-input.json","input-check.json","DUMP_DONE.json","GPU_CONFIG.json","CONFIG.json",
           "rollout-receipts.jsonl","metrics.jsonl","delta-pre-update.jsonl"}
    for p in case.iterdir():
        if p.name in known or re.fullmatch(r'(?:sync-\d+\.jsonl|mtp-\d+\.jsonl|delta-\d+\.json|trajectory-\d+\.json)',p.name):
            assert p.stat().st_size<50_000_000
            copy(p,dest/p.name)
    raw=case/"train.raw"
    text=raw.read_text(errors="replace") if raw.exists() else ""
    log=[]
    for line in text.splitlines():
        line=re.sub(r"\x1b\[[0-9;]*m","",line)
        if len(line)>1000 or any(x in line for x in ["Golden answers:","Solution string:","overrides:"]):
            continue
        if re.search(r'(?:[A-Za-z]+Error:|step:[0-9]+|CW_POSPAD_PREFLIGHT_PASS_NO_UPDATE|SAMPLING_DONE|out of memory)',line):
            log.append(line)
    settings=[]
    for line in text.splitlines():
        if "server_args=ServerArgs(" in line:
            settings.append(dict(re.findall(r"\b(random_seed|tp_size|mem_fraction_static|disable_radix_cache|chunked_prefill_size|context_length|max_running_requests)=([^, ]+)",line)))
    if settings:
        (dest/"SGLANG_CONFIG.json").write_text(json.dumps(settings,indent=2)+"\n")
    if log:(dest/"TRAIN_EXCERPT.log").write_text("\n".join(list(dict.fromkeys(log))[-60:])+"\n")
    current=load(status_path)
    receipts={r['step']:r for r in jsonlines(case/'rollout-receipts.jsonl')}
    metrics={r['step']:r for r in jsonlines(case/'metrics.jsonl')}
    deltas={r['step']:r for r in jsonlines(case/'delta-pre-update.jsonl')}
    deltas.update({r['step']:r for r in map(load,case.glob('delta-*.json'))})
    peak={}
    if (case/"gpu.csv").exists():
        with (case/"gpu.csv").open() as handle:
            for row in csv.reader(handle):
                if len(row)==3 and row[2].strip().isdigit():
                    card=row[1].strip()
                    peak[card]=max(peak.get(card,0),int(row[2]))
    judges=jsonlines(case/"judge-events.jsonl")
    tries=[one for call in judges for one in call["attempts"]]
    judge_stats={"requests":len(tries),"request_failures":sum("request_exception_type" in t for t in tries),
                 "parser_failures":sum(not ok for call in judges for ok in call["parse_success"]),
                 "fallback_zero":sum(call["fallback_zero"] for call in judges)} if judges else None
    overall[label]=dict(status=current,alignment=receipts,metrics=metrics,delta=deltas,gpu_peak_mib=peak,judge=judge_stats)
    for step,metric in metrics.items():
        phase_rows.append({"case":label,"step":step,"phase_seconds":metric["timings"],"peak_mib":peak,
                           "mean_rounds":metric["mean_rounds"],"mean_generated_tokens":metric["mean_generated_tokens"],
                           "at_cap":metric["cap_count"],"valid_actions":metric["valid_action_count"],
                           "calls":metric["call_count"],"nonzero_rewards":metric["nonzero_rewards"],
                           "trajectories":metric["trajectories"],"judge":judge_stats})
    if not receipts:
        header.append(f"|{label}|—|—|—|—|—|—|—|")
    for step,receipt in receipts.items():
        delta=deltas.get(step,metrics.get(step,{}).get('logprob',{}))
        pos=receipt['position']
        vals=['—' if k not in delta else f"{delta[k]:.6f}" for k in ['mean','p95','max']]
        wall=metrics.get(step,{}).get('timings',{}).get('step')
        header.append(f"|{label}|{step}|{wall if wall is not None else '—'}|{receipt['matched_ids']}/{receipt['native_ids']}|{pos['rows']} 条，{pos['misaligned_tokens']} 错位|"+'|'.join(vals)+'|')
(speed/"MEASUREMENTS.json").write_text(json.dumps(overall,indent=2,ensure_ascii=False)+"\n")
(speed/"PHASES.json").write_text(json.dumps(phase_rows,indent=2)+"\n")
gate=next((x for n,x in overall.items() if n.startswith("gate/") and 1 in x['delta']),None)
replay="首次 GPU 验收未产生 logprob 读数。"
gate_detail=""
if gate:
    r=gate['delta'][1]
    aligned=gate["alignment"][1]
    assert aligned["native_ids"]==aligned["matched_ids"]==r["generated"]
    assert aligned["position"]["rows"]==128 and aligned["position"]["misaligned_tokens"]==0
    gate_detail=f"验收采样 {aligned['rollout_wall_s']:.3f} 秒，{aligned['calls']} 轮，达到单次生成上限 {aligned['at_generation_cap']} 轮。未注册工具名 {r['unknown']}/{r['named']}。"
    replay=f"第 1 步更新前验收{'通过' if r['accepted'] else '未通过'}，均值 {r['mean']:.6f}，P95 {r['p95']:.6f}，最大 {r['max']:.6f}。"
gi=[
 '# GiGPO 位置路径排查','',
 '冻结启动配置选择 vLLM。纯文本观测在 rollout_loop.py 中按 attention_mask 建立从 0 开始的位置，补齐在 prompt 左侧。vLLM 的响应 ID 和原生长度掩码由左到右填入，位置张量从末尾 prompt 位置连续加 1。有效位置与响应对齐。三轴分支仅扩展同一增量。保留 GiGPO 源码。','',
 *source_excerpt("agent_system/multi_turn_rollout/rollout_loop.py",153,161),'',
 *source_excerpt("verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py",361,378),''
]
(speed/"GI_POSITION.md").write_text("\n".join(gi)+"\n")
report=["# GPU_GO2_FIX2","",replay,"",
        f"CPU 历史回放位置对齐 {cpu['old_aligned']}/128 → {cpu['patched_aligned']}/128，覆盖 {cpu['valid_tokens']:,} 个有效 token。Qwen3.5 小模型右补齐有效 logits 最大差 {cpu['fixture_old_max']:.9g} → {cpu['fixture_patched_max']:.9g}。","",
        "CW-POSPAD 只把三轴响应位置改成右补齐。GiGPO 的 vLLM 路径响应位置已与 ID 和 mask 对齐。PADMASK 校验通过。算法 18 项哈希保持一致。","",
        *header,"",gate_detail,"",
        "GPU 门槛应用于 CW GRPO 4B 的第 1 步，绝对差按生成 token 汇总。验收批次在旧策略重算后退出，未进入参数更新。原四个采样副本种子和 16 题 × 8 条均复用。","",
        f"控制程序终态 `{terminal['reason']}`。","",
        "[补丁](CW-POSPAD.patch) · [前后哈希](HASHES.md) · [CPU 记录](CPU.json) · [GiGPO 源码证据](GI_POSITION.md) · [机器可读读数](MEASUREMENTS.json) · [作业及退场核验](LOGS/)"]
(speed/"REPORT.md").write_text("\n".join(report)+"\n")
