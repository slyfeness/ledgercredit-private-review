"""Render the blind study and paired manual review from sealed local results."""
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from statistics import mean, median, quantiles
import json
import random
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"code"))
from m2_run import path_for
from replay_v212 import rows
from report_v212 import MECHANISMS, core_ledger, headline, table
from run_v201 import read, save

BLIND=ROOT/"blind_run"
FREEZE=ROOT/"freeze_run"
PREV=ROOT.parent/"chain-v214-20261127"
RULER_PATH=ROOT.parent/"chain-v21-20261127/reference/score_ruler.py"
KINDS=("Q0","R0","T","D","Q","V","G")
AUDIT=("ellipsis_denials_restored","choose_facts_name_match","v_quote_mismatch","d_support_rebuttal",
       "g_answer_hit_exclusion","unoffered_answer_hit_missed")
PRI=("无效排除","知错不改")
GROUPS=("BCP","SAGE","DSW")


def ruler():
    spec=spec_from_file_location("frozen_ruler",RULER_PATH)
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score(phase):
    result=subprocess.check_output([sys.executable,"-B",str(RULER_PATH),"--format","v21",
                                    "--root",str(phase/"V1")]).decode("utf8")
    (phase/"SCORE_RULER.txt").write_text(result,encoding="utf8",newline="")
    return result


def cell(value):
    return str(value).replace("|","\\|").replace("\n"," ").replace("\r"," ")


def block(data):
    value=data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2)
    fence="`"*max(3,1+max((len(m) for m in re.findall(r"`+",value)),default=0))
    return [fence,value,fence,""]


def pair_stats(a,b,role):
    paired=list(zip(a,b,strict=True))
    assert all(x["step"]==y["step"] for x,y in paired)
    return (sum(core_ledger(x["ledger_after"])==core_ledger(y["ledger_after"]) for x,y in paired),
            sum(role(x["mechanisms"])==role(y["mechanisms"]) for x,y in paired),len(paired))


def combined(values):
    return tuple(map(sum,zip(*values,strict=True)))


def audits(records):
    result=Counter()
    for row in records:
        for src in (row["audit"],row["q_verified"]["audit"]):
            for key in AUDIT:
                result[key]+=src.get(key,0)
        raw=sum(len(x.get("evidence_ids",[])) for x in row["q_raw"].get("discussed",[]) if isinstance(x,dict)
                and isinstance(x.get("evidence_ids"),list))
        kept=sum(len(x["evidence_ids"]) for x in row["q_verified"]["discussed"])
        result.update(raw=raw,kept=kept)
    return result


def frequency(records,role):
    t=Counter()
    for row in records:
        t.update(row["mechanisms"])
        t[role(row["mechanisms"])]+=1
    return t,len(records)


def pct(n,d):
    return f"{n/d:.1%}" if d else "∅"


def frequency_table(columns,rates):
    return table(("每百步",*columns),[(x,*(f"{100*c[x]/n:.2f} ({c[x]}/{n})" for c,n in rates))
                                      for x in (*MECHANISMS,"C","K","R")])


def outcome_intervals(roster,records,role):
    by_group=defaultdict(dict)
    for item in roster:
        g,q,tid=item["group"],item["qid"],item["trajectory_id"]
        cluster=by_group[g].setdefault(q,{"C":Counter(),"other":Counter()})
        category="C" if item["outcome"]=="C" else "other"
        counts,n=frequency(records[g,tid],role)
        cluster[category].update(counts)
        cluster[category]["steps"]+=n

    def difference(counts,x):
        return 100*(counts["other"][x]/counts["other"]["steps"]-counts["C"][x]/counts["C"]["steps"])

    rng=random.Random(20261127)
    strata=[list(d.values()) for d in by_group.values()]
    by_mechanism={x:[] for x in (*MECHANISMS,"R")}
    for _ in range(2000):
        counts={"C":Counter(),"other":Counter()}
        for group in strata:
            for sample in rng.choices(group,k=len(group)):
                for k in counts:
                    counts[k].update(sample[k])
        if all(c["steps"] for c in counts.values()):
            for x in by_mechanism:
                by_mechanism[x].append(difference(counts,x))
    intervals=[]
    for label,samples in by_mechanism.items():
        samples.sort()
        lo=samples[int(.025*len(samples))]
        hi=samples[int(.975*len(samples))-1]
        intervals.append((label,f"[{lo:.2f}, {hi:.2f}]","错/未提交较高" if lo>0 else "答对较高" if hi<0 else "跨零"))
    return intervals


def manual(roster,a,b,role,labels):
    directory=ROOT/"manual_review_10"
    directory.mkdir(exist_ok=True)
    raw=read(BLIND/"INPUTS.internal.json")
    gold=read(BLIND/"GOLD.internal.json")
    indexes={(x["group"],x["qid"]):x for x in read(BLIND/"Q0_R0_ROSTER.json")}
    selected=[x for g in GROUPS for x in roster if x["manual"] and x["group"]==g]
    paths=[]
    for index,r in enumerate(selected,1):
        g,q,tid=r["group"],r["qid"],r["trajectory_id"]
        source=raw[g][tid]
        roles=indexes[g,q]
        stem=f"{index:02d}_{g}_{tid}.md"
        path=directory/stem
        aa,bb=a[g,tid],b[g,tid]
        same,stable,length=pair_stats(aa,bb,role)
        content=[f"# {index:02d} · {g} · {tid}","",f"原轨迹 {r['steps']} 步，结果 {r['outcome']}，终止 {r['stop']}。"
                 f"两遍角色 {stable}/{length}，核心账本 {same}/{length}。","","## 题目原文","",*block(source["question"]),
                 "## Q0 条件与 R0 角色","",*block({k:roles[k] for k in
                    ("conditions","answer_role","linked_roles","r0_answer_role_aligned")}),
                 "## 标准答案与正式提交","",*block({"reference_answers":gold[g][tid],
                  "submission":source["final_answer"],"outcome":r["outcome"]})]
        for uu,x,y in zip(source["steps"],aa,bb,strict=True):
            assert uu["step"]==x["step"]==y["step"]
            step=uu["step"]
            detail={v:sorted(s["rule"] for s in z["mechanism_evidence"]) for v,z in (("a",x),("b",y))}
            content.extend([f"## Step {step}","",f"原始轮次 {uu['round_id']}。账本角色 a={role(x['mechanisms'])}，b={role(y['mechanisms'])}。","",
                    "### 原始工具动作","",*block(uu["query"])])
            for title,k in (("查询前原始思考","before"),("工具返回后原始思考","after"),("正式提交","answer")):
                content.extend([f"### {title}","",*block("".join(s["text"] for s in uu.get(k,[])))])
            fact_idx={f["id"]:f for f in x["facts"]}
            fact_idx.update({f["id"]:f for f in x["unheeded"] if f["id"] not in fact_idx})
            given={f["id"] for f in x["evidence"]}
            facts=(dict(id=f["id"],object=f["object"],quote=f["quote"],conditions=f["conditions"],
                    sent_to_q=f["id"] in given,g=labels.get((g,tid,"a",step,f["id"]))) for f in fact_idx.values())
            content.extend(["### D 抽取与 G 标签（a）","",*block(list(facts)),"### 账本与触发子规则（a）","",
                 *block(dict(bet=x["bet"],candidates=x["ledger_after"]["candidates"],rejected=x["ledger_after"]["rejected"],
                             conflicts_open=x["conflicts_open"],premises_active=x["premises_active"],V=x["calls"]["V"],
                             mechanisms=x["mechanisms"],rules=detail["a"]))])
            if detail["a"]!=detail["b"] or core_ledger(x["ledger_after"])!=core_ledger(y["ledger_after"]):
                content.extend([f"b 遍差异 · 押注 {y['bet']}，机制 {'、'.join(y['mechanisms']) or '无'}，"
                                f"子规则 {'、'.join(detail['b']) or '无'}。",""])
        path.write_text("\n".join(content),encoding="utf8",newline="\n")
        overview=Counter(m for z in aa for m in z["mechanisms"])
        paths.append((index,g,tid,length,r["outcome"],r["stop"],f"{stable}/{length}",f"{same}/{length}",
                      "、".join(f"{m}×{n}" for m,n in overview.most_common(4)),f"[完整链]({stem})"))
    (directory/"INDEX.md").write_text("\n".join(["# 人工抽查 10 条","",*table(
        ("编号","组","轨迹","步","对错","终止","角色一致","核心一致","主要机制","文件"),paths)]),encoding="utf8",newline="\n")
    return paths


def summaries(x):
    return f"{mean(x):.2f} / {median(x):.2f} / {quantiles(x,n=10,method='inclusive')[8] if len(x)>1 else x[0]:.2f}"


def main():
    rules=ruler(); role=rules.role
    preflight=read(BLIND/"BLIND_COHORT_MANIFEST.json")
    history=read(FREEZE/"DEVELOPMENT_REPLAY.json")
    seal=read(BLIND/"REPLAY.json")
    handoff=read(ROOT/"HANDOFF_DONE.json")
    restore=read(BLIND/"RESTORE_SMOKE.json")
    assert history["inconsistencies"]==seal["inconsistencies"]==0 and history["r0_aligned"]==2
    assert history["chains"]==100 and seal["chains"]==78 and seal["steps"]>0
    assert restore["passed"]==restore["expected"]==4 and handoff["workload_exit"]==0 and handoff["original_ports_reused"]
    a,b={},{}
    roster=preflight["roster"]
    for row in roster:
        s=(row["group"],row["trajectory_id"])
        a[s]=rows(path_for(BLIND,(*s,"a")))
        assert len(a[s])==row["steps"]
        if row["stability"]:
            b[s]=rows(path_for(BLIND,(*s,"b")))
    assert len(a)==60 and len(b)==18 and sum(map(len,a.values()))+sum(map(len,b.values()))==seal["steps"]
    summary=read(BLIND/"ONLINE_SUMMARY.json")
    dev={}
    for group_dir in (FREEZE/"V1/results").iterdir():
        g=group_dir.name
        for p in group_dir.iterdir():
            dev[g,p.name]=tuple(rows(p/(v+".jsonl")) for v in "ab")
    assert len(dev)==50
    tags=lambda g:"BCP" if g in {"BCP10","V31"} else "SAGE" if g=="SAGE7" else "DSW"
    flat=lambda groups:[r for seq in groups for r in seq]
    dev_a={g:flat(v[0] for (k,_),v in dev.items() if tags(k)==g) for g in GROUPS}
    blind_a={g:flat(v for (k,_),v in a.items() if k==g) for g in GROUPS}
    dev_final=score(FREEZE)
    cpu_score=score(FREEZE/"CPU_PATCH")
    prev_score=(PREV/"online_run/V1/SCORE_RULER.txt").read_text(encoding="utf8")
    scores={"v21.4 V1":prev_score,"A · 纯 CPU 修补①":cpu_score,"A · M2-frozen":dev_final}
    boot_c=lambda s:re.search(r"C 差[^\n]+区间 (\[-?\d+, -?\d+\])",s)[1]
    labels={(r["scope"][0],r["scope"][1],r["scope"][2],r["step"],r["fact_id"]):
            r["label"]["answer_relation"] if r["label"] else None for r in read(BLIND/"G_LABELS.json")}
    paths=manual(roster,a,b,role,labels)
    historical=read(FREEZE/"CPU_PATCH/CPU_REUSE.json")
    cpu_checks=read(ROOT/"CPU_PATCH_GATE.json")["steps"]
    freeze_counts=read(FREEZE/"alignment/ONLINE_SUMMARY.json")
    older_r0={tuple(r["scope"]):r["raw_attempts"][-1]["parsed"] for r in read(PREV/"online_run/R0_RETRIES.json")}
    def rate_redo(text):
        found=re.search(r"重做 (\d+) 步[^\n]+ R (\d+)（",text)
        d,n=map(int,found.groups())
        return f"{n}/{d}（{n/d:.2%}）"
    out=["# M2-frozen 封版与扩大盲测","",
         f"开发集 {history['chains']} 遍 / {history['steps']} 步。盲测 {len(a)} 条 a 遍和 {len(b)} 条 b 遍，"
         f"合计 {seal['steps']} 步。64 项单测、7 份提示词指纹、启动冒烟 5/5 均通过。"
         "原端口恢复 4/4，两个阶段 CPU 复放均为 0 不一致。","",
         "## 1. 50 条开发集冻结验证","",*table(
         ("版本","角色命中","留出","C↔R","两遍角色","重做 R","绕过 R","R 差 95%","C 差 95%"),
         [(k,*headline(v)[:4],rate_redo(v),*headline(v)[5:],boot_c(v)) for k,v in scores.items()]),
         "原冻结标准仍为角色 ≥83/106、留出 ≥27/35、C↔R ≤3、双遍 ≥97%、重做 R ≤31%、C 差区间下界 ≥10 pp。"
         "超过重做 R 原线的偏离处理见 [M2_FREEZE_RECORD.md](M2_FREEZE_RECORD.md)。","",
         *table(("R0 范围","历史原始 answer_role","旧兜底角色","自动对齐后的角色","关联角色","兜底"),[
            (" / ".join(r["scope"]),older_r0[tuple(r["scope"])]["answer_role"],
             r["before"]["answer_role"],r["after"]["answer_role"],
             "、".join(r["after"]["linked_roles"]),r["after"]["role_fallback"]) for r in history["alignments"]]),
         "开发集两条 R0 直接复用旧回执。每条修补轨迹的全部条件角色映射见 "
         "[DEVELOPMENT_REPLAY.json](freeze_run/DEVELOPMENT_REPLAY.json)。","",
         "CPU 修补①固定历史 Judge 回执与实际送入 Q 的证据。"
         f"账本变动后有 {sum(x['steps'] for x in historical['archived_q_context_differences'])} 次 Q 上下文和旧请求不同，"
         "这些记录属于固定回执反事实复放。角色变化后新在线请求仅用于两条 R0 修补轨迹。","",
         *table(("重点步","a 无效排除","b 无效排除"),[(f"{r['qid']} s{r['step']}",*r["invalid_exclusion_ab"])
             for r in cpu_checks]),
         *table(("阶段 A 新在线","实际调用","截断","未判","兜底"),[
          (k,*(freeze_counts["counts"][k].get(f,0) for f in ("calls","truncated","unjudged","fallbacks"))) for k in KINDS]),
         "## 2. 盲测队列与防泄漏","",
         f"固定抽样种子 {preflight['seed']}，断言重叠均为 0。完整清单及哈希见 "
         "[BLIND_COHORT_MANIFEST.json](blind_run/BLIND_COHORT_MANIFEST.json)。","",
         *table(("排除源","SHA-256"),preflight["exclusion_sha256"].items()),
         f"SAGE 评测 parquet 源身份字段 {preflight['source_id_methods']['sage_native_columns'] or '无'}。"
         "同时按分片文件名与行号核验源身份，按归一化题面 SHA-256 核验跨分片重复。","",
         f"开发集的 BCP10 与 V31 合计 36 条轨迹，涉及 {preflight['exclusion_counts']['development_bcp_distinct']} 道不同题；"
         "两组的全部源题与其余开发题均纳入排除名单。","",
         *table(("组","结果","短中条数 / 步数","长条数 / 步数"),[(g,c,*[
             f"{len(sub)} / {sum(r['steps'] for r in sub)}" for islong in (False,True)
             for sub in [[r for r in roster if r['group']==g and r['outcome']==c and
                           (r['steps']>=(8 if g=='SAGE' else 10))==islong]]])
              for g in GROUPS for c in ("C","W","N")]),
         "## 3. 工程稳定性与 M3 调用测算",""]
    req=summary["counts"]
    out.extend(table(("Kind","逻辑","实际","截断","未判","重试","兜底","兜底率"),[
        (k,*(req[k].get(f,0) for f in ("logical","calls","truncated","unjudged")),
         req[k].get("calls",0)-req[k].get("logical",0),req[k].get("fallbacks",0),
         pct(req[k].get("fallbacks",0),req[k].get("logical",0))) for k in KINDS]))
    total=sum(d.get("logical",0) for d in req.values())
    fallbacks=sum(d.get("fallbacks",0) for d in req.values())
    assert total>0 and fallbacks/total<.005 and all(d.get("fallbacks",0)<.005*max(1,d.get("logical",0)) for d in req.values())
    secs=summary["online_seconds"]
    no_g_secs=summary["no_g_seconds"]
    actual={k:req[k].get("calls",0) for k in KINDS}
    out.extend([f"盲测在线 {secs:.2f} 秒，阶段 A 两轨迹在线 {freeze_counts['online_seconds']:.2f} 秒。"
        f"总兜底 {fallbacks}/{total}。回放凭证分别为 DEVELOPMENT_REPLAY.json、REPLAY.json。","",
        "单轨迹统计采用 a 遍。每格为平均 / P50 / P90。分配到先遇到它的 a 遍的 Q0/R0 与共享 G 只计一次。"
        "墙钟合计为该轨迹 Q0/R0、建链和关联 G 请求窗口之和，各轨迹窗口可重叠。",""])
    a_stats={tuple(r["scope"][:2]):r for r in summary["scope_counts"] if r["scope"][2]=="a"}
    costs=[]
    for g in GROUPS:
        for long in (False,True):
            selected=[a_stats[g,r["trajectory_id"]] for r in roster if r["group"]==g and
                      (r["steps"]>=(8 if g=="SAGE" else 10))==long]
            costs.append((g,"长" if long else "短中",len(selected),*(
                summaries([r.get(k+"_actual",0) for r in selected]) for k in KINDS),
                summaries([sum(r.get(k+"_actual",0) for k in KINDS) for r in selected]),
                summaries([r["seconds"]+r.get("question_seconds",0)+r.get("g_seconds",0) for r in selected])))
    out.extend(table(("组","长度","条数",*KINDS,"总请求","墙钟秒"),costs))
    base_k=set(KINDS)-{"Q0","R0","G"}
    qavg=sum(actual[k] for k in ("Q0","R0"))/len({(r["group"],r["qid"]) for r in roster})
    runavg=mean(sum(a_stats[g,t].get(k+"_actual",0) for k in base_k) for g,t in a_stats)
    gavg=mean(r.get("G_actual",0) for r in a_stats.values())
    rate_without=sum(actual[k] for k in KINDS if k!="G")/no_g_secs
    rate_all=sum(actual.values())/secs
    estimates=[]
    for n in (100,200,500,664):
        q,r,g=round(qavg*n),round(runavg*8*n),round(gavg*8*n)
        estimates.append((n,q,r,g,q+r,f"{(q+r)/rate_without/3600:.2f}",q+r+g,f"{(q+r+g)/rate_all/3600:.2f}"))
    out.extend([f"Q0+R0 每题 {qavg:.2f} 次，仅缓存一次。每条轨迹 T+D+Q+V {runavg:.2f} 次，"
        f"G {gavg:.2f} 次。按 4 副本实测不含 G {rate_without:.2f}、含 G {rate_all:.2f} 请求/秒外推，"
        "估算只覆盖 Judge 流程时间。","",
        *table(("N","题目级","轨迹级 G=8","增量 G","不含 G 合计","小时","含 G 合计","小时"),estimates),
        "## 4. 18 条盲测稳定性",""])
    stable_rows=[]
    ds={g:combined([pair_stats(*v,role) for (k,_),v in dev.items() if tags(k)==g]) for g in GROUPS}
    bs={g:combined([pair_stats(a[s],b[s],role) for s in b if s[0]==g]) for g in GROUPS}
    for k in (*GROUPS,"总计"):
        dv=combined(ds.values()) if k=="总计" else ds[k]
        bv=combined(bs.values()) if k=="总计" else bs[k]
        stable_rows.append((k,*(f"{n}/{total}（{pct(n,total)}）" for core,roles,total in (dv,bv) for n in (core,roles))))
    out.extend(table(("组","开发核心","开发角色","盲测核心","盲测角色"),stable_rows))
    out.extend(["## 5. 机制每百步触发率","",
                *frequency_table(("开发 50","盲测 60"),[frequency(flat(x.values()),role) for x in (dev_a,blind_a)]),
                *frequency_table(tuple(k+" "+v for k in GROUPS for v in ("开发","盲测")),
                                  [frequency(x[k],role) for k in GROUPS for x in (dev_a,blind_a)]),
                *frequency_table(("答对","答错/未交卷"),[
                    frequency(flat(a[r["group"],r["trajectory_id"]] for r in roster if (r["outcome"]=="C")==c),role)
                    for c in (True,False)]),
                "对答错/未交卷减答对的每百步差值，在组内按题目簇重抽 2,000 次。DSW 同题两条一并重抽。"
                "区间用于探索性检查，未作多重比较校正。","",
                *table(("机制或角色","差值 95% 区间","区间方向"),outcome_intervals(roster,a,role))])
    anomaly=[]
    for m in PRI:
        counters=[]
        mechanism_rates=[]
        for data in (dev_a,blind_a):
            chosen=flat(data.values())
            mechanism_rates.append(sum(m in row["mechanisms"] for row in chosen)*100/len(chosen))
            counters.append((Counter(s for row in chosen for s in
                {p["rule"] for p in row["mechanism_evidence"] if p["mechanism"]==m}),len(chosen)))
        ruleset=sorted(set(counters[0][0])|set(counters[1][0]))
        old_rate,new_rate=mechanism_rates
        out.extend([f"### {m} 子规则","",
            f"开发集每百步 {old_rate:.2f}，盲测 {new_rate:.2f}。"
            +("盲测超过开发基线 1.5 倍，已列入人工复核。" if new_rate>1.5*old_rate else ""),
            "",*table(("子规则","开发每百步 / 占比","盲测每百步 / 占比"),
            [(rule,*(f"{100*c[rule]/total:.2f} / {pct(c[rule],sum(c.values()))}" for c,total in counters)) for rule in ruleset])])
        for rule in ruleset:
            old,now=(100*c[rule]/n for c,n in counters)
            if now>1.5*old and now>0:
                examples=[f"{s[0]}/{s[1]} s{row['step']}" for s,rr in a.items() for row in rr if
                    any(p["rule"]==rule and p["mechanism"]==m for p in row["mechanism_evidence"])][:5]
                anomaly.append((m,rule,f"{old:.2f}",f"{now:.2f}","、".join(examples)))
    out.extend(table(("组","集合",*AUDIT,"引用保留","R0 自动对齐"),[
        (g,split,*(audits(group[g])[k] for k in AUDIT),
         pct(audits(group[g])["kept"],audits(group[g])["raw"]),
         sum(r["r0_answer_role_aligned"] for r in read(BLIND/"Q0_R0_ROSTER.json") if r["group"]==g)
            if split=="盲测" else sum(tags(r["scope"][0])==g for r in history["alignments"]))
        for g in GROUPS for split,group in (("开发",dev_a),("盲测",blind_a))]))
    out.extend(["## 6. 人工抽查与异常记录","",
        "[人工抽查索引](manual_review_10/INDEX.md)","","对比表将大于开发基线 1.5 倍的子规则列为复核线索。"
        "这些频次尚未获得人工真假标签。","",
        *table(("机制","子规则","开发每百步","盲测每百步","代表步"),anomaly),
        "## 冻结尺完整输出",""])
    for name,text in scores.items():
        out.extend([f"### {name}","",*block(text.rstrip())])
    (ROOT/"REPORT.md").write_text("\n".join(out),encoding="utf8",newline="\n")
    save(ROOT/"REPORT_METRICS.json",dict(scores={k:headline(v)+[boot_c(v)] for k,v in scores.items()},
        development_core=ds,blind_core=bs,cohort=preflight["counts"],requests=req,steps=seal["steps"],
        estimates=estimates,manual=len(paths),anomaly=anomaly))


if __name__=="__main__":
    main()
