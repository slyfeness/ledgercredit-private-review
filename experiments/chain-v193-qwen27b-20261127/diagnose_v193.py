"""Rebuild ledgers from receipts and produce private pilot and holdout reports."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, median
import sys

from ledger_v193 import NEXT_MOVES, UNKNOWN, run_chain
from pilot_gate_v193 import steps_for
from qwen_v193 import reasoning_checks, prompt_path
from run_v193 import FORBIDDEN, KINDS, component, load_cases, read, save


def nested_keys(data):
    if isinstance(data,dict):
        yield from data
        for v in data.values():
            yield from nested_keys(v)
    elif isinstance(data,list):
        for v in data:
            yield from nested_keys(v)


def sums_for(rows, cases):
    counts=Counter()
    next_moves=Counter()
    rechecks=[]
    anomalies=[]
    for group,qid,steps in rows:
        conds={c["id"] for c in cases[group,qid]["conditions"]}
        for row in steps:
            counts["steps"]+=1
            i,q,audit=row["intent"],row["verified_q"],row["verified_q"]["audit"]
            position=dict(group=group,id=qid,step=row["step"])
            specific=any(t["object"]!=UNKNOWN for t in i["targets"])
            counts["specific_steps"]+=specific
            counts["specific_targets"]+=sum(t["object"]!=UNKNOWN for t in i["targets"])
            counts["repeat_steps"]+=i["repeat_of"] is not None
            if i["action"] in ("search","mixed"):
                counts["search_steps"]+=1
                counts["search_specific_steps"]+=specific
                counts["full_conditions"]+=any(set(t["conditions"])==conds for t in i["targets"])
            if i["recheck_confirmed"]:
                counts["recheck_steps"]+=1
                rechecks.append(position|dict(repeat_of=i["repeat_of"],conditions=i["recheck_conditions"],
                                              queries=i["queries"]))
            counts["q_evidence"]+=len(row["evidence"])
            counts["q_missing"]+=len(q["missing_reactions"])
            counts["q_cleared"]+=audit.get("not_mentioned_said_in_cleared",0)
            counts["q_invalid"]+=audit["invalid_reaction"]
            counts["plan_valid"]+=audit.get("next_move_plan_valid",0)
            counts["plan_missing"]+=audit.get("next_move_plan_missing",0)
            counts["plan_over_limit"]+=audit.get("next_move_plan_over_limit",0)
            counts["blocked_next"]+=audit["next_move_bad_type"]+audit["next_move_bad_location"]
            counts["blocked_submit"]+=audit["submit_without_answer"]
            if move:=q["next_move"]:
                next_moves[move["type"]]+=1
            else:
                next_moves["unclassified"]+=1
            counts["got_facts"]+=len(row["got"])
            counts["d_docs"]+=len(row["calls"]["D"])
            counts["d_transacted_trunc"]+=sum(c["audit"].get("d_sent_truncated",0) for c in row["calls"]["D"])
            for v in row["calls"]["V"]:
                counts["v_calls"]+=1
                counts["v_established"]+=v.get("verdict")=="成立" and v["actually_rejected"] is True
                counts["v_rollback"]+=bool(v["rolled_back"])
            legend={"q_missing":len(q["missing_reactions"]), "q_invalid":audit["invalid_reaction"],
                    "next_type":audit["next_move_bad_type"], "next_location":audit["next_move_bad_location"],
                    "plan_too_long":audit.get("next_move_plan_over_limit",0),
                    "invalid_v":sum(v["actually_rejected"] is None for v in row["calls"]["V"])}
            if any(legend.values()):
                anomalies.append(position|{k:v for k,v in legend.items() if v})
    return counts, next_moves, rechecks, anomalies


def replay(out,summary,rows,cases):
    prompts={k:prompt_path(Path(__file__).parent,k,"microcot").read_text(encoding="utf-8") for k in KINDS}
    assert summary["prompt_sha256"]=={k:sha256(v.encode()).hexdigest() for k,v in prompts.items()}
    assert summary["ledger_sha256"]==sha256(Path(__file__).with_name("ledger_v193.py").read_bytes()).hexdigest()
    stats=defaultdict(lambda:dict(seconds=[],tokens=[],counts=Counter()))
    all_requests=0
    for group,qid,steps in rows:
        case=cases[group,qid]
        folder=out/"receipts"/component(group)/component(qid)/"a"
        consumed=set()
        agg=stats[group]

        def judge(kind,prompt,body,slot):
            nonlocal all_requests
            p=folder/f"{slot}.json"
            assert p not in consumed
            consumed.add(p)
            result=read(p)
            assert result["kind"]==kind and len(result["attempts"]) in (1,2)
            agg["counts"]["failed_json"]+=result["error"] in ("json_parse_failed","json_not_object")
            agg["counts"]["json_retries"]+=bool(result["parse_retry"])
            agg["counts"]["unjudged"]+=bool(result["error"])
            for attempt in result["attempts"]:
                req=attempt["request"]
                assert req["chat_template_kwargs"]=={"enable_thinking":False}
                assert req["presence_penalty"]==req["temperature"]==0 and req["max_tokens"]==2048
                assert req["model"]=="Qwen3.5-27B" and "reasoning_effort" not in req
                assert req["response_format"]=={"type":"json_object"}
                assert req["messages"][0]["content"]==prompt and json.loads(req["messages"][1]["content"])==body
                assert not FORBIDDEN & set(nested_keys(body))
                if attempt["http_status"]==200:
                    checks=reasoning_checks(attempt)
                    assert checks and all(checks.values())
                agg["counts"]["requests"]+=1
                agg["counts"]["truncated"]+=attempt["finish_reason"]=="length"
                agg["seconds"].append(attempt["elapsed_seconds"])
                if type(attempt["output_tokens"]) is int:
                    agg["tokens"].append(attempt["output_tokens"])
                all_requests+=1
            return result["parsed"]

        assert run_chain(case,judge,prompts)==steps
        assert consumed==set(folder.rglob("*.json"))
        for row in steps:
            assert all(len(f["sent_ids"])<=6 for f in row["got"])
            q=row["verified_q"]
            assert all(r["said_in"] is None for r in q["reactions"].values() if r["reaction"]=="没提")
            assert not q["next_move"] or set(q["next_move"])=={"type","said_in","quote"}

    assert all_requests==summary["requests"]
    by_group={}
    for group,data in stats.items():
        secs,tokens=data["seconds"],data["tokens"]
        many=data["counts"]
        by_group[group]=dict(many)|dict(request_seconds=round(sum(secs),2),median_request_seconds=round(median(secs),3),
                                       mean_output_tokens=round(mean(tokens),1) if tokens else None)
    return by_group


def unpack(path,cases):
    summary=read(path/"SUMMARY.json")
    rows=list(steps_for(path,summary))
    assert summary["passes"]==["a"] and len(rows)==summary["roster"]["total"]
    for group,qid,chain in rows:
        assert [r["step"] for r in chain]==[s["step"] for s in cases[group,qid]["steps"]]
    return summary,rows


def table(top,items):
    return "\n".join(["| "+" | ".join(top)+" |","|"+"---|"*len(top),
                      *["| "+" | ".join(map(str,row))+" |" for row in items]])+"\n"


def rate(num,den):
    return f"{num}/{den}（{num/den:.1%}）" if den else "0/0"


def report_pilot(args, base, cases, archived, old_rows, summary, rows, request_stats):
    old,n0,r0,_=sums_for(old_rows,cases)
    new,n1,r1,anomalies=sums_for(rows,cases)
    profile=read(args.work/"GATE_PROFILE.json")
    focus=profile["search_full_group"]
    ao,_,_,_=sums_for((r for r in old_rows if r[0]==focus),cases)
    an,_,_,_=sums_for((r for r in rows if r[0]==focus),cases)
    assert old["specific_steps"]==profile["entity_baseline"]
    automated=read(args.work/"pilot8/AUTO_GATE.json")
    review=read(args.work/"RECALL_REVIEW_v193_pilot8.json")
    hits=sum(x["selected_hit"] for x in review)
    assert sorted(r["key"] for r in review)==sorted(profile["recall_keys"])
    pass_state=read(args.work/"HANDOFF_DONE.json")["holdout_status"]
    gate_status="已启动并完成" if pass_state=="complete" else "未启动" if pass_state else "状态待核对"
    text=["# LedgerCredit v19.3 pilot8 回归","",
          f"a 遍共 8 条轨迹、100 步。holdout42 {gate_status}。",
          f"具体实体门槛在运行前设为 {profile['entity_min']}/100，同口径基线 {profile['entity_baseline']}/100。",
          f"10 项人工核对中有 {hits} 项送入 Q。","",
          "## 门禁",""]
    criteria={
        "zero_truncated":"无截断","zero_json_failures":"无未恢复 JSON 解析失败","zero_missing_reactions":"Q 无缺反应",
        "alternative_moves":"三种主动后续动作至少 10 步", "specific_entities":"具体实体步数达到预设增幅",
        "focus_full_conditions":"重点组全选条件至多 3/16", "manual_recall":"人工关键事实至少 9/10"}
    checks=automated["checks"]|{"manual_recall":hits>=profile["min_recall"]}
    text += [table(("条件","结果"),[(criteria[k],"通过" if v else "未通过") for k,v in checks.items()])]
    display=[
        ("请求",archived["requests"],summary["requests"]),
        ("执行耗时（秒）",archived["seconds"],summary["seconds"]),
        ("T 具体实体步（含打开）",rate(old["specific_steps"],100),rate(new["specific_steps"],100)),
        ("T 具体实体步（仅搜索）",rate(old["search_specific_steps"],old["search_steps"]),
         rate(new["search_specific_steps"],new["search_steps"])),
        ("重点组全选条件",rate(ao["full_conditions"],ao["search_steps"]),rate(an["full_conditions"],an["search_steps"])),
        ("T 重查已确认",old["recheck_steps"],new["recheck_steps"]),
        ("Q 缺反应",old["q_missing"],new["q_missing"]),
        ("Q 非采纳定位归零",old["q_cleared"],new["q_cleared"]),
        ("Q 无效反应",old["q_invalid"],new["q_invalid"]),
        ("plan 合格 / 缺失 / 超长","—",f"{new['plan_valid']} / {new['plan_missing']} / {new['plan_over_limit']}"),
    ]
    for move in (*NEXT_MOVES,"unclassified"):
        display.append((move,n0[move],n1[move]))
    text += ["## v19.2 A 与 v19.3","",table(("项目","v19.2 A a 遍","v19.3 a 遍"),display),
             "## 重查已确认明细",""]
    rtable=[]
    for version, rr in (("v19.2",r0),("v19.3",r1)):
        for r in rr:
            conds=", ".join(m["object"]+" / "+m["condition"] for m in r["conditions"])
            rtable.append((version,r["id"],r["step"],r["repeat_of"] or "—",base.safe_cell(conds),
                           base.safe_cell(", ".join(r["queries"]))))
    text += [table(("版本","轨迹","步","指向历史步","已确认对象和条件","查询"),rtable),
             "## 点名步骤核对",""]
    if args.focus_notes and args.focus_notes.is_file():
        text += [args.focus_notes.read_text(encoding="utf-8")]
    text += ["## 人工关键事实核对","",
             table(("轨迹 / 步 / 文档 / 遍","D 命中","送入 Q","依据"),[(r["key"],
                 "是" if r["hit"] else "否","是" if r["selected_hit"] else "否",base.safe_cell(r["reason"])) for r in review])]
    out=args.work/"DIAGNOSIS_v193_PILOT8.md"
    out.write_text("\n".join(text)+"\n",encoding="utf-8")
    save(args.work/"PILOT_METRICS.json",dict(baseline=old,current=new,baseline_next=n0,current_next=n1,
                                            requests_by_group=request_stats,rechecks=r1,anomalies=anomalies,
                                            checks=checks))


def report_holdout(args, base, cases, summary, rows, request_stats):
    names=list(summary["roster"]["items"][i]["group"] for i in range(summary["roster"]["total"]))
    groups=list(dict.fromkeys(names))
    text=["# LedgerCredit v19.3 holdout42 泛化体检","",
          f"a 遍共 {summary['roster']['total']} 条、{summary['roster']['steps']} 步，"
          f"整批耗时 {summary['seconds']:.2f} 秒。分组累计请求时长包含并发重叠。","",
          "规则、提示词、请求参数和服务指纹与 pilot8 相同。",""]
    columns={g:sums_for((r for r in rows if r[0]==g),cases) for g in groups}
    grid=[
        ("轨迹数",lambda c,m,t:len([i for i in names if i==t])),
        ("步数",lambda c,m,t:c["steps"]),
        ("实际请求数",lambda c,m,t:request_stats[t]["requests"]),
        ("累计请求秒数",lambda c,m,t:request_stats[t]["request_seconds"]),
        ("单请求时延中位数（秒）",lambda c,m,t:request_stats[t]["median_request_seconds"]),
        ("平均输出 token",lambda c,m,t:request_stats[t]["mean_output_tokens"]),
        ("截断 / JSON 重试 / JSON 失败 / 未判",lambda c,m,t:" / ".join(str(request_stats[t].get(k,0)) for k in
                                                                    ("truncated","json_retries","failed_json","unjudged"))),
        ("Q 缺反应 / 归一化 / 无效反应",lambda c,m,t:f"{c['q_missing']} / {c['q_cleared']} / {c['q_invalid']}"),
        ("T 具体实体率",lambda c,m,t:rate(c["specific_steps"],c["steps"])),
        ("T 具体实体率（仅搜索）",lambda c,m,t:rate(c["search_specific_steps"],c["search_steps"])),
        ("T 重复指向率",lambda c,m,t:rate(c["repeat_steps"],c["steps"])),
        ("T 重查已确认步数",lambda c,m,t:c["recheck_steps"]),
        ("D 事实 / 程序截句",lambda c,m,t:f"{c['got_facts']} / {c['d_transacted_trunc']}"),
        ("V 核验次数",lambda c,m,t:c["v_calls"]),
        ("V 成立率",lambda c,m,t:rate(c["v_established"],c["v_calls"])),
        ("V 回滚率",lambda c,m,t:rate(c["v_rollback"],c["v_calls"])),
        ("next_move 程序拦截 / 提前提交",lambda c,m,t:f"{c['blocked_next']} / {c['blocked_submit']}"),
        ("plan 合格 / 缺失 / 超长",lambda c,m,t:f"{c['plan_valid']} / {c['plan_missing']} / {c['plan_over_limit']}"),
    ]
    for k in (*NEXT_MOVES,"unclassified"):
        grid.append((k,lambda c,m,t,k=k:m[k]))
    text += [table(("指标",*groups),[(label,*(fn(*columns[g][:2],g) for g in groups)) for label,fn in grid]),
             "## 程序发现的异常",""]
    issues=[]
    for g in groups:
        c,m,rechecks,anomalies=columns[g]
        totals=Counter()
        first={}
        for r in anomalies:
            for k,v in r.items():
                if k not in ("group","id","step"):
                    totals[k]+=v
                    first.setdefault(k,r["id"]+" s"+str(r["step"]))
        issues.extend((g,k,v,first[k]) for k,v in totals.items())
    text += [table(("组","异常","次数","定位例"),issues) if issues else "未发现结构校验异常。"]
    if args.holdout_notes and args.holdout_notes.is_file():
        text += ["## 样例语义核对","",args.holdout_notes.read_text(encoding="utf-8")]
    (args.work/"DIAGNOSIS_v193_HOLDOUT42.md").write_text("\n".join(text)+"\n",encoding="utf-8")
    save(args.work/"HOLDOUT_METRICS.json",{g:dict(counts=c,next_moves=m,rechecks=r,anomalies=a,
                          requests=request_stats[g]) for g,(c,m,r,a) in columns.items()})
    chosen={}
    for g in groups:
        available=[(qid,rs) for group,qid,rs in rows if group==g]
        first=max(available,key=lambda entry:(len(entry[1]),entry[0]))
        def interesting(entry):
            qid,rs=entry
            marked=sum(r["intent"]["recheck_confirmed"] or bool(set(r["parsed"]["turn_types"])&{"冲突","否定"})
                       for r in rs)
            return (marked,len(rs),qid)
        second=max((i for i in available if i[0]!=first[0]),key=interesting)
        for q,rs in (first,second):
            chosen[g,q]=rs
    sample={k:cases[k] for k in chosen}
    save(args.work/"HOLDOUT_SAMPLE.json",[dict(group=g,id=q,steps=len(rs)) for (g,q),rs in chosen.items()])
    write_chains(args.work/"CHAIN_LINES_v193_holdout_sample.md",base,sample,
                 [(g,q,rs) for (g,q),rs in chosen.items()],{})


def write_chains(path, base, cases, rows, ideal):
    runs={(g,q):{"a":rs} for g,q,rs in rows}
    original=base.chain_card
    def with_plan(row):
        a,b,c,d=original(row)
        plan=(row.get("microcot") or {}).get("plan")
        if plan:
            d+=(f"<br>plan {base.safe_cell(plan)}")
        return a,b,c,d
    base.chain_card=with_plan
    try:
        path.write_text(base.render_chains(cases,runs,ideal).replace("LedgerCredit v19.1","LedgerCredit v19.3",1),
                        encoding="utf-8")
    finally:
        base.chain_card=original


def make_packet(args, base, cases, rows, ideal):
    cases_out={(g,q):{"a":rs} for g,q,rs in rows}
    packet=list(base.ideal_items(cases,cases_out,ideal))
    key=lambda r:f'{r["id"]}/{r["step"]}/{r["doc"]}/{r["variant"]}'
    assert sorted(map(key,packet))==sorted(read(args.work/"GATE_PROFILE.json")["recall_keys"])
    save(args.work/"RECALL_PACKET_v193_pilot8.json",packet)
    for r in packet:
        print(key(r),r["reference"])
        selected={f["id"] for f in r["selected"]}
        for f in r["facts"]:
            print("  Q" if f["id"] in selected else "  D",f["object"],",".join(f["sent_ids"]),
                  f["doc_meta"]["date"]," ".join(f["quote"].split())[:380])
        if not r["facts"]:
            print("  no facts")


def main(args):
    sys.path.append(str(args.baseline))
    import diagnose_v192 as base
    pilot_cases=load_cases(args.input,"pilot8",args.subsets,args.conditions_dir)
    old_root=args.baseline/"microcot"
    archived=read(old_root/"SUMMARY.json")
    old_rows=list(steps_for(old_root,archived))
    summary,rows=unpack(args.work/"pilot8",pilot_cases)
    ideal=read(args.ideal)["chains"]
    assert summary["input_sha256"]==archived["input_sha256"]==sha256(args.input.read_bytes()).hexdigest()
    if args.packet:
        make_packet(args,base,pilot_cases,rows,ideal)
        return
    write_chains(args.work/"CHAIN_LINES_v193_pilot8.md",base,pilot_cases,rows,ideal)
    pilot_stats=replay(args.work/"pilot8",summary,rows,pilot_cases)
    archived=dict(archived)
    archived["requests"]=sum(len(read(p)["attempts"]) for p in (old_root/"receipts").glob("*/*/a/*/*.json"))
    archived["seconds"]="—（与 b 遍并行）"
    report_pilot(args,base,pilot_cases,archived,old_rows,summary,rows,pilot_stats)
    h=args.work/"holdout42/SUMMARY.json"
    if h.is_file():
        holdout_cases=load_cases(args.input,"holdout42",args.subsets,args.conditions_dir)
        hx,hr=unpack(h.parent,holdout_cases)
        assert set(pilot_cases).isdisjoint(holdout_cases)
        assert all(hx[k]==summary[k] for k in ("input_sha256","ledger_sha256","prompt_sha256","service_sha256","passes","job"))
        assert read(args.work/"pilot8/PILOT_GATE.json")["passed"]
        report_holdout(args,base,holdout_cases,hx,hr,replay(h.parent,hx,hr,holdout_cases))
    print("pilot receipts replayed:",summary["requests"],"holdout:",h.is_file())


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for x in ("baseline","work","input","conditions-dir","subsets","ideal"):
        p.add_argument(f"--{x}",type=Path,required=True)
    p.add_argument("--packet",action="store_true")
    p.add_argument("--focus-notes",type=Path)
    p.add_argument("--holdout-notes",type=Path)
    main(p.parse_args())

