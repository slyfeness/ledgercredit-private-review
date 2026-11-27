"""Offline-only V31 comparison of the fixed steps and two credit-label variants."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

from ablation_roles_v201 import classify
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
    for (group,tid), rows in variants.items():
        cs=[c["id"] for c in cases[group,tid]["conditions"]]
        predicted[tid]=classify(rows,cs,credit_v22,by_outcome[tid]=={"C"},allowed[tid])
    for a,b in predicted.values():
        assert set(a)==set(b)
        assert all(x["positive"]==b[u]["positive"] and
                   [v for v in x["negative"] if not v.startswith("没用")]==
                   [v for v in b[u]["negative"] if not v.startswith("没用")] for u,x in a.items())
    detail=[]
    for x in aligned:
        a,b=(m[x["step"]] for m in predicted[x["trajectory_id"]])
        detail.append(x|{"A":a["role"],"B":b["role"],"A_mechanisms":families(a["negative"]),
                         "B_mechanisms":families(b["negative"])})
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
    broken=intake["archived_open_none"].get("V31",0)
    limitation=(f"> **输入缺陷。** 原始 V31 工具日志中 {broken} 次调用均为搜索。冻结 v16.3 转换只识别名称 "
                f"`search`，将 `search-server-search` 错写为 `open None`，影响 {intake['affected_steps']} 步。"
                "D/Q 仍使用已有文档与思考，但 T 没有看到真实搜索词，重复、重押和由搜索对象决定的 O1 事件受影响。"
                "以下混淆矩阵是冻结错误输入下的离线回放结果，不能用于判断真实搜索的删步误判率或相对 60% 的改善。"
                if broken else "")
    out=["# LedgerCredit v20.1 · V31 双口径删步评估","",limitation,"",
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
            ("真冗余召回率",*(percentage(m["R","R"],groups["R"]) for m in mats),"—")]),
         "","冻结操作口径中，原答对且多数有效删除分支变差的 B 类归 C。原答对且删除后维持正确、也未重建被删除产物的 A·绕过归 R。"
         "其余归 K（含重做、混合和删除方向不可支持一个确定标签的 Stage）。本文用历史提供的 60% 作数值参照。"
         "本地未验证历史分母与本次对齐 Stage 相同，百分点差不代表同样本的改进。",""]
    for mode,m in zip(MODES,mats):
        out += [f"### {mode} 混淆矩阵","",
                table(("冻结删步标签","标 C","标 R","标 K","合计"),[
                    (g,*(m[g,h] for h in CLASSES),groups[g]) for g in CLASSES]),""]
    if groups["C"] and not any(m["C","R"] for m in mats):
        out += [f"两列均未误标这 {groups['C']} 个必需步，其中 A/B 各 {mats[0]['C','K']}/{mats[1]['C','K']} 个标为 K。"
                "这组结果也显示，低误惩并不等同于能识别必需步。"
                f"加入 G 后，真冗余命中由 {mats[0]['R','R']} 个降至 {mats[1]['R','R']} 个。",""]
    out += ["## 必需步误标 R 的机制","",
            f"判定发生变化的步数 {sum(change.values())}，流向 {', '.join(f'{a}→{b} {n}' for (a,b),n in change.items()) or '无'}。"
            "同一步可落入多个机制，计数不能相加作为误判数。",""]
    for version,mode in zip(("A","B"),MODES):
        misses=[r for r in detail if r["truth"]=="C" and r[version]=="R"]
        counts=Counter(v for r in misses for v in r[f"{version}_mechanisms"])
        out += [f"### {mode}","",
                table(("触发机制","误判步数","示例（轨迹／历史 Stage）"),[
                    (mech,n,"、".join(f'{r["trajectory_id"]}/{r["stage_id"]}' for r in misses
                                      if mech in r[f"{version}_mechanisms"]) or "—")
                    for mech,n in counts.most_common()]) if counts else "无此类误判。",""]
    controls=[r for r in detail if r.get("strong_necessary")]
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
    (args.work/"V31_ABLATION_EVAL_v201.md").write_text("\n".join(out)+"\n",encoding="utf8")
    save(args.work/"V31_METRICS.json",dict(benchmark=groups,
         matrix={mode:{g:{p:m[g,p] for p in CLASSES} for g in CLASSES} for mode,m in zip(MODES,mats)},
         historical_reference=0.6,aligned_steps=len(detail),g_positive=eligible,unheeded=all_unheeded,
         o1=all_o1,changed=sum(change.values())))
    save(args.work/"V31_UNIT_COMPARISONS.json",detail)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    for arg in ("input","conditions-dir","work","subsets","credit","matched"):
        parser.add_argument("--"+arg,required=True,type=Path)
    compare(parser.parse_args())
