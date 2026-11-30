"""Apply the v21.3 gate and write the report using the original scoring script."""
from argparse import ArgumentParser
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import re
import subprocess
import sys

from replay_v212 import GROUPS, VARIANTS, rows
from report_v212 import D_AUDIT, Q_AUDIT, T_AUDIT, MECHANISMS, aggregate, headline, table
from run_v201 import read, save

Q_AUDIT["closed_by_valid_rejection"]="已成立排除关闭冲突"
BASE_LABELS=("v21.1","v21.2 V1")
OFFLINE=("离线 V0","离线 V1","离线 V3")
ONLINE=("在线 V1","在线 V3")


def scores(root,prior,variants,folder):
    result={}
    script=prior/"reference"/"score_ruler.py"
    for mode in variants:
        dest=root/folder/mode
        proc=subprocess.run([sys.executable,str(script),"--format","v21","--root",str(dest)],cwd=root,
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        output=proc.stdout.decode("utf8")
        assert "  缺" not in output and "== V31" in output
        if folder=="offline_variants" and mode=="V0":
            assert proc.stdout==(prior/"SCORE_RULER.txt").read_bytes()
        (dest/"SCORE_RULER.txt").write_bytes(proc.stdout)
        result[mode]=output
    return result


def citations(results):
    out={}
    for group in GROUPS:
        count=Counter(raw=0,retained=0,lexical=0)
        for path in sorted((results/group).rglob("*.jsonl")):
            for row in rows(path):
                raw=row["q_raw"].get("discussed")
                if isinstance(raw,list):
                    count["raw"]+=sum(len(x["evidence_ids"]) for x in raw if isinstance(x,dict)
                                      and isinstance(x.get("evidence_ids"),list))
                count["retained"]+=sum(len(x["evidence_ids"]) for x in row["q_verified"]["discussed"])
                count["lexical"]+=row["q_verified"]["audit"]["evidence_content_filtered"]
        assert 0<=count["retained"]<=count["raw"]
        count["removed"]=count["raw"]-count["retained"]
        out[group]=count
    return out


def ideal_errors(prior,results):
    spec=spec_from_file_location("frozen_v21_ruler",prior/"reference"/"score_ruler.py")
    ruler=module_from_spec(spec)
    spec.loader.exec_module(ruler)
    directory=Path(ruler.IDEAL)
    order=read(directory/"IDEAL_CHAIN_FIELDS.internal.json")
    labels={**read(directory/"IDEAL_LABELS.internal.json")["labels"],
            **read(directory/"HOLDOUT_LABELS.internal.json")["labels"]}
    mistakes=[]
    focus="在线 V1" if "在线 V1" in results else "离线 V1"
    for split in ("main","holdout"):
        for traj in order[split]:
            predicted={v:ruler.load(str(folder),"v21","BCP10",traj,"a") for v,folder in results.items()}
            for step,want in sorted(labels[traj].items(),key=lambda x:int(x[0])):
                got={v:p.get(step,set()) for v,p in predicted.items()}
                if ruler.role(got[focus])!=ruler.role(want):
                    call=lambda m:f"{ruler.role(m)}  {'、'.join(sorted(m)) or '∅'}"
                    mistakes.append([split,traj,int(step),call(want),*(call(got[v]) for v in results)])
    return mistakes


def report(root,prior,prev):
    tests=(root/"TEST_RESULTS.txt").read_text(encoding="utf-8-sig")
    test_count=int(re.search(r"Ran (\d+) tests",tests)[1])
    assert test_count>=46 and tests.rstrip().endswith("OK")
    offline=read(root/"offline_variants"/"REPLAY_SUMMARY.json")
    assert offline["model_requests"]==0 and offline["g_instances"]==1094
    assert all((r["chains"],r["steps"])==(100,1126) for r in offline["variants"].values())
    assert all(c["Q_changed"]==c["V_missing"]==0 for c in offline["variants"]["V0"]["counts"].values())
    old_scores=dict(zip(BASE_LABELS,[(prior/"SCORE_RULER.txt").read_text(encoding="utf8"),
                      (prev/"variants"/"V1"/"SCORE_RULER.txt").read_text(encoding="utf8")],strict=True))
    raw_scores=old_scores|dict(zip(OFFLINE,scores(root,prior,VARIANTS,"offline_variants").values(),strict=True))
    metrics=dict(zip(OFFLINE,(aggregate(root,v,folder="offline_variants") for v in VARIANTS),strict=True))
    compare={"v21.1":prior/"v211_run"/"results","v21.2 V1":prev/"variants"/"V1"/"results",
             "离线 V1":root/"offline_variants"/"V1"/"results"}
    counts={name:citations(results) for name,results in compare.items()}
    offline_v1=headline(raw_scores["离线 V1"])
    before=counts["v21.1"]
    after=counts["离线 V1"]
    assert all(before[g]["raw"]==after[g]["raw"] for g in GROUPS)
    audits={
        "单测与 V0 一致":True,
        "角色命中 ≥ 78/106":int(offline_v1[0].split("/")[0])>=78,
        "C↔R 判反 ≤ 4":int(offline_v1[2])<=4,
        "DSW7 一致率 ≥ 45/74":metrics["离线 V1"]["DSW7"]["core"][0]>=45,
        "V31 重做步判 R ≤ 47%":int(offline_v1[4].rstrip("%"))<=47,
        "引用删减未出现相对 v21.1 的大规模回退":sum(x["lexical"] for x in after.values())<=sum(x["lexical"] for x in before.values()),
    }
    gate={"passed":all(audits.values()),"checks":audits,"v1":offline_v1,"seconds":offline["seconds"]}
    save(root/"STAGE1_GATE.json",gate)
    online_dir=root/"online_run"
    handoff=read(online_dir/"HANDOFF_DONE.json") if (online_dir/"HANDOFF_DONE.json").is_file() else None
    engine=read(online_dir/"ONLINE_SUMMARY.json") if (online_dir/"ONLINE_SUMMARY.json").is_file() else None
    seal=read(online_dir/"ONLINE_REPLAY.json") if (online_dir/"ONLINE_REPLAY.json").is_file() else None
    ready=bool(engine and seal and handoff and handoff["workload_exit"]==0)
    if ready:
        assert gate["passed"] and (seal["chains"],seal["steps"],seal["inconsistencies"])==(100,1126,0)
        assert handoff["recovered_replicas"]==4 and handoff["original_ports_reused"] and handoff["replay_sealed"]
        restore=read(online_dir/"RESTORE_SMOKE.json")
        assert restore["passed"]==4 and restore["expected"]==4
        raw_scores.update(dict(zip(ONLINE,scores(root,prior,("V1","V3"),"online_run").values(),strict=True)))
        metrics.update(dict(zip(ONLINE,(aggregate(root,v,folder="online_run") for v in ("V1","V3")),strict=True)))
        counts["在线 V1"]=citations(online_dir/"V1"/"results")
    intro=[
        "# LedgerCredit v21.3","",
        f"Stage 1 三组各 100 遍、1,126 步，耗时 {offline['seconds']:.2f} 秒。{test_count} 项单测通过。"
        "离线 Judge 请求 0、GPU 使用 0。V0 逐行相等，冻结尺输出逐字节相等。","",
        *table(("在线门禁","结果"),[(k,"通过" if x else "未通过") for k,x in audits.items()]),
    ]
    if ready:
        intro+=["Stage 2 已完成，在线结果用于最终验收。",""]
    elif not gate["passed"]:
        intro+=["Stage 1 门禁未全部通过，Stage 2 未启动，原服务保持运行。",""]
    elif handoff:
        intro+=[f"Stage 2 提前停止，实验退出状态 {handoff['workload_exit']}。"
                f"原端口 gpt-oss-120b 恢复冒烟 {handoff['recovered_replicas']}/4。",""]
    else:
        intro+=["Stage 1 已通过。Stage 2 待产出结果。",""]
    main=intro+[
        "## 固定尺汇总","",
        *table(("版本","角色命中","留出角色","C↔R 判反","两遍角色一致","V31 重做 R","V31 绕过 R","V31 R 差 95% 区间"),
               [(name,*headline(score)) for name,score in raw_scores.items()]),
        "## 引用保留与删减（a/b 合计）","",
        "删减为原始引用数减去核验和合并后保留数，包括无效定位、无效编号、词匹配和实体合并。"
        "词匹配删减单列。计数只衡量覆盖变化，无法直接估出语义误删率。","",
        *table(("版本","数据组","原始","保留","删减","保留率","词匹配删减"),
               [(v,g,r["raw"],r["retained"],r["removed"],f"{r['retained']/max(1,r['raw']):.1%}",r["lexical"])
                for v,groups in counts.items() for g,r in groups.items()]),
        "## 核心账本 a/b 一致率","",
        *table(("数据组",*metrics),[(g,*(f"{n}/{d}（{n/d:.1%}）" for n,d in (m[g]["core"] for m in metrics.values())))
                                   for g in GROUPS]),
        "## 近似重放覆盖","",
        *table(("版本","组","Q 输入变化 / 复用","V 缺回执 / 应复核"),
               [(v,g,f"{c['Q_changed']}/{c.get('Q',0)}",f"{c['V_missing']}/{c.get('V',0)}")
                for v,r in offline["variants"].items() for g,c in r["counts"].items()]),
    ]
    if ready:
        g=engine["g"]
        main+=["## 在线请求与恢复","",
            f"推理耗时 {engine['seconds']:.2f} 秒。原端口恢复 4/4，完整回执复放 0 不一致。"
            f"G 复用 {g['reused_instances']} 个事实实例，增量 {g['new_instances']} 个事实实例，"
            f"去重后增量请求 {g['new_requests']} 次。","",
            *table(("kind","逻辑请求","实际调用","复用","未判","截断","兜底"),
                   [(k,*(c.get(x,0) for x in ("logical","calls","reused","unjudged","truncated","fallbacks")))
                    for k,c in engine["counts"].items()]),"兜底明细位于在线汇总 JSON。",""]
    main+=["## 机制与核验计数",""]
    for g in GROUPS:
        main+=[f"### {g}","",*table(("机制 a / b",*metrics),
               [(m,*(f"{r[g]['mechanisms']['a'][m]} / {r[g]['mechanisms']['b'][m]}" for r in metrics.values()))
                for m in MECHANISMS]),
               *table(("程序核验 a+b",*metrics),[(label,*(r[g]["audit"][key] for r in metrics.values()))
                 for key,label in (T_AUDIT|D_AUDIT|Q_AUDIT).items()])]
    if ready:
        paths={"v21.2 V1":prev/"variants"/"V1","离线 V1":root/"offline_variants"/"V1",
               "在线 V1":online_dir/"V1","在线 V3":online_dir/"V3"}
        main+=["## 理想链在线 V1 判错步","",
                *table(("分片","轨迹","步","理想机制",*paths),ideal_errors(prior,paths))]
    main+=["## 局限与规则取值","",
        "- 405 第 1 步的 D 把关联角色事实标为线索，原样复用 D 时无法从该事实取得 P2。",
        "- 离线 Q 仍取原回执，证据编号冻结以维持引用映射。V 缺回执判说不清。在线阶段会按新账本动态选择证据。",
        "- 词匹配收紧只排当前 Q 所列实体词与事实主体词，题目与条件词仍可匹配。引用门禁用 v21.1 总删减规模校准，"
        "各组分别列实际保留率，保留率不等于语义准确率。",
        "- D 冲突要求本步讨论或工具目标出现，历史关联记录只辅助判断角色。成立排除只关闭该对象的冲突，"
        "不连带关闭仅记录它为假设押注的其他对象冲突。",
        "- 多候选交卷优先保留完整出现的有据候选，存在多个命中且无完整有据候选时再查 Q.bet。"
        "V3 使用实际步号回看，未知目标还需非空相同条件和查询词重合。","",
        "## 固定尺完整输出",""]
    for name,raw in raw_scores.items():
        main.extend([f"### {name}","","```text",raw.rstrip("\r\n"),"```",""])
    (root/"REPORT.md").write_text("\n".join(main),encoding="utf8",newline="\n")
    save(root/"REPORT_METRICS.json",dict(gate=gate,ready=ready,metrics=metrics,citations=counts,
        scores={name:headline(x) for name,x in raw_scores.items()}))
    print(json.dumps(gate,ensure_ascii=False))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--prior",type=Path,required=True)
    p.add_argument("--v212",type=Path,required=True)
    args=p.parse_args()
    report(Path(__file__).resolve().parents[1],args.prior,args.v212)
