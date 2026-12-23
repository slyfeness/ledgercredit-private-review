"""Render the measured cases without treating missing phases as zero seconds."""
import json
import shutil
from pathlib import Path

root=Path.cwd()
deliver=root/"delivery"
base=deliver/"SPEED_V2/GPU_GO2_FIX2"
cases=json.loads((base/"MEASUREMENTS.json").read_text())

def md_table(head,rows):
    def row(data):return "| "+" | ".join(str(x) for x in data)+" |"
    return "\n".join([row(head),row(["---"]*len(head)),*(row(r) for r in rows)])

def f(x,digits=3):
    return "—" if x is None else f"{x:.{digits}f}"

def pct(n,d):
    return "—" if not d else f(100*n/d,2)+"%"

def phase(row,names):
    return next((row[k] for k in names if k in row),None)

def sorted_attempts(prefix):
    return sorted((name,r) for name,r in cases.items() if name.startswith(prefix+"/"))

def choose(name,prefix=""):
    found=[]
    for label,r in cases.items():
        if (not prefix and label.split("/")[0]==name) or (prefix and label.startswith(prefix+"/") and label.split("/")[-2]==name):
            if r["status"]["status"]=="completed" and "2" in r["metrics"]:
                if r["metrics"]["2"]["timings"].get("step",0)>0:
                    found.append((label,r))
    return min(found,key=lambda pair:pair[1]["metrics"]["2"]["timings"]["step"]) if found else None

def synced(label,row,step=2):
    folder=root/"cases"/label
    rows=sorted(row["metrics"].values(),key=lambda x:x["epoch"])
    if len(rows)<step:return None
    start=rows[step-2]["epoch"] if step>1 else float("-inf")
    end=rows[step-1]["epoch"]
    rank=[]
    for trace in folder.glob("sync-*.jsonl"):
        parts=[json.loads(l) for l in trace.read_text().splitlines()]
        sample=[x["seconds"] for x in parts if start<x["epoch"]<=end]
        if sample:rank.append(sum(sample))
    return max(rank) if rank else None

def phases(label,data):
    times=data["metrics"]["2"]["timings"]
    return [f(phase(times,ref)) for ref in (
        ("gen",),("old_log_prob",),("ref","ref_policy","ref_log_prob"),("adv","advantage"),
        ("update_actor","actor","update_policy")
    )]+[f(synced(label,data)),f(times.get("step"))]

names=["CW-GRPO-base-4B","CW-GRPO-base-9B","GiGPO-4B","GiGPO-9B"]
summary=[]
for name in names:
    entry=choose(name)
    if entry is None:
        attempts=sorted_attempts(name)
        status=attempts[-1][1]["status"]["status"] if attempts else "未开始"
        summary.append([name,status]+["—"]*13)
        continue
    label,row=entry
    m=row["metrics"]["2"]
    p=m["logprob"]
    assert row["alignment"]["2"]["position"]["misaligned_tokens"]==0
    summary.append([name,f(m["timings"].get("step")),f(m["mean_rounds"]),f(m["mean_generated_tokens"],0),
        pct(m["cap_count"],m["call_count"]),pct(m["valid_action_count"],m["call_count"]),
        pct(m["nonzero_rewards"],m["trajectories"]),pct(m["matched_ids"],m["total_ids"]),
        f(p["mean"],6),f(p["p95"],6),f(p["max"],6),
        f(phase(m["timings"],("gen",))),f(phase(m["timings"],("old_log_prob",))),
        f(synced(label,row))," / ".join(str(v) for v in row["gpu_peak_mib"].values())])
text=md_table(["方法","第 2 步秒","平均调用","平均生成 token","生成上限","有效动作","非零奖励",
               "ID 一致","Δ均值","ΔP95","Δ最大","采样秒","旧策略秒","同步秒","显存峰值 MiB"],summary)
with (base/"REPORT.md").open("a") as report:
    report.write("\n## 正式测速\n\n"+text+"\n\n")
    report.write("阶段的原始计时及位置核验见机器可读记录。权重同步取各 rank 在该步的累计耗时最大值，与采样等阶段可能重叠。GPU 峰值包含本作业步运行期间的检索显存。\n")
wire=deliver/"WIRING_DUMP_V2"
if wire.is_dir():
    rows=[]
    for label,r in cases.items():
        if not label.startswith("WIRE-"):continue
        js=r["judge"] or {}
        p=r["metrics"].get("1",{}).get("logprob",{})
        rows.append([label,r["status"]["status"],js.get("requests","—"),js.get("request_failures","—"),
                     js.get("parser_failures","—"),js.get("fallback_zero","—"),f(p.get("mean"),6),f(p.get("p95"),6),f(p.get("max"),6)])
    (wire/"REPORT.md").write_text("# WIRING_DUMP_V2\n\n"+md_table(
        ["任务","状态","Judge 请求","请求失败","解析失败","回落为零","Δ均值","ΔP95","Δ最大"],rows)+
        "\n\n每份逐轨迹 JSON 保留生成 token、掩码、assistant 轮次范围、位置、EM 分数和逐 token 优势。临时 Judge 的报错及原始返回分开记录。\n")
fast=deliver/"FAST_PIPE"
fast.mkdir(exist_ok=True)
proof=fast/"EQUIVALENCE"
proof.mkdir(exist_ok=True)
for path in sorted((root/"proof").glob("FAST_*.json")):
    shutil.copyfile(path,proof/path.name)
for name in ("FAST_RUNTIME.patch",):
    p=root/"proof"/name
    if p.exists():shutil.copyfile(p,proof/p.name)
for name in ("fast_runtime_add.py","fast_driver_add.py","fast_padding_ops.py","fast_pad_ops.py",
             "fast_rmpad_check.py","fast_packing.py","fast_dynamic_loss.py","fast_mtp_reference.py",
             "fast_pack_cpu.py","fast_rmpad_index_test.py","fast_mtp_snapshot.py","fast_check.sh"):
    p=root/"code"/name
    if p.exists():
        (fast/"CODE").mkdir(exist_ok=True)
        shutil.copyfile(p,fast/"CODE"/name)
rows=[]
head=["方法","配置","采样","旧策略","参考策略","优势","更新","权重同步","总计","加速倍数","显存峰值 MiB"]
for name in names:
    baseline=choose(name)
    old=baseline[1]["metrics"]["2"]["timings"]["step"] if baseline else None
    if baseline:
        title,d=baseline
        rows.append([name,"默认",*phases(title,d),f(1,2)," / ".join(str(v) for v in d["gpu_peak_mib"].values())])
    else:
        rows.append([name,"默认"]+["—"]*9)
    for label,d in cases.items():
        if not label.startswith("fast/") or label.split("/")[-2]!=name:
            continue
        stage=label.split("/")[1]
        if d["status"]["status"]!="completed" or "2" not in d["metrics"]:
            rows.append([name,stage+" · "+d["status"]["status"]]+["—"]*9)
            continue
        speedup=old/d["metrics"]["2"]["timings"]["step"] if old else None
        rows.append([name,stage,*phases(label,d),f(speedup,2)," / ".join(str(v) for v in d["gpu_peak_mib"].values())])
dynamic=(proof/"FAST_DYNAMIC_LOSS.json")
remarks=[]
if dynamic.exists():
    d=json.loads(dynamic.read_text())
    variants=md_table(["配置","固定输入 loss","梯度范数"],[
        ["固定微批 1",f(d["fixed_microbatch_1_loss"],8),f(d["fixed_grad_norm"],8)],
        ["原生动态微批",f(d["stock_dynamic_loss"],8),f(d["stock_dynamic_grad_norm"],8)]])
    remarks+=["## 动态微批聚合核验","",variants,"",
               "相同 PPO 比率及掩码下，固定微批先逐样本对有效 token 取平均。原生动态微批先对包内有效 token 取平均，再按样本数缩放。不同长度的样本因此获得不同的权重。保留固定微批聚合。",""]
eqrows=[]
for mode in ("rmpad","dynamic"):
    file=proof/f"FAST_CHECK_{mode}.json"
    if file.exists():
        d=json.loads(file.read_text())
        eqrows.append([mode,d["n"],f(d["mean"],6),f(d["p95"],6),f(d["maximum"],6),
                       f(d.get("paired_logits_max"),6),"通过" if d["accepted"] else "未通过"])
if eqrows:
    remarks+=["## GPU 等价性","",md_table(["配置","生成 token","相对 D 均值","P95","最大","双序列 logits 最大差","数值门槛"],eqrows),""]
if (root/"logs/FAST_TERMINAL.json").exists():
    shutil.copyfile(root/"logs/FAST_TERMINAL.json",fast/"TERMINAL.json")
else:
    remarks+=["GPU FAST_PIPE 尚无终态。表格只列已留存的测速数据。",""]
(fast/"REPORT.md").write_text("\n".join(["# FAST_PIPE_ADD","","各阶段按第 2 步实测计时。没有第 2 步读数的配置不计算加速倍数。","",md_table(head,rows),"",*remarks]))
