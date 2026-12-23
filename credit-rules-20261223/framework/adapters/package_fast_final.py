"""Collect FAST_FINAL timings, gates, current configurations and one-batch exports."""
from collections import Counter, defaultdict
import csv
import json
import re
import shutil
from pathlib import Path

root=Path.cwd()
out=root/"delivery/SPEED_V2/FAST_FINAL"
out.mkdir(parents=True,exist_ok=True)
exit_data=json.loads((root/"logs/FAST_FINAL_EXIT.json").read_text())
decision_file=root/"proof/FAST_FINAL_DECISIONS.json"
decisions=json.loads(decision_file.read_text()) if decision_file.exists() else []
stats={}

def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

def copy(path,directory):
    if path.is_file():
        directory.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,directory/path.name)

def chunk_jsonl(src,directory):
    if not src.is_file():
        return
    directory.mkdir(parents=True,exist_ok=True)
    with src.open("rb") as rows:
        part=1
        buffer=bytearray()
        for row in rows:
            assert len(row)<15_000_000
            if len(row)+len(buffer)>15_000_000:
                (directory/f"{src.stem}-{part:03d}.jsonl").write_bytes(buffer)
                part+=1
                buffer.clear()
            buffer+=row
        if buffer:
            (directory/f"{src.stem}-{part:03d}.jsonl").write_bytes(buffer)

def judges(path):
    groups=defaultdict(list)
    for event in lines(path):
        groups[event["step"]].append(event)
    result={}
    for step, rows in groups.items():
        calls=[a for row in rows for a in row["attempts"]]
        result[step]={"tasks":len(rows),"requests":len(calls),
                      "failures":sum("request_exception_type" in a for a in calls),
                      "parse_failures":sum(not ok for row in rows for ok in row["parse_success"]),
                      "fallback_zero":sum(bool(row["fallback_zero"]) for row in rows),
                      "seconds":max(a["start"]+a["seconds"] for a in calls)-min(a["start"] for a in calls) if calls else 0}
    return result

def mtp(path):
    total=Counter()
    for p in path.glob("mtp-vllm-*.jsonl"):
        snapshots=lines(p)
        if snapshots:
            total.update(snapshots[-1]["counters"])
    if total:
        drafts=total.get("vllm:spec_decode_num_drafts",0)
        accepted=total.get("vllm:spec_decode_num_accepted_tokens",0)
        return {"engine":"vllm","counters":dict(total),"mean_accept_len":1+accepted/drafts if drafts else None}
    outputs=[o for p in path.glob("mtp-[0-9]*.jsonl") for o in lines(p)]
    # SGLang versions may record accepted lengths directly or draft/verification counters.
    weight = [(o["spec_accept_length"],o.get("spec_verify_ct",1)) for o in outputs if isinstance(o.get("spec_accept_length"),(int,float))]
    den=sum(n for _,n in weight)
    return {"engine":"sglang","requests_with_metadata":len(outputs),"mean_accept_len":sum(v*n for v,n in weight)/den if den else None} if outputs else None

def case_stats(path, include_artifacts):
    shot=str(path.relative_to(root))
    if shot in stats:
        return stats[shot]
    data={}
    status=path/"STATUS.json"
    if status.is_file():
        data["status"]=json.loads(status.read_text())
    data["steps"]=lines(path/"metrics.jsonl")
    data["rollout"]=lines(path/"rollout-receipts.jsonl")
    check={}
    for step in (1,2):
        d=path/f"delta-{step}.json"
        if d.exists():
            check[step]=json.loads(d.read_text())
    if not check:
        check={x["step"]:x for x in lines(path/"delta-pre-update.jsonl")}
    data["check_A"]=check
    data["actor_backward_allocations"]=lines(path/"CW_BACKWARD_OOM.jsonl")
    data["check_B"]=(path/"DUMP_DONE.json").is_file()
    data["judge"]=judges(path/"judge-events.jsonl")
    data["mtp"]=mtp(path)
    peaks={}
    mem=path/"gpu.csv"
    if mem.is_file():
        for row in csv.reader(mem.open()):
            if len(row)==3 and row[1].strip().isdigit() and row[2].strip().isdigit():
                card,used=int(row[1]),int(row[2])
                peaks[card]=max(peaks.get(card,0),used)
    data["peak_mib"]=peaks
    if include_artifacts:
        target=out/"RUNS"/path.relative_to(root/"cases/fast/fast-final")
        for n in ("STATUS.json","RESOLVED_CONFIG.yaml","LAUNCH.json","rollout-receipts.jsonl","metrics.jsonl",
                  "delta-1.json","delta-2.json","delta-pre-update.jsonl","RETRIEVAL_DEVICE.txt","THINK_BOUNDARY_SOURCE.sha256","phase-receipts.jsonl","GI_NUMERIC_FAILURE.jsonl",
                  "CW_BACKWARD_OOM.jsonl","EXPORT_RETRY.json","gpu.csv"):
            copy(path/n,target)
        for pat in ("sync-*.jsonl","mtp-*.jsonl"):
            for p in path.glob(pat):
                copy(p,target)
        if data["check_B"]:
            mode=json.loads((path/"DUMP_DONE.json").read_text())["mode"]
            export=out/"CHECK_B"/mode
            assert not (export/"DUMP_DONE.json").exists()
            for n in ("CONFIG.json","DUMP_DONE.json"):
                copy(path/n,export)
            for p in sorted(path.glob("trajectory-*.json")):
                copy(p,export)
            if mode=="CW-GRPO":
                events=path/"judge-events.jsonl"
                # Keep the full Judge responses for the single exported batch only.
                if events.exists():
                    target_lines=export/"judge-step1.jsonl"
                    with events.open() as stream, target_lines.open("w") as output:
                        for line in stream:
                            if json.loads(line)["step"]==1:
                                output.write(line)
                    if target_lines.stat().st_size>=15_000_000:
                        chunk_jsonl(target_lines,export)
                        target_lines.unlink()
            data["check_B_directory"]=str(export.relative_to(out))
        raw=path/"train.raw"
        if raw.is_file() and (data.get("status") or {}).get("status")!="completed":
            tag = re.compile(r"OutOfMemoryError|GO2_NUMERIC_STOP|(?:TypeError|ValueError|RuntimeError|FloatingPointError|ModuleNotFoundError|AssertionError): ",re.I)
            errors=[]
            for line in raw.open(errors="replace"):
                if tag.search(line):
                    errors.append(re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", line).strip())
            data["error_lines"]=list(dict.fromkeys(errors[-36:]))
    stats[shot]=data
    return data

for p in sorted((root/"cases/fast/fast-final").glob("*/*/attempt-*")):
    case_stats(p,True)
for event in decisions:
    for key in ("path","prior"):
        if event.get(key):
            p=root/event[key]
            case_stats(p,"/fast/fast-final/" in str(p))
for key in ("FAST_FINAL_DECISIONS.json","FAST_FINAL_RUNTIME.patch","GI_THINK_PROJECTION.patch","CW_THINK_PROJECTION.patch",
            "EG_PRESENCE_CONFIG.patch","FAST_MTP_SOURCE.json","FAST_FINAL_EXPORT_METADATA.json","HASHES.md"):
    copy(root/"proof"/key,out/"PROOF")
for key in ("fast_final.py","fast_final_hooks.py","go2_thinking_boundary.py","package_fast_final.py",
            "configure.py","run_case.sh","resume.py","services.sh","wire_hook.py"):
    copy(root/"code"/key,out/"CODE")
for key in ("FAST_FINAL_EXIT.json","FAST_FINAL_EXPORT_STOP.json","gpu-idle-fast-final-final.json"):
    copy(root/"logs"/key,out/"LOGS")
lifecycle=(root/"logs/lifecycle.txt").read_text().splitlines()
start=next((i for i,x in enumerate(lifecycle) if x.endswith(" FAST_FINAL_BEGIN")),None)
if start is not None:
    (out/"LOGS/FAST_FINAL_LIFECYCLE.txt").write_text("\n".join(lifecycle[start:])+"\n")
copy(root/"proof/END_ALGORITHM_CHECK.txt",out/"PROOF")
result={"finished":exit_data,"cases":stats,"decisions":decisions}
(out/"METRICS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")

def n(x,d=2):
    return f"{x:.{d}f}" if x is not None else "—"

def table(head,rows):
    line=lambda row:"| "+" | ".join(str(x) for x in row)+" |"
    return "\n".join([line(head),line(["---"]*len(head)),*(line(r) for r in rows)])

def winner_row(event):
    row=stats[event["path"]]
    second=next((entry for entry in row["steps"] if entry["step"]==2),{})
    t=second.get("timings",{})
    return [event["model"],n(t.get("step")),n(t.get("gen")),n(t.get("old_log_prob")),n(t.get("ref",t.get("ref_log_prob"))),
            n(t.get("update_actor")),n(row["judge"].get(2,{}).get("seconds")),
            " / ".join(str(row["peak_mib"].get(i,"—")) for i in (1,2,3,7))]
summary=[]
for event in decisions:
    if event["stage"] in ("winner","check-B") and event["model"]!="GRPO":
        summary.append(winner_row(event))
    if event["stage"]=="baseline_unavailable" and not any(
        choice["model"]==event["model"] and choice["stage"]=="winner" for choice in decisions
    ):
        summary.append([event["model"]+"（无完整第 2 步）", *(["—"]*7)])
arms=[]
for event in decisions:
    if "speedup" not in event: continue
    row=stats[event["path"]]
    prev=stats[event["prior"]]
    times=next((m for m in row["steps"] if m["step"]==2),{}).get("timings",{})
    current=times.get("gen")
    older=next((m for m in prev["steps"] if m["step"]==2),{}).get("timings",{}).get("gen")
    arms.append([event["model"],event["stage"],event["status"],n(event["new_step_2"]),n(current),
                 n(times.get("old_log_prob")),n(times.get("ref",times.get("ref_log_prob"))),n(times.get("update_actor")),
                 n(event["speedup"]),n(older/current if older and current else None),
                 n((row["mtp"] or {}).get("mean_accept_len")), "保留" if event["retained"] else "回退"])
config_rows=[[e["model"],e["config"]["offload"],e["config"]["memory"],
              str(e["config"]["mtp"]),e["config"]["retrieval"],e["config"]["tiles"]]
             for e in decisions if e["stage"]=="winner"]
report=["# FAST_FINAL","",
        "本轮从去空白配置出发逐项测速，最终采用的各方法配置及检查 A 见下表。" if exit_data["reason"]=="complete" else "FAST_FINAL 停在当前停止条件，以下保留已完成的实测与证据。",
        "",f"作业终态 {exit_data['job']}。结束原因为 {exit_data['reason']}。常驻 Judge 保持关闭。",
        "", "## 第 2 步墙钟和阶段耗时", "",
        table(["方法","整步秒","采样秒","旧策略重算秒","参考模型秒","更新秒","Judge 秒","卡 1/2/3/7 峰值 MiB"],summary),
        "", "CW-GRPO-base 指 CW 框架中的普通 GRPO。CW-GRPO 为两张策略卡加两张临时 Judge 卡。Judge 墙钟为当步第一条请求发出到最后一条结束，包含并发重叠，整步与四卡 GRPO 的差值不能全部归因给 Judge。EG-GRPO 仅是 PLACEHOLDER 占位，不计入正式速度。",
        "", "## 单项对照", "",
        table(["方法","项目","终态","整步秒","采样秒","旧策略秒","参考秒","更新秒","整步提速倍数","采样提速倍数","MTP 接受长度","决策"],arms),
        "", "普通 GRPO 4B 关闭卸载后，actor 反向在三个 rank 分别申请 13.35、14.03 和 15.45 GiB，当时分别只剩 7.91、6.02 和 1.21 GiB。批内第 16、80、48 条分别有 28,857、30,323 和 33,403 个有效 token，对应的 BF16 全词表矩阵大小逐一吻合。该组退回带卸载配置。生成段检查 A 通过，整步耗时缺失，已完成的导出保留。普通 GRPO 9B 的全关卸载与仅保留优化器卸载两组都在首次 SGLang KV 池初始化时报显存不足，显存占比均为 0.38。相同占比的去空白基准启用参数和参考模型卸载，曾成功初始化至少 137,154 个 KV 槽。这两次调度失败发生在生成前，缺少可用于检查 A 的样本。GiGPO 9B 全关卸载后完成首步（1,307.07 秒），第二步 vLLM 恢复 KV 缓存失败，错误前卡 2 采样到 81,118 MiB。仅保留优化器卸载后，第二步成功恢复缓存、生成并重算，随后 FLA 的 layer_norm_gated_bwd 在 Triton autotune 的反向试跑中显存不足。卡 2 错误前为 81,004 MiB。第二步 199,565 个生成 ID 全匹配，位置错位为 0，Δlogp 均值 / P95 为 0.01304 / 0.08100。两次内存压力发生在不同阶段，故分别回退。", "",
        "## 最终实测最快配置", "",
        table(["方法","offload","采样显存比例","MTP","检索","logit 行块"],config_rows),
        "", "四个原入口均开启去空白。本轮把接入 Qwen3.5 时临时关闭的开关恢复为 true，每个微批一条序列。动态微批已按用户修订取消。",
        "", "## 检查 A 与 B", "",
        "[METRICS.json](METRICS.json) 逐步保留位置、生成 ID、Δlogp、实际运行状态和 Judge 失败、解析失败、回落为零。证据仅使用同步的在策略采样。",
        "", "GRPO、CW-GRPO、EG-GRPO 的单批导出见 [CHECK_B](CHECK_B/)，由研究者离线重算。GiGPO 沿用既有 [WIRING_DUMP_V1](../../WIRING_DUMP/)。",
        "", "首组在优势计算后、actor 更新前遇到导出题号缺失。数据文件完整保留题号，训练器在分离生成批时移出了 metadata 列。第一次的最大 Δlogp 为 8.92，位于批内轨迹 16 的第 6 轮第 176 个生成位置，距离上一段工具返回 183 个 token。前 20 个差值分布于 17 条轨迹，7 个在首轮。去空白基准相同模型的分位数约 0.064，最大值分别为 10.12 和 16.19。两项门槛均通过，堆栈将本次中断定位在导出。导出器改为用已有的 extra_info.index 查源文件中的题号。在 CPU 上核对了两个输入文件的 40 个索引和 128 行导出重放，故障前的检查 A 数据与完整核对见 [FAST_FINAL_EXPORT_METADATA.json](PROOF/FAST_FINAL_EXPORT_METADATA.json)。",
        "", "动作边界修正和独立代码审计见 [ALGO_AUDIT_V2](../../ALGO_AUDIT_V2/REPORT.md)。修正前后的工具动作分布不同，速度倍数只使用相同解析规则的对照。",""]
(out/"REPORT.md").write_text("\n".join(report))
