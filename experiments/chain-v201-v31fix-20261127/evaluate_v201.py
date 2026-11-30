"""Offline-only V31 comparison of the fixed steps and two credit-label variants."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

from ablation_roles_v201 import chain_credit_inputs, classify
from pilot_gate_v201 import read_runs
from run_v201 import load_cases, read, save

CLASSES=("C","R","K")
MODES=("No-Gold","Answer-Aware")
POSITIVE={"命中答案","关键线索"}


def percentage(n,d):
    return f"{n}/{d}（{n/d:.1%}）" if d else "无可用样本"


def table(headers,rows):
    return "\n".join(["| "+" | ".join(headers)+" |", "|"+"---|"*len(headers),
                      *["| "+" | ".join(map(str,r))+" |" for r in rows]])


def families(tags):
    families=set()
    for tag in tags:
        if tag.startswith("没用"):
            families.add("O1 放过线索")
        elif tag.startswith("错误路线:"):
            families.update("错误路线／"+v for v in tag.split(":",1)[1].split("、"))
        elif tag.startswith("无效排除"):
            families.add("无效排除")
        elif tag.startswith("浪费:"):
            families.update("重复或空转／"+v for v in tag.split(":",1)[1].split("、"))
        else:
            families.add(tag.split(":",1)[0])
    return sorted(families)


def positive_families(tags):
    groups=set()
    for t in tags:
        if t.startswith("取到"):
            groups.add("检索未采纳证据 P2" if t.endswith("(未被用)") else "检索有效证据")
        elif t.startswith("采纳") and t.endswith("(迟)"):
            groups.add("延迟采纳")
        else:
            groups.add(next((v for v in ("采纳反证","有效排除","采纳") if t.startswith(v)),"其他正项"))
    return sorted(groups)


def decision(role, positive, negative):
    substantive=any(not tag.startswith("浪费") for tag in negative)
    if role=="R":
        return "只有负向信用"
    if role=="C":
        return "正向信用保护"
    if positive and substantive:
        return "正负并存"
    return "无有效正负信用"


def diagnostics(detail,truth,outputs):
    rows=[]
    counts={}
    for version,mode in zip(("A","B"),MODES):
        counts[mode]={}
        for role in outputs:
            items=[r for r in detail if r["truth"]==truth and r[version]==role]
            sections=(
                ("判定",lambda r:[r[f"{version}_decision"]]),
                ("有效负项",lambda r:r[f"{version}_mechanisms"]),
                ("有效正项",lambda r:r[f"{version}_positive"]),
                ("动作候选",lambda r:r["candidate_mechanisms"]),
                ("过滤",lambda r:["G 移除 O1"] if version=="B" and r["o1_removed"] else []),
            )
            counts[mode][role]={"stages":len(items)}
            prefix=(mode,role,len(items))
            if not items:
                rows.append(prefix+("—","—","—"))
            for name,values in sections:
                seen=Counter(v for r in items for v in values(r))
                counts[mode][role][name]=dict(seen)
                for k,n in seen.most_common():
                    examples=[f"{r['trajectory_id']}/{r['stage_id']}" for r in items if k in values(r)]
                    rows.append(prefix+(f"{name} · {k}",n,"、".join(examples[:3])))
    return table(("口径","预测角色","该类步数","机制","命中步数","示例"),rows),counts


def compare(args):
    sealed=read(args.work/"CHAIN_REPLAY.json")
    assert sealed["inconsistencies"]==0
    assert [x["stages"] for x in sealed["chains"].values()]==[200,463,96]
    assert read(args.work/"G_REPLAY.json")["inconsistent_g"]==0
    summary=read(args.work/"holdout42/SUMMARY.json")
    assert summary["input_sha256"]==sha256(args.input.read_bytes()).hexdigest()
    cases=load_cases(args.input,"holdout42",args.subsets,args.conditions_dir)
    runs=read_runs(args.work/"holdout42",summary)
    assert set(runs)==set(cases)
    variants={(g,k):r["a"] for (g,k),r in runs.items() if g=="V31"}
    assert len(variants)==26 and sum(map(len,variants.values()))==324
    matched=read(args.matched)
    aligned=matched["items"]
    annotations={row["trajectory_id"] for row in aligned}
    assert annotations=={k for g,k in variants}
    assert len(aligned)==len({(r["trajectory_id"],r["step"]) for r in aligned})==matched["annotation_count"]
    assert set(r["truth"] for r in aligned)<=set(CLASSES)
    by_outcome=defaultdict(set)
    for row in aligned:
        by_outcome[row["trajectory_id"]].add(row["original"])
    assert all(len(x)==1 for x in by_outcome.values())
    sys.path.insert(0,str(args.credit.resolve().parent))
    import credit_v22
    assert Path(credit_v22.__file__).resolve()==args.credit.resolve()
    allowed=defaultdict(set)
    labels=[r for r in read(args.work/"G_LABELS.json") if r["subset"]=="holdout42" and r["group"]=="V31"]
    for r in labels:
        assert ("V31",r["id"]) in variants and r["variant"]=="a"
        if r["label"] and r["label"]["answer_relation"] in POSITIVE:
            allowed[r["id"]].add((r["step"],r["fact_id"]))
    predicted={}
    action_candidates={}
    for (group,tid), rows in variants.items():
        cs=[c["id"] for c in cases[group,tid]["conditions"]]
        assert all(r["intent"]["action"]=="search" and r["intent"]["queries"]==s["query"]
                   for r,s in zip(rows,cases[group,tid]["steps"],strict=True))
        predicted[tid]=classify(rows,cs,credit_v22,by_outcome[tid]=={"C"},allowed[tid])
        _,derived=chain_credit_inputs(rows)
        action_candidates[tid]={r["step"]:d["labels"] for r,d in zip(rows,derived,strict=True)}
    for a,b in predicted.values():
        assert set(a)==set(b)
        assert all(x["positive"]==b[u]["positive"] and
                   [v for v in x["negative"] if not v.startswith("没用")]==
                   [v for v in b[u]["negative"] if not v.startswith("没用")] for u,x in a.items())
    detail=[]
    for x in aligned:
        a,b=(m[x["step"]] for m in predicted[x["trajectory_id"]])
        trace_tags=action_candidates[x["trajectory_id"]][x["step"]]
        detail.append(x|{"A":a["role"],"B":b["role"],"A_mechanisms":families(a["negative"]),
                         "B_mechanisms":families(b["negative"]),
                         "A_positive":positive_families(a["positive"]),"B_positive":positive_families(b["positive"]),
                         "A_decision":decision(a["role"],a["positive"],a["negative"]),
                         "B_decision":decision(b["role"],b["positive"],b["negative"]),
                         "candidate_mechanisms":trace_tags,
                         "o1_removed":sum(t.startswith("没用") for t in a["negative"])-
                                      sum(t.startswith("没用") for t in b["negative"])})
    mats=[Counter((r["truth"],r[version]) for r in detail) for version in ("A","B")]
    groups=Counter(r["truth"] for r in detail)
    assert all(sum(m.values())==len(aligned) for m in mats)
    change=Counter((r["A"],r["B"]) for r in detail if r["A"]!=r["B"])
    all_unheeded=sum(len(r["unheeded"]) for rows in variants.values() for r in rows)
    eligible=sum(len(s) for s in allowed.values())
    assert eligible<=len(labels)<=all_unheeded
    all_o1=[sum(t.startswith("没用") for a,b in predicted.values() for v in (a,b)[i].values() for t in v["negative"])
            for i in range(2)]
    focus=Counter(r["dataset"] for r in detail)
    historical="60.0%（历史参考）"
    deltas=[f'{100*(m["C","R"]/groups["C"]-.60):+.1f} 个百分点' if groups["C"] else "—" for m in mats]
    intake=read(args.work/"V31_INPUT_ACTION_AUDIT.json")
    assert intake["fixed_input_sha256"]==summary["input_sha256"]
    assert intake["v31_equal_except_query"] and not any(intake["archived_open_none"].values())
    out=["# LedgerCredit v20.1-v31fix · 真实搜索下的 V31 删步评估","",
         f"已从原始工具日志恢复 {intake['restored_nonempty_searches']} 次实际搜索。"
         "建链输入保留真实搜索词，V31 的已归档文档、思考、条件与原始回合均保持一致。","",
         f"评估覆盖 26 条轨迹的 324 个建链步骤，其中 {len(detail)} 步有冻结删步标注并完成原始回合对齐。"
         f"其余 {324-len(detail)} 步无冻结标签，未纳入混淆矩阵。各原数据集覆盖 {dict(sorted(focus.items()))}。","",
         "删步标签只在建链和 G 全部完成、离线回执一致后读取。A/B 复用同一账本、同一冻结信用分配器和同一 Stage 映射。"
         "B 唯一修改是只保留通过 G 的 O1 负向事件。A 的检索与采纳正项（含 P2）及其他负项全部保留。",
         f"V31 共 {all_unheeded} 个没理会事件，{len(labels)} 个进入 G，{sum(r['label'] is not None for r in labels)} 个得到有效标签，"
         f"{eligible} 个被标为命中答案或关键线索。映射到工具步的 O1 负事件从 {all_o1[0]} 个变为 {all_o1[1]} 个。"
         "同一事实后续已采纳、继续追查或没有显式支持关系时，沿用冻结分类器的 O1 排除规则。","",
         "## 对照结果","",
         table(("指标","A · No-Gold","B · Answer-Aware","历史参考"),[
            ("必需步被标 R",*(percentage(m["C","R"],groups["C"]) for m in mats),historical),
            ("相对 60% 的百分点差",*deltas,"—"),
            ("真冗余召回率",*(percentage(m["R","R"],groups["R"]) for m in mats),"—"),
            ("冗余精确率（已证实 R / 所有预测 R）",*(percentage(m["R","R"],sum(m[g,"R"] for g in CLASSES)) for m in mats),"—")]),
         "","冻结操作口径中，原答对且多数有效删除分支变差的 B 类归 C。原答对且删除后维持正确、也未重建被删除产物的 A·绕过归 R。"
         "其余归 K（含重做、混合和删除方向不可支持一个确定标签的 Stage）。本文用历史提供的 60% 作数值参照。"
         "历史 60% 缺同样本分母与逐步预测，百分点差为数值比较。K 中含未决样本，"
         "精确率分子只计冻结删步确认的真冗余。",""]
    for mode,m in zip(MODES,mats):
        out += [f"### {mode} 混淆矩阵","",
                table(("冻结删步标签","标 C","标 R","标 K","合计"),[
                    (g,*(m[g,h] for h in CLASSES),groups[g]) for g in CLASSES]),""]
    necessary,cn=diagnostics(detail,"C",("R","K"))
    redundant,rn=diagnostics(detail,"R",("R","K","C"))
    out += ["## 必需步误标 R 与判为 K 的机制","",
            f"A/B 判定变化 {sum(change.values())} 步，流向 {', '.join(f'{a}→{b} {n}' for (a,b),n in change.items()) or '无'}。"
            "有效负项和动作候选分开计数。如果同一信号同时列在两个栏目，代表通过了候选检查并进入相应的负向事件。"
            "同一步可贡献多个标签。例子以历史 Stage 编号定位。","",
            necessary,"","## 真冗余步命中 R 与判为 K/C 的机制","",redundant,""]
    controls=[r for r in detail if r.get("strong_necessary")]
    focus_tags=("重复核实","原地打转","追已排除","沿限定走","O1 放过线索")
    focus_stats={}
    for tag in focus_tags:
        units=lambda version,truth,pred:sum(r["truth"]==truth and r[version]==pred and
            any(m==tag or m.endswith("／"+tag) for m in r[f"{version}_mechanisms"]) for r in detail)
        focus_stats[tag]={mode:dict(R_to_R=units(version,"R","R"),C_to_R=units(version,"C","R"),
                                    unresolved_K_to_R=units(version,"K","R")) for version,mode in zip(("A","B"),MODES)}
    out += ["## 五个信号的贡献","",
            "每项给出 A / B 两列步数。K 是未决的冻结标签，列出其中预测 R 的步数供抽查。"
            "信号可共现，所以不同信号的步数不能相加。",""]
    for tag,by_mode in focus_stats.items():
        ac,bc=(by_mode[m] for m in MODES)
        out.append(f"- {tag}，真冗余命中 R {ac['R_to_R']} / {bc['R_to_R']} 步，"
                   f"必需步误标 R {ac['C_to_R']} / {bc['C_to_R']} 步，"
                   f"未决 K 被标 R {ac['unresolved_K_to_R']} / {bc['unresolved_K_to_R']} 步。")
    out.append("")
    if controls:
        out += ["## 独立保留对照敏感性","",
                table(("指标","A · No-Gold","B · Answer-Aware"),[
                    ("保留对照净退化 ≥2/4 的必需步被标 R",*(percentage(sum(r[v]=="R" for r in controls),len(controls))
                                                                 for v in ("A","B")))]),""]
    out += ["## 复现记录","",
            f"冻结标注 SHA-256 {matched['labels_sha256']}。",
            f"信用分类器 credit_v22.py SHA-256 {sha256(args.credit.read_bytes()).hexdigest()}。",
            f"对齐依据 {matched['alignment_rule']}。"]
    for path in matched["source_paths"]:
        out.append(f"来源路径 {path}")
    (args.work/"V31_ABLATION_EVAL.md").write_text("\n".join(out)+"\n",encoding="utf8")
    save(args.work/"V31_METRICS.json",dict(benchmark=groups,
         matrix={mode:{g:{p:m[g,p] for p in CLASSES} for g in CLASSES} for mode,m in zip(MODES,mats)},
         historical_reference=0.6,aligned_steps=len(detail),g_positive=eligible,unheeded=all_unheeded,
         o1=all_o1,changed=sum(change.values()),
         strong_necessary=dict(total=len(controls),false_R=[sum(r[v]=="R" for r in controls) for v in ("A","B")]),
         mechanisms_C=cn,mechanisms_R=rn,focus_negative_mechanisms=focus_stats))
    save(args.work/"V31_UNIT_COMPARISONS.json",detail)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    for arg in ("input","conditions-dir","work","subsets","credit","matched"):
        parser.add_argument("--"+arg,required=True,type=Path)
    compare(parser.parse_args())
