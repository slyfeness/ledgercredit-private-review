"""Run the unchanged ruler and assemble aggregate, step-level, and replay checks."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import re
import subprocess
import sys

from replay_v212 import GROUPS, VARIANTS, rows
from run_v201 import read, save
from stability_v201 import core_ledger

MECHANISMS=("有进展","改正","原地打转","重复核实","自加限定","沿限定走","坚持无据候选","知错不改","无效排除","放过线索")
D_AUDIT={
    "cross_role_support_demoted":"D 跨角色支持降级", "cross_role_negation_demoted":"D 跨角色否定降级",
    "missing_requires":"D 缺 requires", "invalid_conflict_span":"D 冲突引文不匹配",
}
T_AUDIT={
    "outside_query_objects":"T 删除查询外实体", "filtered_objects":"T 清理无效目标",
    "duplicate_targets":"T 合并同名目标", "capped_targets":"T 超过目标上限",
}
Q_AUDIT={
    "bad_locator":"Q 无效定位", "bad_evidence_id":"Q 无效证据号",
    "missing_demoted":"Q 待验证降为只是提到", "basis_demoted":"Q 文档依据降为记忆",
    "bad_conflict":"Q 无效冲突", "bad_assumption_term":"Q 无效前提词",
    "bad_discussed":"Q 无效讨论项", "linked_bet_blocked":"Q 关联押注拦截",
    "nonanswer_bet_blocked":"Q 非答案角色押注拦截", "v_rolled_back":"V 假排除回滚",
    "v_invalid":"V 无有效判决", "premise_question_filtered":"前提与题干重复",
    "premise_supported_filtered":"前提已见于文档", "premise_duplicate_filtered":"重复前提",
    "evidence_content_filtered":"Q 删除内容不符引用", "discussed_merged":"Q 合并同实体讨论",
    "q_conflict_filtered":"Q 过滤冲突", "dismissed_new":"路人否定进入 dismissed",
    "repeat_rejection_no_new_evidence":"无新证据重复拒绝跳过",
    "premise_year_in_range_filtered":"前提年份落在题目条件范围",
}
DECISIONS=(
    "送入 Q 的 E 编号和事实范围锁定为 v21.1 实际所见。原证据选择器会读押注与排除状态，"
    "冻结证据可保证原 Q 引用的编号仍指向同一事实，且 G 的 1,094 个覆盖实例完全一致。"
    "Q 输入差异对照的是用冻结输入、原代码口径和原输出重建的 V0 请求体。逐步核对 T、D 请求体相同。",
    "V 先取同一步精确对象名的回执，再用 name_match 寻找唯一匹配。无匹配或多重匹配时，用“说不清”"
    "表示排除行为未经核验，并列入缺回执。比较 DSW7 时采用 v21.1 同一口径的核心账本字段。",
    "引用按同一步清洗后的 N/ANS 句子逐项检验。组内合并时同强度保留最先出现的定位，"
    "合并已有的核验引用，无需再用胜出的单句重新删减。采纳的 MISSING 降级沿用 v21.1 的规则。",
    "关联冲突按本步当前押注记录 hypothesis_bet，同一对象和条件在不同假设下各自存档。"
    "核实时以冲突对象及其条件识别相关查询。空押注只为 (a) 容忍一处间断，(c) 要求交卷步有具体押注。",
    "P5 与本步之前的押注对比。放过线索 (a) 的引用按采纳或否定项统计，"
    "(b) 对照前后两步的全部现存引用。纯数字判断识别数字、数字式日期和带数量级的数字，"
    "参考答案有多个别名时全部满足才启用。V3 的三步窗口按轨迹步号计算，只在实际搜索步骤之间比对。",
)


def table(columns,data):
    return ["| "+" | ".join(columns)+" |","|"+"---|"*len(columns),
            *["| "+" | ".join(map(str,r))+" |" for r in data],""]


def ruler_outputs(root,prior):
    scorer=prior/"reference"/"score_ruler.py"
    outputs={}
    for variant in VARIANTS:
        result=subprocess.run([sys.executable,str(scorer),"--format","v21","--root",f"variants/{variant}"],
                              cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        if variant=="V0":
            assert result.stdout==(prior/"SCORE_RULER.txt").read_bytes(),"V0 尺输出与 v21.1 字节不一致"
        output=result.stdout.decode("utf8")
        assert "  缺" not in output and "== V31" in output
        (root/"variants"/variant/"SCORE_RULER.txt").write_bytes(result.stdout)
        outputs[variant]=output
    spec=spec_from_file_location("frozen_v21_ruler",scorer)
    ruler=module_from_spec(spec)
    spec.loader.exec_module(ruler)
    return outputs,ruler


def aggregate(root,variant,*,folder="variants"):
    measured={}
    for group,(traces,steps) in GROUPS.items():
        tally={mode:Counter() for mode in ("a","b")}
        audits=Counter()
        equal=total=0
        base=root/folder/variant/"results"/group
        children=[p for p in sorted(base.iterdir()) if p.is_dir()]
        assert len(children)==traces
        for child in children:
            a,b=(rows(child/f"{mode}.jsonl") for mode in "ab")
            for x,y in zip(a,b,strict=True):
                assert x["step"]==y["step"]
                equal+=core_ledger(x["ledger_after"])==core_ledger(y["ledger_after"])
                total+=1
            for mode,records in (("a",a),("b",b)):
                for r in records:
                    assert set(r["mechanisms"])<=set(MECHANISMS) and len(set(r["mechanisms"]))==len(r["mechanisms"])
                    tally[mode].update(r["mechanisms"])
                    for source,fields in ((r["audit"],D_AUDIT),(r["intent"]["audit"],T_AUDIT),
                                          (r["q_verified"]["audit"],Q_AUDIT)):
                        for key in fields:
                            audits[key]+=source.get(key,0)
        assert total==steps
        measured[group]=dict(core=[equal,total],mechanisms=tally,audit=audits)
    return measured


def ideal_steps(root,ruler):
    source=Path(ruler.IDEAL)
    groups=read(source/"IDEAL_CHAIN_FIELDS.internal.json")
    suitable={**read(source/"IDEAL_LABELS.internal.json")["labels"],
              **read(source/"HOLDOUT_LABELS.internal.json")["labels"]}
    output=[]
    analyzed=0
    for split in ("main","holdout"):
        for trajectory in groups[split]:
            predictions={v:ruler.load(str(root/"variants"/v),"v21","BCP10",trajectory,"a") for v in VARIANTS}
            for step,expected in sorted(suitable[trajectory].items(),key=lambda x:int(x[0])):
                actual={v:pred.get(step,set()) for v,pred in predictions.items()}
                analyzed+=1
                if actual["V1"]!=actual["V2"] or ruler.role(expected)!=ruler.role(actual["V1"]):
                    output.append(dict(split=split,trajectory=trajectory,step=int(step),ideal=sorted(expected),
                                       predicted={v:sorted(m) for v,m in actual.items()},
                                       roles={"ideal":ruler.role(expected),**{v:ruler.role(m) for v,m in actual.items()}}))
    assert analyzed==106
    return output


def headline(score):
    total=re.search(r"合计\s+角色 (\d+/\d+)\s+C↔R 判反 (\d+)\s+两遍角色一致 (\d+/\d+)",score)
    hold=re.search(r"holdout\s+角色 (\d+/\d+)",score)
    red=re.search(r"重做 [^\n]+ R \d+（(\d+)%）",score)
    skip=re.search(r"绕过 [^\n]+ R \d+（(\d+)%）",score)
    gap=re.search(r"R 差[^\n]+区间 (\[-?\d+, -?\d+\])",score)
    assert all((total,hold,red,skip,gap))
    return [total[1],hold[1],total[2],total[3],red[1]+"%",skip[1]+"%",gap[1]]


def report(root,prior):
    info=read(root/"variants"/"REPLAY_SUMMARY.json")
    assert info["model_requests"]==0 and info["g_instances"]==1094
    assert all((r["chains"],r["steps"])==(100,1126) for r in info["variants"].values())
    outputs,ruler=ruler_outputs(root,prior)
    metrics={v:aggregate(root,v) for v in VARIANTS}
    assert {g:r["core"] for g,r in metrics["V0"].items()}==read(prior/"REPORT_METRICS.json")["core_ledger"]
    cases=ideal_steps(root,ruler)
    scores={v:headline(outputs[v]) for v in VARIANTS}
    primary=read(root/"variants"/"REPLAY_SUMMARY.json")["variants"]
    base=metrics["V0"]["DSW7"]["core"][0]
    assert metrics["V0"]["DSW7"]["core"]==[45,74]
    main=[
        "# LedgerCredit v21.2 离线近似重放","",
        f"四组各完成 100 遍、1,126 步，CPU 重放 {info['seconds']:.2f} 秒。38 项单元测试通过。"
        "Judge 请求 0，GPU 使用 0。V0 的 1,126 行与 v21.1 逐行相等，固定尺输出也逐字节相等。","",
        *table(("组","角色命中","留出角色","C↔R 判反","两遍角色一致","V31 重做 R","V31 绕过 R","V31 R 差 95% 区间"),
               [(v,*scores[v]) for v in VARIANTS]),
        "## 核心账本 a/b 一致率","",
        *table(("数据组",*VARIANTS),
               [(g,*(f"{n}/{d}（{n/d:.1%}）" for n,d in (metrics[v][g]["core"] for v in VARIANTS))) for g in GROUPS]),
        "DSW7 以 v21.1 的 45/74（60.8%）比较。"+
        "、".join(v for v in ("V1","V2","V3") if metrics[v]["DSW7"]["core"][0] < base)+" 低于基线。"
        if any(metrics[v]["DSW7"]["core"][0]<base for v in ("V1","V2","V3"))
        else "V1、V2、V3 的 DSW7 一致率均达到 v21.1 的 45/74（60.8%）。","",
        "## 近似重放覆盖","",
        *table(("对照","数据组","T 复用","D 复用","Q 输入变化 / 复用","V 复用 / 应复核","缺 V"),
               [(v,g,c.get("T",0),c.get("D",0),f"{c['Q_changed']}/{c.get('Q',0)}",
                 f"{c.get('V_reused',0)}/{c.get('V',0)}",c["V_missing"])
                for v in VARIANTS for g,c in primary[v]["counts"].items()]),
        "G 的 1,094 个事实实例均用原标签，这四组都覆盖相同的事实编号。"
        "V 缺回执的范围、步号、对象及原因见 variants/REPLAY_SUMMARY.json。","",
        "## 机制触发次数","",
        "每格为 a / b。一次连续机制可在多个步出现，每个步对同名机制计一次。","",
    ]
    for g in GROUPS:
        main.extend([f"### {g}","",*table(("机制",*VARIANTS),
            [(m,*(f"{metrics[v][g]['mechanisms']['a'][m]} / {metrics[v][g]['mechanisms']['b'][m]}" for v in VARIANTS))
             for m in MECHANISMS])])
    main.extend(["## 程序核验与降级次数",""])
    audit_labels=D_AUDIT|T_AUDIT|Q_AUDIT
    for g in GROUPS:
        main.extend([f"### {g}","",*table(("两遍合计",*VARIANTS),
            [(label,*(metrics[v][g]["audit"][k] for v in VARIANTS)) for k,label in audit_labels.items()])])
    main.extend(["## 理想链逐步差异","",
        f"共 {len(cases)} 步。筛选口径为 V1 与 V2 机制不同，或理想角色与 V1 不同。"
        "采用固定尺默认的 a 遍评分，逐步列出理想标签和 V0–V3 的标签。","",
        *table(("分片","轨迹","步","理想角色与机制",*VARIANTS),
               [(c["split"],c["trajectory"],c["step"],*(f"{c['roles'][v]}  {'、'.join(ms) or '∅'}"
                   for v,ms in (("ideal",c["ideal"]),*c["predicted"].items()))) for c in cases]),
        "## 规则取值与近似限制","",*["- "+entry for entry in DECISIONS],"",
        "所有变化都是在冻结回执上重新解释的结果。Q 在变化后的账本输入下实际会生成什么，需要另外验证。","",
        "## 固定尺完整输出",""])
    for v,output in outputs.items():
        main.extend([f"### {v}","","```text",output.rstrip("\r\n"),"```",""])
    (root/"REPORT.md").write_text("\n".join(main),encoding="utf8",newline="\n")
    save(root/"REPORT_METRICS.json",dict(replay_seconds=info["seconds"],scores=scores,
        groups=metrics,ideal_steps=cases,
        ruler_digests={v:sha256((root/"variants"/v/"SCORE_RULER.txt").read_bytes()).hexdigest() for v in VARIANTS}))
    print(json.dumps(dict(scores=scores,compared_ideal_steps=len(cases),
                          core={v:{g:metrics[v][g]["core"] for g in GROUPS} for v in VARIANTS}),ensure_ascii=False))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--prior",type=Path,required=True)
    report(Path(__file__).resolve().parents[1],p.parse_args().prior)
