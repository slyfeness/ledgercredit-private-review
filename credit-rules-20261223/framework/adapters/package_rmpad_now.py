"""Seal reproducible RMPAD_NOW evidence and the readouts from stopped default runs."""
from pathlib import Path
import csv
import json
import re
import shutil
import subprocess

root=Path.cwd()
out=root/"delivery/SPEED_V2/RMPAD_NOW"
out.mkdir(parents=True,exist_ok=True)

def write(path,value):
    (out/path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n")

def copy(src,dst=None):
    src=Path(src)
    p=out/(dst or src.name)
    p.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,p)

def load(path):
    return json.loads(Path(path).read_text())

def lines(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

def peak(p):
    if not p.exists():
        return {}
    result={}
    with p.open() as h:
        for row in csv.reader(h):
            if len(row)==3 and row[2].strip().isdigit():
                card=row[1].strip()
                result[card]=max(result.get(card,0),int(row[2]))
    return result

labels=("CW-GRPO-base-4B","CW-GRPO-base-9B","GiGPO-4B","GiGPO-9B")
failures={"CW-GRPO-base-4B":"Actor 反向传播申请 970 MiB",
          "CW-GRPO-base-9B":"Actor 词表投影申请 30.79 GiB，另有 rank 在反向传播申请 970 MiB",
          "GiGPO-4B":"旧策略重算在微批 2 时申请 60.62 GiB",
          "GiGPO-9B":"按指令停止，第一步采样未完成"}
raw=[]
for label in labels:
    for case in sorted((root/"cases"/label).glob("attempt-*")):
        receipt=case/"rollout-receipts.jsonl"
        delta=case/"delta-1.json"
        train=case/"train.raw"
        events=lines(receipt)
        stat=case/"STATUS.json"
        result={"case":label,"attempt":case.name,"step":(case/"STEP").read_text().strip(),
                "outcome":load(stat)["status"] if stat.exists() else "stopped_by_user",
                "position_and_ids":events,"gpu_peak_mib":peak(case/"gpu.csv")}
        if delta.exists():
            result["delta_logprob"]=load(delta)
            result["old_policy_interval_seconds"]=delta.stat().st_mtime-receipt.stat().st_mtime
            result["old_policy_interval_kind"]="rollout receipt to pre-update delta receipt"
        else:
            result["old_policy_interval_seconds"]=None
        if result["outcome"]=="memory_environment":
            messages=[]
            for line in train.read_text(errors="replace").splitlines():
                if "OutOfMemoryError: CUDA out of memory. Tried to allocate" in line:
                    marker=line[line.index("OutOfMemoryError:"):]
                    if marker not in messages:
                        messages.append(marker)
            result["oom_phase"]=failures[label]
            result["runtime_oom"]=messages
            if events and label=="GiGPO-4B":
                result["elapsed_through_error_log_seconds"]=train.stat().st_mtime-receipt.stat().st_mtime
        if result["outcome"]=="window_exhausted" and receipt.exists():
            result["elapsed_until_budget_stop_s"]=stat.stat().st_mtime-receipt.stat().st_mtime
        raw.append(result)
        dest=f"DEFAULT/{label}/{case.name}"
        for basename in ("rollout-receipts.jsonl","delta-1.json","STATUS.json","gpu.csv","STEP","RESOLVED_CONFIG.yaml"):
            p=case/basename
            if p.exists():copy(p,dest+"/"+basename)
write("DEFAULT.json",raw)
for name in ("HASHES.md","POSPAD_SHA.md","CW-POSPAD.patch","DIAG_INPUTS.sha256",
             "RMPAD_NOW_POSITIONS.json","FAST_CHECK_rmpad.json","RMPAD_SHORT_GPU.json"):
    path=root/"proof"/name
    if path.exists():copy(path)
for base in ("rmpad-now-cpu-attempt1.raw","rmpad-now-preflight-attempt1.raw","rmpad-now-cpu.raw","rmpad-now-rmpad.raw","rmpad-now-short.raw",
             "rmpad-now-preflight.raw","rmpad-slurm-after.txt"):
    p=root/"logs"/base
    if p.exists():copy(p,"LOGS/"+base)
for name in ("fast_pad_ops.py","fast_packing.py","fast_rmpad_check.py","rmpad_short_gpu.py",
             "test_rmpad_cpu_exact.py","rmpad_preflight.sh","rmpad_check.sh","rmpad_measure.py","rmpad_only_patch.py"):
    p=root/"code"/name
    if p.exists():copy(p,"CODE/"+name)
for name in ("RMPAD_ONLY.patch","FAST_RUNTIME.patch"):
    p=root/"proof"/name
    if p.exists():copy(p)
fast_checks={}
for filename in ("FAST_CHECK_rmpad.json","RMPAD_SHORT_GPU.json"):
    p=root/"proof"/filename
    if p.exists():
        fast_checks[p.stem]=load(p)
formal=[]
for label in labels:
    for case in sorted((root/"cases/fast/rmpad-now"/label).glob("attempt-*")):
        if not (case/"STATUS.json").exists():continue
        r=dict(name=label,attempt=case.name,state=load(case/"STATUS.json"),
               phase_seconds=lines(case/"metrics.jsonl"),position=lines(case/"rollout-receipts.jsonl"),
               delta=lines(case/"delta-pre-update.jsonl"),gpu_peak_mib=peak(case/"gpu.csv"))
        if label.startswith("CW"):
            r["delta"]=[load(x) for x in sorted(case.glob("delta-*.json"))]
        formal.append(r)
        for name in ("STATUS.json","STEP","RESOLVED_CONFIG.yaml","gpu.csv","metrics.jsonl",
                     "rollout-receipts.jsonl","delta-1.json","delta-2.json","delta-pre-update.jsonl"):
            if (case/name).exists():copy(case/name,f"RMPAD/{label}/{case.name}/{name}")
pre=int((root/"logs/RMPAD_PREFLIGHT_EXIT").read_text())
write("RMPAD_MEASUREMENTS.json",dict(preflight_code=pre,checks=fast_checks,formal=formal))
def fmt(v,decimals=3):return "—" if v is None else f"{v:.{decimals}f}"
def table(headers,rows):
    row=lambda cells:"| "+" | ".join(str(x) for x in cells)+" |"
    return "\n".join([row(headers),row(["---"]*len(headers))]+[row(r) for r in rows])
d=fast_checks.get("FAST_CHECK_rmpad",{})
q=fast_checks.get("RMPAD_SHORT_GPU",{})
status="GPU 去空白验收通过。" if not pre else "GPU 去空白验收未通过，正式两步测速未启动。"
body=["# RMPAD_NOW","",status,"",
      "默认配置在四张 80 GB 卡上没有完成一步更新。两套 CW 在更新阶段显存不足，GiGPO 4B 首次在旧策略重算时显存不足，继而重试达到原时间窗口。GiGPO 9B 和默认重试控制器随后按指令停止。","",
      "## 默认配置基准",""]
base_rows=[]
for r in raw:
    t=r["position_and_ids"][0]["rollout_wall_s"] if r["position_and_ids"] else None
    vi=r.get("delta_logprob",{})
    base_rows.append([r["case"],r["attempt"],fmt(t),fmt(r["old_policy_interval_seconds"]) if r["old_policy_interval_seconds"] is not None else
                           (fmt(r.get("elapsed_through_error_log_seconds",r.get("elapsed_until_budget_stop_s")))+" 至退出"
                            if ("elapsed_through_error_log_seconds" in r or "elapsed_until_budget_stop_s" in r) else "—"),
                       fmt(vi.get("mean"),6),fmt(vi.get("p95"),6),fmt(vi.get("max"),6),
                       r.get("oom_phase",r["outcome"])])
body+=[table(["配置","尝试","采样秒","旧策略记录间隔秒","Δ均值","ΔP95","Δ最大","终态及位置"],base_rows),"",
       "旧策略记录间隔来自采样回执和 Δlogp 回执的文件时间差，其中包含重算及核对开销。重算中断时，表中仅给出从采样回执写出到退出记录的间隔。","",
       "## 等价性与显存","",
       "CW 的 CPU 检查使用 CW-POSPAD 后的有效位置。GiGPO 复用实际 vLLM 的响应位置构造，分别检查纯文本一轴和三轴展开夹具。去空白和回填期间保持 token 顺序及位置，各微批只有一段。普通全注意力使用单序列因果 PyTorch SDPA。卷积仅处理本序列，FLA 通过 [0,L] 给出唯一边界。",""]
checks=[
 ["相对 D 的 Δlogp 均值",fmt(d.get("mean"),9),"≤0.012"],
 ["相对 D 的 Δlogp P95",fmt(d.get("p95"),9),"≤0.06"],
 ["短序列 logits 最大绝对差",fmt(q.get("logits_max_abs"),9),"≤0.001"],
 ["短序列 loss 相对差",fmt(q.get("relative_loss"),9),"≤0.001"],
 ["短序列 grad norm 相对差",fmt(q.get("relative_grad_norm"),9),"≤0.001"],
]
body+=[table(["检查","读数","门槛"],checks),"",
       "短序列用真实 Qwen3.5-4B 权重在单卡 BF16 下对照，使用相同 token、掩码及固定夹具优势。损失沿用冻结脚本的 token-mean 聚合。","",
       "完整词表投影接收去空白后的实际长度。短序列试验按模型层、词表投影、log-softmax 和反向分别记录显存峰值及新增分配。首次 CPU 步因零卡 Slurm 步没有 CUDA 可见设备变量而退出。修复启动脚本后按原测试通过。","",
       "[默认原始读数](DEFAULT.json) · [位置](RMPAD_NOW_POSITIONS.json) · [D 对照](FAST_CHECK_rmpad.json) · [短序列 logits、loss、梯度与显存](RMPAD_SHORT_GPU.json) · [算法哈希](HASHES.md)",""]
if q:
    memory=[]
    for kind in ("padded","rmpad"):
        for row in q[kind]["rows"]:
            memory.append([kind,row["row"],row["effective_tokens"],row["projected_tokens"],
                           fmt(row["gpu"]["lm_head"]["allocated_peak_mib"],2),
                           fmt(row["gpu"]["log_softmax"]["allocated_peak_mib"],2)])
    body+=[table(["路径","轨迹","有效长度","投影长度","lm_head 峰值 MiB","log-softmax 峰值 MiB"],memory),"",
           "显存为该验收单卡进程记录的 PyTorch 已分配峰值，包含当时存活的模型权重及张量。4B 和 9B 的 Qwen3.5 均有 24 个线性注意力层和 8 个全注意力层。",""]
body+=["[作业状态与显存清理回执](LOGS/rmpad-slurm-after.txt)",""]
if pre:
    body+=["本次停止在去空白验收。未以其他实现替换未通过项，后续 FAST_PIPE_ADD 测速没有启动。",""]
else:
    body+=["## 正式测速",""]
    results=[]
    for r in formal:
        for m in r["phase_seconds"]:
            tm=m["timings"]
            results.append([r["name"],m["step"],fmt(tm.get("gen")),fmt(tm.get("old_log_prob")),
                fmt(tm.get("ref")),fmt(tm.get("update_actor",tm.get("actor"))),fmt(tm.get("step"))])
    body+=[table(["方法","步骤","采样秒","旧策略秒","参考秒","更新秒","整步秒"],results),"",
           "[正式机读数据](RMPAD_MEASUREMENTS.json)",""]
(out/"REPORT.md").write_text("\n".join(body)+"\n")
