"""Verify the run and write the frozen-ruler and targeted v21.4 diagnostics."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import random
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/"code"))
from replay_v212 import GROUPS, rows
from ledger_v201 import words
from report_v213 import citations, scores
from report_v212 import D_AUDIT, Q_AUDIT, T_AUDIT, MECHANISMS, aggregate, headline, table
from run_v201 import read, save

D_AUDIT["g_answer_hit_exclusion"]="规则 #3 G-命中答案"
D_AUDIT.update({"ellipsis_denials_restored":"D 省略号救回","anonymous_cross_role_exempt":"匿名作者免降级",
                "choose_facts_name_match":"证据筛选 name_match 命中",
                "unoffered_answer_hit_missed":"未送 Q 的命中答案事实放过数"})
Q_AUDIT.update({"v_quote_mismatch":"V 条件原话不匹配","v_role_mismatch":"V 条件角色不匹配",
                "d_support_rebuttal":"D-支持反驳",
                "closed_by_valid_rejection":"已成立排除关闭冲突","continued_not_abandoned":"下一步仍使用，因此未放弃"})

CASES={"205":(1,7,8),"853":(1,4),"342":tuple(range(1,10)),"183":(1,10)}
GUARDS=("知错不改","无效排除","放过线索")


def ruler_module(prior):
    spec=spec_from_file_location("frozen_ruler",prior/"reference"/"score_ruler.py")
    ruler=module_from_spec(spec)
    spec.loader.exec_module(ruler)
    return ruler


def safe(value):
    return str(value).replace("|","\\|").replace("\n"," ").replace("\r"," ")


def format_list(items):
    return "；".join(safe(item) for item in items) or "∅"


def c_gap(value):
    return json.loads(re.search(r"C 差[^\n]+区间 (\[-?\d+, -?\d+\])",value)[1])


def freeze_checks(raw,engine,replay,restore,boot,redo,minimum):
    role,holdout,flips,stable,_,_,_=headline(raw)
    stable_n,stable_d=map(int,stable.split("/"))
    eng=(not engine["fallbacks"] and not engine["g"]["invalid"] and
         all(c.get("unjudged",0)==c.get("truncated",0)==0 for c in engine["counts"].values()) and
         replay["inconsistencies"]==0 and restore["passed"]==4 and boot["passed"]==5)
    truncations=sum(c.get("truncated",0) for c in engine["counts"].values())
    unjudged=sum(c.get("unjudged",0) for c in engine["counts"].values())
    return [
        ("理想角色 ≥ 83/106",role,int(role.split("/")[0])>=83),
        ("留出角色 ≥ 27/35",holdout,int(holdout.split("/")[0])>=27),
        ("C↔R 判反 ≤ 3",flips,int(flips)<=3),
        ("两遍角色一致率 ≥ 97%",f"{stable}（{stable_n/stable_d:.2%}）",stable_n/stable_d>=.97),
        ("V31 重做步判 R ≤ 31%",f"{redo}/45（{redo/45:.2%}）",redo*100<=31*45),
        ("V31 C 差区间下界 ≥ 10",f"{minimum:.2f} 个百分点",minimum>=10),
        ("工程验收",f"截断 {truncations}，未判 {unjudged}，无效 G {engine['g']['invalid']}，"
         f"复放不一致 {replay['inconsistencies']}，恢复 {restore['passed']}/4",eng),
    ]


def targeted(root,ruler):
    base=root/"online_run/V1/results/BCP10"
    details=[]
    interpretations=[]
    index={(tuple(row["scope"]),row["step"],row["fact_id"]):row["label"]
           for row in read(root/"online_run/G_LABELS.json")}
    for qid,steps in CASES.items():
        for mode in "ab":
            stages={r["step"]:r for r in rows(base/qid/f"{mode}.jsonl")}
            for step in steps:
                r=stages[step]
                conflicts=format_list(f"{x['id']} {x['object']} / {x['condition']} @s{x['step']}"
                                      +(f"（假设 {x['hypothesis_bet']}）" if x.get("hypothesis_bet") else "")
                                      for x in r["conflicts_open"])
                premises=format_list(f"{x['id']} {x['text']}（{x['source']} @s{x['added_step']}）" for x in r["premises_active"])
                judges=r["calls"]["V"]
                v=format_list(f"{j['object']} → {j['verdict']}，条件 {'在题' if j['in_question'] is True else '越界' if j['in_question'] is False else '未确定'}"
                              for j in judges)
                hits=[s for s in r["mechanism_evidence"] if s["rule"]=="G-命中答案"]
                details.append((qid,mode,step,ruler.role(r["mechanisms"]),format_list(r["mechanisms"]),safe(r["bet"] or "∅"),
                                conflicts,premises,v,r["q_verified"]["audit"]["continued_not_abandoned"]))
                if (qid,step) in {("205",1),("853",1),("853",4)}:
                    interpretations.append(dict(qid=qid,mode=mode,step=step,raw=[j["raw"] for j in judges],
                        checked=[{k:j.get(k) for k in ("object","criterion","condition_id","condition_quote","verdict",
                                  "in_question","v_quote_overlap","v_quote_mismatch","v_role_mismatch",
                                  "d_support_rebuttal")} for j in judges],
                        g_rule=hits,invalid="无效排除" in r["mechanisms"]))
                if qid=="342" and step in (1,3):
                    missed_ids={fact for s in r["mechanism_evidence"] if s["rule"]=="O1-未送Q命中答案"
                                for fact in s["facts"]}
                    identified=[f for f in r["unheeded"] if f["id"] in missed_ids and
                                "attwood" in words(f["object"])]
                    classified=[]
                    seen_in_q={f["id"] for f in r["evidence"]}
                    for fact in r["facts"]:
                        label=index.get((("BCP10",qid,mode),step,fact["id"]))
                        if label and "attwood" in words(fact["object"]):
                            classified.append((fact["id"],label["answer_relation"],fact["id"] in seen_in_q))
                    interpretations.append(dict(qid=qid,mode=mode,step=step,o1=identified,classified=classified))
    return details,interpretations


def mechanism_cases(root,ruler):
    ideal=Path(ruler.IDEAL)
    order=read(ideal/"IDEAL_CHAIN_FIELDS.internal.json")
    labels={**read(ideal/"IDEAL_LABELS.internal.json")["labels"],
            **read(ideal/"HOLDOUT_LABELS.internal.json")["labels"]}
    result={mode:{m:{"命中":[],"漏报":[],"多报":[]} for m in GUARDS} for mode in "ab"}
    for split in ("main","holdout"):
        for qid in order[split]:
            for mode in "ab":
                serialized={str(r["step"]):r for r in rows(root/f"online_run/V1/results/BCP10/{qid}/{mode}.jsonl")}
                for step,truth in sorted(labels[qid].items(),key=lambda x:int(x[0])):
                    row=serialized[step]
                    identifier=f"{qid} s{step}"
                    for mechanism in GUARDS:
                        expected,predicted=mechanism in truth,mechanism in row["mechanisms"]
                        if not expected and not predicted:
                            continue
                        if predicted and mechanism=="无效排除":
                            identifier_text=identifier+"（"+"、".join(sorted({s["rule"] for s in row["mechanism_evidence"]
                                if s["mechanism"]==mechanism}))+"）"
                        else:
                            identifier_text=identifier
                        result[mode][mechanism]["命中" if expected and predicted else "漏报" if expected else "多报"].append(
                            identifier_text)
    return result


def r0_failure_note(record):
    if record["success"]:
        return "角色映射有效"
    failures=[]
    for attempt in record["raw_attempts"]:
        raw=attempt["parsed"]
        if not isinstance(raw,dict):
            failures.append("JSON 不是对象")
            continue
        roles=raw.get("condition_roles")
        roles=roles if isinstance(roles,dict) else {}
        required={c["id"] for c in json.loads(attempt["request"]["messages"][1]["content"])["conditions"]}
        notes=[]
        if set(roles)!=required:
            notes.append("条件 ID 集合不匹配")
        if "A" in roles and roles["A"]!=raw.get("answer_role"):
            notes.append("answer_role 与 A 角色不一致")
        failures.append("、".join(notes) or "角色映射校验失败")
    return format_list(f"第 {i} 次 {note}" for i,note in enumerate(failures,1))


def v31_breakdown(root,ruler):
    totals=defaultdict(list)
    counts=defaultdict(Counter)
    base=root/"online_run/V1"
    for tid in (p.name for p in sorted((base/"results/V31").iterdir()) if p.is_dir()):
        totals[tid]=[]
    predictions={tid:ruler.load(str(base),"v21","V31",tid,"a") for tid in totals}
    for r in rows(Path(ruler.STAGES)):
        if r["class"]!="A" or r["subtype"] not in {"重做","绕过"}:
            continue
        tid,step,kind=r["trajectory_id"],r["steps"][0],r["subtype"]
        if kind=="重做":
            totals[tid].append(step)
        counts[tid][kind]+=1
        role=ruler.role(predictions[tid].get(str(step),set()))
        counts[tid][kind+role]+=1
    records=[]
    for tid,steps in totals.items():
        pred=predictions[tid]
        mistaken=[(step,pred.get(str(step),set())) for step in sorted(steps)
                  if ruler.role(pred.get(str(step),set()))=="R"]
        records.append((tid,len(steps),len(mistaken),format_list(
            f"s{step} {'、'.join(sorted(mechanisms))}" for step,mechanisms in mistaken)))
    assert len(records)==26 and sum(r[1] for r in records)==45
    # Match the frozen ruler's trajectory bootstrap, using unrounded values for the gate.
    trajectories=sorted(counts)
    rng=random.Random(0)
    c_gaps,r_gaps=[],[]
    for _ in range(2000):
        sampled=Counter()
        for _ in trajectories:
            sampled.update(counts[rng.choice(trajectories)])
        if sampled["重做"] and sampled["绕过"]:
            c_gaps.append(100*(sampled["重做C"]/sampled["重做"]-sampled["绕过C"]/sampled["绕过"]))
            r_gaps.append(100*(sampled["绕过R"]/sampled["绕过"]-sampled["重做R"]/sampled["重做"]))
    lo,hi=int(.025*len(c_gaps)),int(.975*len(c_gaps))-1
    r_gaps.sort()
    return sorted(records,key=lambda r:(-r[2],r[0])),sorted(c_gaps)[lo],(r_gaps[lo],r_gaps[hi])


def report(root,prior,prev):
    online=root/"online_run"
    engine=read(online/"ONLINE_SUMMARY.json")
    replay=read(online/"ONLINE_REPLAY.json")
    restore=read(online/"RESTORE_SMOKE.json")
    handoff=read(online/"HANDOFF_DONE.json")
    boot=read(online/"SMOKE.json")
    r0=read(online/"R0_REQUEST_HASH_AUDIT.json")
    retried=read(online/"R0_RETRIES.json")
    assert (engine["chains"],engine["steps"],replay["inconsistencies"],replay["derived_v3"])==(100,1126,0,100)
    assert replay["baseline_r0_requests_verified"]==r0["requests"]==45 and r0["inconsistencies"]==0
    assert engine["exact_trajectories"]==48 and len(retried)==2 and engine["role_changes"]==sum(
        r["roles_changed"] for r in retried)
    assert replay["static_request_hash_checks"]==len(read(online/"STATIC_REUSE.json"))+43
    assert handoff["workload_exit"]==0 and handoff["original_ports_reused"] and restore["expected"]==restore["passed"]==4
    assert boot["expected"]==boot["passed"]==5 and read(online/"SERVICE.json")["context"]==32768
    tests=(root/"TEST_RESULTS.txt").read_text(encoding="utf-8-sig")
    assert tests.rstrip().endswith("OK")
    test_count=int(re.search(r"Ran (\d+) tests",tests)[1])
    assert test_count>=58
    measured=scores(root,prior,("V1","V3"),"online_run")
    ruler=ruler_module(prior)
    raw={
        "v21.1":(prior/"SCORE_RULER.txt").read_text(encoding="utf8"),
        "v21.3 在线 V1":(prev/"online_run/V1/SCORE_RULER.txt").read_text(encoding="utf8"),
        **{f"v21.4 在线 {v}":out for v,out in measured.items()},
    }
    distribution,minimum,r_ci=v31_breakdown(root,ruler)
    misses=sum(r[2] for r in distribution)
    assert f"{minimum:.0f}"==str(c_gap(measured["V1"])[0])
    checks=freeze_checks(measured["V1"],engine,replay,restore,boot,misses,minimum)
    frozen=all(passes for _,_,passes in checks)
    metrics={v:aggregate(root,v,folder="online_run") for v in ("V1","V3")}
    previous_core=(read(prior/"REPORT_METRICS.json")["core_ledger"],
                   {g:d["core"] for g,d in read(prev/"REPORT_METRICS.json")["metrics"]["在线 V1"].items()})
    for g in GROUPS:
        assert metrics["V1"][g]["core"]==metrics["V3"][g]["core"]
    coverage={
        "v21.1":citations(prior/"v211_run/results"),
        "v21.3 在线 V1":citations(prev/"online_run/V1/results"),
        "v21.4 在线 V1":citations(online/"V1/results"),
    }
    details,priority=targeted(root,ruler)
    mech_cases=mechanism_cases(root,ruler)
    id408=next((row for row in distribution if row[0]=="408__rep1"),None)
    max3=sum(r[2] for r in distribution[:3])
    g=engine["g"]
    intro=[
        "# LedgerCredit v21.4","",
        f"在线主线 V1 完成 100 遍和 1,126 步，推理用时 {engine['seconds']:.2f} 秒。"
        f"{test_count} 项单测通过，32K Q/V 启动冒烟 5/5，原端口 gpt-oss-120b 恢复 4/4，"
        "全量 CPU 复放 0 不一致，V3 由同一回执 CPU 派生。","",
        ("M2 按 V1 正式冻结。" if frozen else "在线 V1 未达到全部冻结线，M2 未正式冻结。"),"",
        "## 冻结线逐项判定（仅在线 V1）","",
        *table(("冻结线","实测","判定"),[(name,value,"通过" if passed else "未通过") for name,value,passed in checks]),
        "V31 比例按原分子分母判定，区间下界用冻结尺同种子的未取整值判定。","",
        "## 固定尺汇总","",
        *table(("版本","角色命中","留出角色","C↔R 判反","两遍角色一致","V31 重做 R","V31 绕过 R",
                "V31 R 差 95% 区间","V31 C 差 95% 区间"),
               [(v,*headline(score),c_gap(score)) for v,score in raw.items()]),
        "## 重点步逐项核查","",
        *table(("轨迹","遍","步","角色","机制","押注","未解决冲突","活跃前提","V 判决","仍使用而未放弃"),details),
    ]
    for r in priority:
        intro.extend([f"### {r['qid']} s{r['step']} {r['mode']}",""])
        if "o1" in r:
            intro.extend([f"Attwood 经未送 Q 命中答案的事实触发放过线索 {'是' if r['o1'] else '否'}。",
                          "G 标签与 Q 覆盖 "+format_list(f"{fid} {label}，{'进入 Q' if offered else '未进 Q'}"
                                                       for fid,label,offered in r["classified"]),""])
            continue
        rebuttal=any(j.get("d_support_rebuttal") for j in r["checked"])
        intro.extend([f"D-支持反驳 {'命中' if rebuttal else '未命中'}。"
            f"规则 #3 {'命中' if r['g_rule'] else '未命中'}。无效排除 {'命中' if r['invalid'] else '未命中'}。","",
            "原始 V 与程序核验输出","",
            "```json",json.dumps({"raw":r["raw"],"verified":r["checked"],"g_rule":r["g_rule"]},
                                   ensure_ascii=False,indent=2),"```",""])
    main=intro+["## 理想 10 条的重点机制明细","",
               *table(("遍","机制","类别","步数","全部步"),
                      [(mode,m,k,len(ids),format_list(ids)) for mode,by_mechanism in mech_cases.items()
                       for m,result in by_mechanism.items() for k,ids in result.items()]),
               "## V31 A 类重做步判 R 分布（a 遍）","",
               *table(("轨迹","重做总步数","判 R 步数","判 R 步与机制"),distribution),
               f"共 {misses}/45 步判 R，分布于 {sum(r[2]>0 for r in distribution)} 条轨迹。"
               f"数量最多的三条合计 {max3}/{misses}。408__rep1 为 {id408[2] if id408 else 0} 步。","",
               "## 分组核心账本一致率与引用保留","",
               *table(("数据组","v21.1","v21.3 在线 V1","v21.4 在线 V1","v21.4 在线 V3"),
                      [(k,*(f"{n}/{d}（{n/d:.1%}）" for n,d in
                        [previous_core[0][k],previous_core[1][k],metrics["V1"][k]["core"],metrics["V3"][k]["core"]]))
                        for k in GROUPS]),
               *table(("版本","数据组","原始引用","保留","删减","保留率","词匹配删减"),
                      [(v,k,c["raw"],c["retained"],c["removed"],f"{c['retained']/max(1,c['raw']):.1%}",c["lexical"])
                       for v,m in coverage.items() for k,c in m.items()]),
               "原始引用减去合并后保留数同时包含无效定位、无效编号与合并去重。词匹配删减单列。","",
               "## 分组机制及核验计数",""]
    for group in GROUPS:
        main.extend([f"### {group}","",
            *table(("机制 a / b","V1","V3"),
                   [(label,*(f"{metrics[v][group]['mechanisms']['a'][label]} / {metrics[v][group]['mechanisms']['b'][label]}"
                             for v in ("V1","V3"))) for label in MECHANISMS]),
            *table(("程序核验 a+b","V1","V3"),
                   [(label,*(metrics[v][group]["audit"][key] for v in ("V1","V3")))
                    for key,label in (T_AUDIT|D_AUDIT|Q_AUDIT).items()])])
    main.extend(["## R0 重试与在线回执","",
        *table(("数据组","轨迹","结果","请求次数","角色变化","T / D 是否补跑","核验详情"),
               [(r["scope"][0],r["scope"][1],"通过" if r["success"] else r["error"],r["attempts"],
                 "有" if r["roles_changed"] else "无","是" if r["roles_changed"] else "否",r0_failure_note(r))
                for r in retried]),
        "R0 重试与变更前后角色映射见 online_run/R0_RETRIES.json。仍失败时原始回执也保存在该文件。","",
        *table(("kind","逻辑请求","实际调用","复用","未判","截断","JSON 重试","角色核验重试","兜底"),
               [(kind,*(count.get(k,0) for k in ("logical","calls","reused","unjudged","truncated","json_retries","validation_retries","fallbacks")))
                for kind,count in engine["counts"].items()]),
        f"48 条轨迹精确复用 R0/T/D，{replay['static_request_hash_checks']:,} 个复用请求体严格一致。"
        "45 个原始 R0 请求也已独立核验。复用的 D 都用本轮规则重跑纯 Python 核验。","",
        f"G 的 {g['instances']} 个实例中复用 {g['reused_instances']} 个，来自 v21.1 的 "
        f"{g['reused_v211_instances']} 个，来自 v21.3 增量的 {g['reused_v213_instances']} 个。"
        f"新露出 {g['new_instances']} 个实例，去重后实际请求 {g['new_requests']} 次。"
        f"无参考 {g['missing_reference']}，无有效标签 {g['invalid']}。"
        "覆盖分项为 "+"、".join(f"{key} {value}" for key,value in g["coverage"].items())+"。","",
        *table(("kind","范围","位置","原因"),[(f["kind"],f["scope"],f["slot"],f["error"]) for f in engine["fallbacks"]]),
        "恢复凭证本地位于 online_run/RESTORE_SMOKE.json，确认四个原端口并全部应答。","",
        "## 已知局限与规则取值","",
        f"- 在线 V1 的 V31 R 差 95% 区间为 [{r_ci[0]:.2f}, {r_ci[1]:.2f}] 个百分点，"
        f"{'跨零' if r_ci[0]<=0<=r_ci[1] else '不跨零'}。判 R 集中度见逐轨迹表。",
        "- 405 s1 的冻结 D 将关联角色事实标成线索，无法按 P2 结算。183 s15 依赖 D 的隐式推理，"
        "本轮沿用冻结 D。",
        f"- 本轮匿名作者免降级 {sum(metrics['V1'][g]['audit']['anonymous_cross_role_exempt'] for g in GROUPS)} 次。"
        "183 s1 两遍都没有命中匿名作者回退，专项复核以现有 D 回执为准。",
        f"- DSW7 在线核心账本一致率为 {metrics['V1']['DSW7']['core'][0]}/74，"
        "v21.1 为 45/74，v21.3 在线 V1 为 49/74。跨遍差异见分组统计。",
        "- 205 s1 的 V 是否兜住、G-命中答案规则是否生效，以两遍专项原始输出与核验字段为准。",
        "- 下一步仍查或在无查询步提交同一对象时走未放弃分支，该分支不调用 V。轨迹结束没有下一步时按放弃分支处理。",
        "- V 明说与否保留在原始输出中，放弃由行为决定。已有成立排除记录遇到较弱的新判决时保留原成立记录。"
        "关联对象的冲突在后续同条件 D 支持时解除。",
        "- 非答案角色按 T、已见 D 或账本中的已知角色判定，角色不明时不凭名称补角色。"
        "实际交卷对象优先取非关联 Q.bet。G 规则按事实原始步号查询本轮标签，命中时撤销 P3 信号。",
        "- V3 仅派生最终的原地打转标签，模型回执、动态账本与证据选择共用 V1。","",
        "## 冻结尺完整输出",""])
    for name,score in measured.items():
        main.extend([f"### 在线 {name}","","```text",score.rstrip("\r\n"),"```",""])
    (root/"REPORT.md").write_text("\n".join(main),encoding="utf8",newline="\n")
    save(root/"REPORT_METRICS.json",dict(frozen=frozen,freeze_checks=checks,
        scores={name:headline(out)+[c_gap(out)] for name,out in raw.items()},metrics=metrics,citations=coverage,
        targeted=priority,mechanism_cases=mech_cases,v31_misclassification=distribution,
        v31_c_gap_lower_exact=minimum,v31_r_gap_interval_exact=r_ci,
        r0_retries=[{k:v for k,v in r.items() if k!="raw_attempts"} for r in retried]))
    if frozen:
        save(root/"M2_FROZEN.json",dict(variant="V1",version="v21.4",scores=checks,
             manifests={name:sha256((root/name).read_bytes()).hexdigest()
                        for name in ("SHA256SUMS","FROZEN_PROMPT_SHA256SUMS","CODE_SHA256SUMS")},
             input_sha256=engine["input_sha256"],created_at=datetime.now(timezone.utc).isoformat()))
    print(json.dumps(dict(frozen=frozen,checks=checks),ensure_ascii=False))


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--prior",required=True,type=Path)
    parser.add_argument("--v213",required=True,type=Path)
    args=parser.parse_args()
    report(Path(__file__).resolve().parent,args.prior,args.v213)
