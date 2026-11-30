"""Render complete side-by-side trajectories and deterministic audit samples."""
from collections import Counter
from pathlib import Path
import json
import random
import re
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"code"))
from ledger_v21 import SCOPE_KIND, years
from m21_metrics import agreement, score_ruler
from report_v212 import table
from run_v201 import read
from stability_v201 import core_ledger
BLIND=ROOT/"blind50_run"
GROUPS=("BCP","SAGE","DSW")


def pair_stats(a,b,role):
    pair=agreement(a,b)
    return pair["core"],pair["role"],pair["steps"]


def block(data):
    value=data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2)
    fence="`"*max(3,1+max((len(m) for m in re.findall(r"`+",value)),default=0))
    return [fence,value,fence,""]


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


def sampled(candidates,limit,signature):
    rng=random.Random(20261128)
    remaining=candidates[:]
    rng.shuffle(remaining)
    keys=[Counter() for _ in signature(remaining[0])] if remaining else []
    chosen=[]
    while remaining and len(chosen)<limit:
        item=min(remaining,key=lambda x:(sum(c[k]>0 for c,k in zip(keys,signature(x))),
                                         sum(c[k] for c,k in zip(keys,signature(x)))))
        remaining.remove(item)
        chosen.append(item)
        for c,k in zip(keys,signature(item)):
            c[k]+=1
    return chosen


def review_samples(roster,results):
    original=read(BLIND/"INPUTS.internal.json")
    stalls,premises=[],[]
    for entry in roster:
        g,tid=entry["group"],entry["trajectory_id"]
        for index,row in enumerate(results[g,tid]):
            for event in row["mechanism_evidence"]:
                if event["rule"]=="T-stall":
                    stalls.append((entry,index,row,event))
            for event in row["q_verified"]["filtered_premises"]:
                premises.append((entry,index,event))
    stall_sample=sampled(stalls,10,lambda x:(x[0]["group"],x[0]["outcome"]=="C",x[3]["stall_branch"]))
    scope=lambda d:bool(years(" ".join(d["terms"])) or SCOPE_KIND.search(d["kind"] or "") or
                        d["source"]=="Q" and SCOPE_KIND.search(d["text"]))
    premise_sample=sampled(premises,20,lambda x:(x[0]["group"],scope(x[2]),x[2]["reason"]))
    out=[f"# T-stall 样例 · {len(stall_sample)}/{len(stalls)}","",
         "按数据组、作答结果和触发分支分层。",""]
    for n,(m,index,row,event) in enumerate(stall_sample,1):
        key=(m["group"],m["trajectory_id"])
        all_steps=original[key[0]][key[1]]["steps"]
        s=all_steps[index]
        details=dict(result=m["outcome"],branch=event["stall_branch"],earlier_step=event["earlier_step"],
            queries=[{"step":r["step"],"query":r["query"]} for r in all_steps[max(0,index-3):index+1]],
            targets=row["intent"]["targets"],facts=row["facts"],
            supports=sum(any(c["effect"]=="支持" for c in f["conditions"]) for f in row["facts"]),
            role=score_ruler.role(row["mechanisms"]))
        out.extend([f"## {n:02d} · {key[0]} / {key[1]} / Step {s['step']}","",*block(details)])
        for k in ("before","after","answer"):
            out.extend([f"### {k}","",*block("".join(seg["text"] for seg in s.get(k,[])))])
    (ROOT/"t_stall_samples_10.md").write_text("\n".join(out),encoding="utf8",newline="\n")
    out=[f"# 宽版前提过滤样例 · {len(premise_sample)}/{len(premises)}","",
         "按数据组、过滤原因与范围限定分层。",""]
    for n,(m,index,event) in enumerate(premise_sample,1):
        g,tid=m["group"],m["trajectory_id"]
        out.extend([f"## {n:02d} · {g} / {tid} / Step {results[g,tid][index]['step']}","",
                    *block(event|dict(scope_kind=scope(event)))])
    (ROOT/"filtered_premises_20.md").write_text("\n".join(out),encoding="utf8",newline="\n")
    return dict(stalls=len(stalls),sample_stalls=len(stall_sample),
                premises=len(premises),sample_premises=len(premise_sample))


