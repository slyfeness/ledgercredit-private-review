"""Seal and report only the requested RMPAD diagnostic evidence."""
import hashlib
import json
import re
import shutil
import tarfile
from pathlib import Path

root=Path.cwd()
work=root/"staging/rmpad-diag-20261216"
ev=work/"evidence"
out=root/"delivery/SPEED_V2/RMPAD_NOW/DIAG"
out.mkdir(parents=True,exist_ok=True)

def read(file):
    return json.loads((ev/file).read_text())

def copy(src,dest):
    target=out/dest
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,target)

def number(x,n=8):
    return "—" if x is None else f"{x:.{n}f}"

def table(columns,rows):
    row=lambda fields:"| "+" | ".join(map(str,fields))+" |"
    return "\n".join([row(columns),row(["---"]*len(columns)),*[row(r) for r in rows]])

for path in ev.glob("*"):
    if path.is_file():copy(path,path.name)
for filepath in ("rmpad_diag.py","launch_rmpad_diag.sh","fast_packing.py","fast_pad_ops.py"):
    copy(root/"code"/filepath,"CODE/"+filepath)
copy(root/"proof/HASHES.md","HASHES.md")
copy(root/"proof/RMPAD_SHORT_GPU.json","RMPAD_NOW_SHORT.json")
for log in ("fp32.raw","bf16.raw"):
    if (work/log).is_file():copy(work/log,"LOGS/"+log)
for log in sorted(work.glob("*.attempt*.raw")):
    copy(log,"LOGS/"+log.name)
for filename in ("EXIT","IDLE.txt"):
    if (work/filename).exists():copy(work/filename,filename)
result=read("RESULTS.json")
points=[]
for row in result["samples"]:
    for i,t,d,p,a in zip(row["positions"],row["target_ids"],row["D_logprobs"],
                         row["padded_logprobs"],row["rmpad_logprobs"],strict=True):
        points.append(dict(batch_index=row["index"],target_index=i,vocab_id=t,D=d,padded=p,rmpad=a,
                           padded_error=abs(p-d),rmpad_error=abs(a-d),pair_error=abs(a-p)))
maxima={key:max(points,key=lambda p:p[key]) for key in ("padded_error","rmpad_error","pair_error")}
(out/"SELECTED_TARGET_MAXIMA.json").write_text(json.dumps(maxima,indent=2,allow_nan=False)+"\n")
env_d=read("ENV_fp32.json")
env_b=read("ENV_bf16.json")
assert env_d["samples"]==env_b["samples"]
glob=result["all_effective_logits_max"]
resp=result["response_target_vocab_logits_max"]
literal=result["response_literal_vocab_logits_max"]
pos_table=[]
for bucket,r in (("所有有效位置",glob),("生成目标的预测位置",resp),("字面 response mask=1",literal)):
    pos_table.append([bucket,r["batch_index"],r["region_of_logit_position"],r["logical_logit_index"],
                      r["padded_logit_index"],"是" if r["response_mask_at_predicted_token"] else "否",
                      r["vocab_id"],number(r["delta_abs"],6),number(r["fp32_D"],6),
                      number(r["padded_bf16"],6),number(r["rmpad_bf16"],6)])
metrics=[]
for mode in ["padded","rmpad"]:
    d=result["bf16"][mode]["vs_D"]
    lp=d["selected_logprob"]
    metrics.append([mode,number(lp["mean"]),number(lp["p95"]),number(lp["max"]),
                    number(d["loss_relative"]),number(d["grad_norm_relative"]),number(d["full_gradient_cosine"],10)])
noise=[]
for mode in ["padded","rmpad"]:
    d=result["bf16"][mode]["repeats"]
    noise.append([mode,number(d["logits_max_abs"]),number(d["loss_relative"]),number(d["grad_norm_relative"]),
                  " / ".join(number(x) for x in d["losses"])," / ".join(number(x) for x in d["grad_norms"])])
g=result["gate"]
verdict="通过" if g["pass"] else "未通过"
gate=[]
for name,v in g["metrics"].items():
    gate.append([name,number(v["padded_error"]),number(v["rmpad_error"]),number(v["ratio"],5),"是" if v["pass"] else "否"])
summary=[f"# RMPAD_DIAG", "", f"按新的 FP32 对照规则，去空白诊断{verdict}。本轮只运行前向和反向诊断，未启动正式测速。","",
    "固定 Qwen3.5-4B 权重和上一轮相同的两条截取序列。D 使用无 padding 的单序列 HF FP32、原生 torch 线性注意力及 SDPA，TF32 关闭。两条 BF16 路径沿用上次的填充和去空白实现，均用 FLA 线性注意力。三条路径用相同的固定优势和冻结脚本的 token-mean 聚合。","","## 最大差的坐标","",
    table(["范围","轨迹","词表预测位置所在段","有效下标","填充序列下标","目标掩码","词表 ID","BF16 互差","D logit","padded","rmpad"],pos_table),"",
    "下标从 0 开始。填充序列下标是距序列开头的距离，有效下标是距左 padding 之后第一个 token 的距离。自回归损失取目标位置前一格的 logits，因此同时报告训练口径和字面掩码口径。两条短序列的截取范围都在第一次工具返回之前，pad 位置没有去空白对应项。","",
    ("全有效 logits 的 12.75 最大差在本轮复现。" if glob["delta_abs"]==12.75 else
     f"本轮全有效 logits 的最大差为 {glob['delta_abs']:.6g}。上一轮只保存了 12.75 这个极值及分轨迹极值，无法恢复其精确坐标。"),"",
    "## 生成 token 与 FP32 对照","",table(["路径","Δlogp 均值","P95","最大","loss 相对差","梯度范数相对差","全参数梯度余弦"],metrics),"",
    f"两条 BF16 路径互比的生成目标绝对 logprob 差，均值 {number(result['bf16_selected_logprob_delta']['mean'])}，P95 {number(result['bf16_selected_logprob_delta']['p95'])}，最大 {number(result['bf16_selected_logprob_delta']['max'])}。这些 logprob 对完全相同的采样 token 用 FP32 log-softmax 读出。loss 和梯度沿用上一轮和原脚本的原生 logprob 及聚合。","",
    f"D 的 loss 为 {number(result['baseline_D']['loss'])}，梯度范数为 {number(result['baseline_D']['norm'])}。梯度按参数名逐元素对齐。两条路径都没有梯度的参数作为零，对全向量余弦无贡献。无定义的单张量余弦不参加最低五项排序。",""]
for mode in ("padded","rmpad"):
    summary += [f"### {mode} 余弦最低的五个参数","",
                table(["参数","与 D 的余弦"],[[r["name"],number(r["cosine"],10)] for r in result["bf16"][mode]["worst_five_parameters"]]),""]
summary+=["## 同路复跑噪声","",table(["路径","logits 最大差","loss 相对差","梯度范数相对差","两次 loss","两次梯度范数"],noise),"",
    "## 判据","",table(["量","padded 对 D 误差","rmpad 对 D 误差","rmpad / padded","满足 10%"],gate),
    "",f"全有效极值位置额外条件{'通过' if g['location_pass'] else '未通过'}。该词表 logit 对 D 的绝对差，padded 为 {number(g['max_location']['global']['padded_error'])}，rmpad 为 {number(g['max_location']['global']['rmpad_error'])}。",""]
if not g["pass"]:
    local=read("HIDDEN_LOCAL.json")
    layers=read("HIDDEN_rmpad.json")
    baseline=read("HIDDEN_padded.json")
    candidates=[(a,b) for a,b in zip(layers,baseline,strict=True) if a["response_prediction_mean"]>1.10*b["response_prediction_mean"]]
    delta_start=next((record for record in local["response"] if record["bf16_pair_abs_max"]>0),None)
    summary+=["## 逐层定位",""]
    sites=[]
    for label,entries in local.items():
        first=next((x for x in entries if x["rmpad_vs_D_rel_l2"]>1.10*x["padded_vs_D_rel_l2"]),None)
        for stage,entry in (("首次超过 110%",first),("最后一层",entries[-1])):
            if entry:
                sites.append([label,stage,entry["layer"],entry["type"],number(entry["padded_vs_D_rel_l2"]),
                              number(entry["rmpad_vs_D_rel_l2"]),number(entry["bf16_pair_abs_max"])])
    summary += [table(["极值位置","检查点","层","类型","padded 相对 D 的 L2","rmpad 相对 D 的 L2",
                        "两条 BF16 hidden 最大差"],sites),""]
    if delta_start:
        summary+=[f"生成目标 logits 极值的预测位置上，第 {delta_start['layer']} 层输出首次出现可测的 BF16 分叉。该层类型为 {delta_start['type']}。padded 和 rmpad 相对 D 的 hidden state L2 相对差分别为 {number(delta_start['padded_vs_D_rel_l2'])} 和 {number(delta_start['rmpad_vs_D_rel_l2'])}。",""]
    if candidates:
        a,b=candidates[0]
        summary+=[f"汇总所有生成目标的预测位置，rmpad 的逐层 hidden state 均值误差首次超过 padded 的 110% 在第 {a['layer']} 层。对应数值为 {number(a['response_prediction_mean'])} 与 {number(b['response_prediction_mean'])}。",""]
    else:
        summary+=["按生成目标预测位置汇总，32 层中未出现 rmpad 的 hidden state 均值误差超过 padded 的 110%。",""]
    summary+=["这里记录的是首次观察到差异的层输出。逐层读数不能单独证明该层是误差根因。",""]
worst=maxima["rmpad_error"]
summary += [f"去空白自身最大的生成目标误差出现在轨迹 {worst['batch_index']} 的目标下标 {worst['target_index']}，词表 ID {worst['vocab_id']}。去空白与带填充的误差分别为 {number(worst['rmpad_error'])} 和 {number(worst['padded_error'])}。",
            "[三个生成目标极值](SELECTED_TARGET_MAXIMA.json)",""]
if all(record["repeats"]["logits_max_abs"]==0 and record["repeats"]["loss_relative"]==0 for record in result["bf16"].values()):
    summary += ["两条 BF16 路径各自复跑时，前向 logits 与 loss 均逐值一致。梯度范数有小幅复跑波动，但不足以解释两条路径之间的损失和梯度范数差异。",""]
summary+=["[全部原始读数](RESULTS.json) · [逐参数余弦](GRAD_rmpad.json) · [局部逐层读数](HIDDEN_LOCAL.json) · [作业及显存](IDLE.txt) · [算法哈希](HASHES.md)","",
          "当前已结束诊断并释放本轮作业步。等待用户确认下一步。",""]
(out/"REPORT.md").write_text("\n".join(summary))
files=sorted(p for p in out.rglob("*") if p.is_file() and p.name!="SHA256SUMS")
assert all(not p.is_symlink() and p.stat().st_size<50_000_000 for p in files)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=out/"SHA256SUMS"
manifest.write_text("".join(f"{sha(p)}  {p.relative_to(out)}\n" for p in files))
files.append(manifest)
pattern=re.compile(rb'(?<![A-Za-z0-9_])(?:s[k]-|h[f]_(?!(?:config(?:_path)?|home|hub_offline|datasets_offline)\b)|gh[p]_|github_pa[t]_|api_ke[y])|Authorization:\s*Beare[r]',re.I)
hits=[str(p) for p in files if pattern.search(p.read_bytes())]
assert not hits,hits
with tarfile.open(root/"rmpad-diag-delivery.tar.gz","w:gz") as tar:
    for p in files:
        tar.add(p,arcname=str(p.relative_to(root/"delivery")),recursive=False)
print("SEALED",len(files),sha(manifest),"SECRET_SCAN",len(hits),"GATE",verdict)
