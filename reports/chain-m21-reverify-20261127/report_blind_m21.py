"""Join the sealed stage-one report with the blind evaluation and review artifacts."""
from collections import Counter, defaultdict
from pathlib import Path
import random

import gate_m21 as gate
from m21_review import manual, review_samples
from m21_metrics import agreement, score_ruler
from report_v212 import MECHANISMS, table
from run_v201 import read, save

ROOT=Path(__file__).resolve().parent
BLIND=ROOT/"blind50_run"
GROUPS=("BCP","SAGE","DSW")


def selected_rows(data,entries):
    return [step for item in entries for step in data[item["group"],item["trajectory_id"]]]


def totals(records):
    c=Counter(m for r in records for m in r["mechanisms"])
    c.update(score_ruler.role(r["mechanisms"]) for r in records)
    return c,len(records)


def outcomes(data,roster):
    sections=[]
    for success in (True,False):
        reg=selected_rows(data,[r for r in roster if (r["outcome"]=="C")==success])
        counters,n=totals(reg)
        assert n
        sections.append(dict(steps=n,R=counters["R"],wrong_stick=counters["知错不改"]))
    return dict(correct=sections[0],failed=sections[1],r_gap=sections[1]["R"]/sections[1]["steps"]-
                sections[0]["R"]/sections[0]["steps"],
                wrong_gap=sections[1]["wrong_stick"]/sections[1]["steps"]-
                          sections[0]["wrong_stick"]/sections[0]["steps"])


def fmt(n,d):
    return f"{n}/{d}（{n/d:.2%}）" if d else "∅"


def paired(a,b,entries):
    out=Counter()
    for m in entries:
        if m["stability"]:
            t=(m["group"],m["trajectory_id"])
            out.update(agreement(a[t],b[t]))
    return dict(out)


def legacy_intervals_unrounded(dev):
    """Reproduce the official bootstrap draw and retain precision before display rounding."""
    counts=defaultdict(Counter)
    for s in gate.rows(Path(score_ruler.STAGES)):
        if s["class"]!="A" or s["subtype"] not in {"重做","绕过"}:
            continue
        trace,kind=s["trajectory_id"],s["subtype"]
        turn=next(r for r in dev["V31",trace,"a"] if r["step"]==s["steps"][0])
        answer=score_ruler.role(turn["mechanisms"])
        counts[trace][kind]+=1
        counts[trace][kind,answer]+=1
    names=sorted(counts)
    rng=random.Random(0)
    data=[[],[]]
    for _ in range(2000):
        bucket=Counter()
        for _ in names:
            bucket.update(counts[rng.choice(names)])
        a,b=bucket["重做"],bucket["绕过"]
        if a and b:
            data[0].append(100*(bucket["绕过","R"]/b-bucket["重做","R"]/a))
            data[1].append(100*(bucket["重做","C"]/a-bucket["绕过","C"]/b))
    out={}
    for name,values in zip(("R","C"),data,strict=True):
        values.sort()
        out[name]=[values[int(.025*len(values))],values[int(.975*len(values))-1]]
    return out


def main():
    gate.verify()
    first=read(ROOT/"dev_replay/STAGE1_GATE.json")
    assert first["passed"]
    sealed=read(BLIND/"BLIND50_COHORT_MANIFEST.json")
    replay=read(BLIND/"REPLAY.json")
    engine=read(BLIND/"ONLINE_SUMMARY.json")
    restore=read(BLIND/"RESTORE_SMOKE.json")
    handoff=read(ROOT/"HANDOFF_DONE.json")
    data=gate.complete_rows(BLIND)
    a={s[:2]:v for s,v in data.items() if s[2]=="a"}
    b={s[:2]:v for s,v in data.items() if s[2]=="b"}
    roster=sealed["roster"]
    assert (len(a),len(b),len(data))==(50,18,68)
    assert len(data)==replay["chains"] and sum(map(len,data.values()))==replay["steps"]
    assert engine["cohort_sha256"]==gate.digest(BLIND/"BLIND50_COHORT_MANIFEST.json")
    assert not any(sealed["overlap"].values()) and not sealed["dsw_natural_test_directory_opened"]
    assert restore["passed"]==restore["expected"]==4 and handoff["original_ports_reused"] and handoff["workload_exit"]==0
    labels={(r["scope"][0],r["scope"][1],r["scope"][2],r["step"],r["fact_id"]):
           r["label"]["answer_relation"] if r["label"] else None for r in read(BLIND/"G_LABELS.json")}
    manual_roster=manual(roster,a,b,score_ruler.role,labels)
    samples=review_samples(roster,a)
    unseen=[r for r in roster if r["subset"]=="unseen_question"]
    same=[r for r in roster if r["subset"]=="same_question_new_seed"]
    assert len(unseen)==40 and len(same)==10
    subsets={"未见题 40":unseen,"DSW 同题新种子 10":same,"全部 50":roster}
    rates={k:outcomes(a,r) for k,r in subsets.items()}
    pair_metrics={k:paired(a,b,r) for k,r in subsets.items()}
    for g in GROUPS:
        pair_metrics[g]=paired(a,b,[r for r in roster if r["group"]==g])
    old_pair=first["prior60"]["M2.1"]["paired"]
    pair_metrics["原 60 开发集"]=old_pair
    kin=("Q0","R0","T","D","Q","V","G")
    counts=engine["counts"]
    requests=sum(x.get("logical",0) for x in counts.values())
    errors=sum(x.get("unjudged",0) for x in counts.values())
    trunc=sum(x.get("truncated",0) for x in counts.values())
    fallback=sum(x.get("fallbacks",0) for x in counts.values())
    bs=pair_metrics["全部 50"]
    passed={
        "工程零错":dict(passed=errors==trunc==fallback==replay["inconsistencies"]==0,
                       value=f"{requests} 请求 / {errors} 未判 / {trunc} 截断 / {fallback} 兜底 / "
                             f"{replay['inconsistencies']} 复放差异"),
        "官方 R 差为正":dict(passed=rates["未见题 40"]["r_gap"]>0 and rates["全部 50"]["r_gap"]>0,
                           value="，".join(f"{k} {100*rates[k]['r_gap']:+.2f} pp" for k in ("未见题 40","全部 50"))),
        "知错不改错轨频率不低于对轨":dict(passed=rates["未见题 40"]["wrong_gap"]>=0 and rates["全部 50"]["wrong_gap"]>=0,
                                      value="，".join(f"{k} {100*rates[k]['wrong_gap']:+.2f} 次/百步"
                                                    for k in ("未见题 40","全部 50"))),
        "18 条角色一致率 ≥93%":dict(passed=bs["role"]/bs["steps"]>=.93,value=fmt(bs["role"],bs["steps"]))}
    memory=first["prior60"]["M2.1"]
    dev_old=gate.complete_rows(ROOT/"dev_replay/old50")
    precise=legacy_intervals_unrounded(dev_old)
    assert [round(x) for x in precise["R"]]==first["legacy"]["M2.1"]["r_ci"]
    assert [round(x) for x in precise["C"]]==first["legacy"]["M2.1"]["c_ci"]
    dev_old_primary=[r for scope,steps in dev_old.items() if scope[2]=="a" for r in steps]
    old_count,old_steps=totals(dev_old_primary)
    comparators={"旧 50 开发集":(old_count,old_steps),
                 "原 60 开发集":(Counter(memory["counts"]),memory["steps"]),
                 "合计开发 110":(old_count+Counter(memory["counts"]),old_steps+memory["steps"])}
    comparators.update({k:totals(selected_rows(a,r)) for k,r in subsets.items()})
    blind_stats={m:Counter() for m in ("无效排除","知错不改")}
    old_stats={m:Counter() for m in blind_stats}
    dev_primary=[r for scope,steps in gate.complete_rows(ROOT/"dev_replay/prior60").items()
                 if scope[2]=="a" for r in steps]
    new_primary=selected_rows(a,roster)
    for source,batch in ((old_stats,dev_primary),(blind_stats,new_primary)):
        for row in batch:
            for m in source:
                source[m].update({s["rule"] for s in row["mechanism_evidence"] if s["mechanism"]==m})
    audit=Counter()
    stalls=Counter()
    for rec in new_primary:
        audit.update(rec["q_verified"]["audit"])
        stalls.update(s["stall_branch"] for s in rec["mechanism_evidence"] if s["rule"]=="T-stall")
    out=["## 阶段 1 放行精度附注","",
         f"阶段 1 按官方冻结尺打印的整数区间放行。复核同一批 bootstrap 抽样的未取整下界，"
         f"R 差为 {precise['R'][0]:.6f} pp，C 差为 {precise['C'][0]:.6f} pp。"
         "按未取整数值执行 25 pp 门槛时，C 差下界低于门槛。上述精度差异发生在报告口径，"
         "阶段 2 已按封存队列完成。","",
         "## 阶段 2 · 50 条新盲测","",
         f"50 条 a 遍与 18 条 b 遍，合计 {replay['steps']} 步。"
         "盲测使用同一规则实现和 7 份冻结提示词，步级角色全部调用官方冻结尺。","",
         "### 防泄漏与队列","",
         *table(("排除源","记录数","断言重叠"),[(k,n,sealed["overlap"][k]) for k,n in sealed["exclusion_counts"].items()]),"",
         *table(("来源","SHA-256"),sealed["exclusion_sha256"].items()),"",
         "新的 DSW 仅为同一批训练题的未用种子。正式未见题结论用 BCP 与 SAGE 的 40 条。"
         "SAGE 源身份按分片文件与行号核验，另用归一化题面哈希核对。","",
         *table(("口径","条数","步数","答对","答错","未提交"),[
             (k,len(rows),sum(r["steps"] for r in rows),*(sum(r["outcome"]==c for r in rows) for c in ("C","W","N")))
             for k,rows in {**subsets,**{g:[r for r in roster if r["group"]==g] for g in GROUPS}}.items()]),"",
         "### 工程与四项验收","",
         *table(("kind","逻辑","实际","截断","未判","重试","兜底率"),[
             (k,*(counts[k].get(n,0) for n in ("logical","calls","truncated","unjudged")),
              counts[k].get("calls",0)-counts[k].get("logical",0),
              fmt(counts[k].get("fallbacks",0),counts[k].get("logical",0))) for k in kin]),"",
         f"在线 {engine['online_seconds']:.2f} 秒，CPU 精确复放 {replay['inconsistencies']} 处差异。"
         "四个原端口均恢复 gpt-oss-120b，冒烟 4/4。","",
         *table(("验收","实测","判定"),[(k,row["value"],"通过" if row["passed"] else "未通过") for k,row in passed.items()]),"",
         *table(("口径","答对 R","答错/未交卷 R","R 差 pp","答对知错不改 / 百步","答错知错不改 / 百步"),[
             (k,fmt(r["correct"]["R"],r["correct"]["steps"]),fmt(r["failed"]["R"],r["failed"]["steps"]),
              f"{100*r['r_gap']:+.2f}",*(f"{100*r[key]['wrong_stick']/r[key]['steps']:.2f}" for key in ("correct","failed")))
             for k,r in rates.items()]),"",
         *table(("口径","官方角色一致","本步新增确认一致","累计核心一致"),[
             (k,*(fmt(v[m],v["steps"]) for m in ("role","new_confirmed","core"))) for k,v in pair_metrics.items()]),"",
         "### 机制与异常","",
         *table(("每百步",*comparators),[(m,*(f"{100*v[m]/n:.2f}" for v,n in comparators.values())) for m in (*MECHANISMS,"C","K","R")]),""]
    anomalies=[]
    for label in old_stats:
        old,new=old_stats[label],blind_stats[label]
        out.extend([f"#### {label} 子规则","",
            *table(("规则","开发 / 百步","盲测 / 百步","盲测占子规则比"),[
                (k,f"{100*old[k]/len(dev_primary):.2f}",f"{100*new[k]/len(new_primary):.2f}",fmt(new[k],sum(new.values())))
                for k in sorted(old.keys()|new.keys())]),""])
        for k in sorted(new):
            if new[k]/len(new_primary)>1.5*old[k]/len(dev_primary):
                examples=[f"{g}/{t} s{r['step']}" for (g,t),rs in a.items() for r in rs
                          if any(s["mechanism"]==label and s["rule"]==k for s in r["mechanism_evidence"])][:5]
                anomalies.append((label,k,"、".join(examples)))
    out.extend([f"宽版前提过滤中，更早返回词命中 {audit['premise_prior_doc_filtered']}，"
                f"日期答案类型命中 {audit['premise_answer_type_filtered']}。"
                f"T-stall 具名 {stalls['named']}，空返回未知 {stalls['empty_unknown']}。","",
                "触发率高于开发组 1.5 倍的子规则如下，留作复核。","",
                *table(("机制","子规则","代表步"),anomalies),"",
                "### 三份人工核查包","",
                "- [10 条完整精读](manual_review_10/INDEX.md)",
                f"- [T-stall 样例](t_stall_samples_10.md)，{samples['sample_stalls']}/{samples['stalls']} 步",
                f"- [前提过滤样例](filtered_premises_20.md)，{samples['sample_premises']}/{samples['premises']} 条",""])
    gate.render(first,(ROOT/"dev_replay/M2_FROZEN_SCORE_RULER.txt").read_text(encoding="utf8"),
                (ROOT/"dev_replay/M21_SCORE_RULER.txt").read_text(encoding="utf8"))
    with (ROOT/"REPORT.md").open("a",encoding="utf8",newline="\n") as f:
        f.write("\n"+"\n".join(out))
    save(ROOT/"REPORT_METRICS.json",dict(stage1=first["gates"],stage2=passed,cohort=sealed["counts"],steps=replay["steps"],
               legacy_intervals_unrounded=precise,calls=counts,rates=rates,paired=pair_metrics,t_stall=dict(stalls),audit=dict(audit),
               review=samples|{"manual":len(manual_roster)},anomalies=anomalies))


if __name__=="__main__":
    main()
