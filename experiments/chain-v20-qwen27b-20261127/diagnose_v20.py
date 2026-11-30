"""Rebuild ledgers from receipts and produce private pilot and holdout reports."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, median
import sys

from ledger_v20 import NEXT_MOVES, UNKNOWN, run_chain, words, same, non_answer_support
from pilot_gate_v20 import read_runs
from qwen_v20 import reasoning_checks, prompt_path
from run_v20 import FORBIDDEN, KINDS, component, load_cases, read, save, case_conditions, prepare_roles, split_groups
from stability_v20 import agreement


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
            counts["unheeded"]+=len(row["unheeded"])
            counts["background_suppressed"]+=row["audit"].get("background_unmentioned_suppressed",0)
            counts["self_constraints"]+=len(i.get("self_constraints",[]))
            counts["self_constraints_filtered"]+=i["audit"].get("self_constraints_filtered",0)
            counts.update(e["code"] for e in row["state_changes"] if "code" in e)
            counts["out_of_question"]+=sum(e.get("out_of_question_premise") is True for e in row["state_changes"])
            bet=row["ledger_after"]["bet"]
            targets=[x["object"] for x in i["targets"]] if i["queries"] else []
            emitted=[]
            for f in row["unheeded"]:
                links=f["conditions"]
                remaining=[c for c in links if not any(same(f["object"],k["object"]) and c["id"]==k["condition"]
                                                      for k in row["ledger_after"]["confirmed"])]
                focus=any(same(f["object"], x) for x in [bet,*targets])
                support=non_answer_support(remaining)
                permitted=(bool(f.get("eid")) and q["reactions"].get(f["eid"],{}).get("reaction")=="没提"
                           and bool(remaining) and not any(same(o,f["object"]) for o in emitted)
                           and (focus or (not any(c["effect"]=="否定" for c in links)
                                          and len(support)>=(2 if bet else 1))))
                counts["legacy_unheeded_below_rule"]+=not permitted
                if permitted:
                    emitted.append(f["object"])
            counts["plan_valid"]+=audit.get("next_move_plan_valid",0)
            counts["plan_missing"]+=audit.get("next_move_plan_missing",0)
            counts["plan_over_limit"]+=audit.get("next_move_plan_over_limit",0)
            counts["blocked_next"]+=audit.get("next_move_bad_type",0)+audit.get("next_move_bad_location",0)
            counts["blocked_submit"]+=audit.get("submit_without_answer",0)
            if move:=q["next_move"]:
                next_moves[move["type"]]+=1
            else:
                next_moves["unclassified"]+=1
            counts["got_facts"]+=len(row["got"])
            counts["d_docs"]+=len(row["calls"]["D"])
            counts["bare_name_filtered"]+=sum(c["audit"].get("bare_name_filtered",0) for c in row["calls"]["D"])
            counts["cross_role_negation_blocked"]+=sum(c["audit"].get("cross_role_negation_blocked",0) for c in row["calls"]["D"])
            counts["d_input_removed"]+=sum(c["audit"].get("d_input_removed",0) for c in row["calls"]["D"])
            counts["anonymous_title_fallback"]+=sum(c["audit"].get("anonymous_title_fallback",0) for c in row["calls"]["D"])
            counts["per_doc_cap"]+=row["audit"].get("per_doc_cap",0)
            counts["linked_after"]+=len(row["ledger_after"].get("linked",[]))
            counts["d_transacted_trunc"]+=sum(c["audit"].get("d_sent_truncated",0) for c in row["calls"]["D"])
            for v in row["calls"]["V"]:
                counts["v_calls"]+=1
                counts["v_established"]+=v.get("verdict")=="成立" and v["actually_rejected"] is True
                counts["v_rollback"]+=bool(v["rolled_back"])
            legend={"q_missing":len(q["missing_reactions"]), "q_invalid":audit["invalid_reaction"],
                    "next_type":audit.get("next_move_bad_type",0), "next_location":audit.get("next_move_bad_location",0),
                    "plan_too_long":audit.get("next_move_plan_over_limit",0),
                    "invalid_v":sum(v["actually_rejected"] is None for v in row["calls"]["V"])}
            if any(legend.values()):
                anomalies.append(position|{k:v for k,v in legend.items() if v})
    return counts, next_moves, rechecks, anomalies


def replay_roles(args,out,summary,cases,prompts):
    groups = split_groups(read(args.input))
    universe = {(g,q):dict(question=row["question"],conditions=case_conditions(row,g,q,args.conditions_dir)[0])
                for g,members in groups.items() for q,row in members.items()}
    checked = []
    class Offline:
        def complete(self, request):
            raise AssertionError("Missing exact R0 receipt")
    with ThreadPoolExecutor(max_workers=1) as pool:
        framed,roster=prepare_roles(cases,prompts["R0"],[Offline()],[pool],args.work/"r0",
                                    lambda k,r,from_cache:checked.append((k,r,from_cache)),"microcot",universe=universe)
    assert roster==read(out/"R0_ROSTER.json")
    assert len(checked)==len({r["cache_key"] for r in roster})==summary["counts"]["R0"]["logical"]
    for k,row,cached in checked:
        assert k=="R0" and cached and len(row["attempts"])==1
        a=row["attempts"][0]
        assert not FORBIDDEN & set(nested_keys(json.loads(a["request"]["messages"][1]["content"])))
        assert set(json.loads(a["request"]["messages"][1]["content"]))=={"conditions"}
        assert a["request"]["chat_template_kwargs"]=={"enable_thinking":False}
        checks=reasoning_checks(a)
        if a["http_status"]==200:
            assert checks and all(checks.values())
    return framed,len(checked)


def replay(args,out,summary,rows,cases):
    prompts={k:prompt_path(Path(__file__).parent,k,"microcot").read_text(encoding="utf-8") for k in KINDS}
    assert summary["prompt_sha256"]=={k:sha256(v.encode()).hexdigest() for k,v in prompts.items()}
    assert summary["ledger_sha256"]==sha256(Path(__file__).with_name("ledger_v20.py").read_bytes()).hexdigest()
    stats=defaultdict(lambda:dict(seconds=[],tokens=[],counts=Counter()))
    cases, all_requests = replay_roles(args,out,summary,cases,prompts)
    for group,qid,variant,steps in rows:
        case=cases[group,qid]
        folder=out/"receipts"/component(group)/component(qid)/variant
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
            for f in row["got"]:
                qw=set(words(f["quote"]))
                assert not qw or not qw<=set(words(f["object"]))
            q=row["verified_q"]
            assert all(r["said_in"] is None for r in q["reactions"].values() if r["reaction"]=="没提")
            assert set(q["next_move"])=={"type","said_in","quote"}
            assert q["next_move"]==row["parsed"]["next_move"] and q["next_move"]["type"] in NEXT_MOVES

    assert all_requests==summary["requests"]
    by_group={}
    for group,data in stats.items():
        secs,tokens=data["seconds"],data["tokens"]
        many=data["counts"]
        by_group[group]=dict(many)|dict(request_seconds=round(sum(secs),2),median_request_seconds=round(median(secs),3),
                                       mean_output_tokens=round(mean(tokens),1) if tokens else None)
    return by_group


def table(top,items):
    return "\n".join(["| "+" | ".join(top)+" |","|"+"---|"*len(top),
                      *["| "+" | ".join(map(str,row))+" |" for row in items]])+"\n"


def rate(num,den):
    return f"{num}/{den}（{num/den:.1%}）" if den else "0/0"



def flat(runs, variant):
    return [(g,q,p,rs) for (g,q),vs in runs.items() for p,rs in vs.items() if p==variant or variant is None]


def totals(runs, cases, variant):
    return sums_for(((g,q,rs) for g,q,_,rs in flat(runs,variant)),cases)[:2]


def paired(runs_a,runs_b):
    assert set(runs_a)==set(runs_b)
    for key in runs_a:
        a,b=runs_a[key]["a"],runs_b[key]["b"]
        assert [r["step"] for r in a]==[r["step"] for r in b]
        yield from zip(a,b,strict=True)


def write_chain(path, base, cases, runs, ideal):
    original=base.chain_card
    def card(row):
        a,b,_,d=original(row)
        t=row["intent"]
        if constraints:=t["self_constraints"]:
            a+="；"+base.safe_cell("自加限定 "+ "、".join(f'{x["term"]}（{x["kind"]}）' for x in constraints))
        turns=[]
        for e in row["state_changes"]:
            line=f'{e["type"]} {e["object"]}'
            if e.get("condition"):
                line+=f' {e["condition"]}'
            if e.get("conditions") and e["type"]=="带冲突继续押注":
                line+="（"+ "、".join(e["conditions"])+"）"
            if e.get("verdict") or e.get("out_of_question_premise"):
                annotations=[f'V {e["verdict"]}'] if e.get("verdict") else []
                if e.get("out_of_question_premise"):
                    annotations.append("题外自加前提")
                line+="（"+"；".join(annotations)+"）"
            turns.append(line)
        turns.extend(f'没理会 {f.get("eid") or "D/"+f["id"]} {f["object"]}' for f in row["unheeded"])
        if missing:=row["verified_q"]["missing_reactions"]:
            turns.append("未判 "+ "、".join(missing))
        move=row["parsed"]["next_move"]
        if move["said_in"] is None:
            d=base.safe_cell(move["type"])
        return a,b,base.safe_cell("；".join(turns)),d
    base.chain_card=card
    try:
        path.write_text(base.render_chains(cases,runs,ideal).replace("LedgerCredit v19.1","LedgerCredit v20",1),
                        encoding="utf-8")
    finally:
        base.chain_card=original


def recall_packet(args, base, cases, runs, ideal):
    packet=list(base.ideal_items(cases,runs,ideal))
    def ref(r):
        return f"{r['id']}/{r['step']}/{r['doc']}/{r['variant']}"
    assert sorted(ref(r) for r in packet)==sorted(read(args.work/"GATE_PROFILE.json")["recall_keys"])
    save(args.work/"RECALL_PACKET_v20_pilot8.json",packet)
    for r in packet:
        accepted={f["id"] for f in r["selected"]}
        print(ref(r),r["reference"])
        for f in r["facts"]:
            print("  Q" if f["id"] in accepted else "  D",f["object"],",".join(f["sent_ids"]),f["doc_meta"]["date"],
                  " ".join(f["quote"].split())[:275])


def pilot_report(args, base, cases, versions, summary, stats):
    a_gate=read(args.work/"pilot8/AUTO_GATE.json")
    review=read(args.work/"RECALL_REVIEW_v20_pilot8.json")
    selected=sum(x["selected_hit"] for x in review)
    assert len(review)==20 and sorted(x["key"] for x in review)==sorted(a_gate["profile"]["recall_keys"])
    current=versions[-1]
    labels=["v19.2 A","v19.4","v19.4.1","v19.5","v20"]
    paired_stability=[agreement(paired(v,v)) if all("b" in p for p in v.values()) else None for v in versions]
    assert dict(paired_stability[-1])==a_gate["agreement"]
    packed=[{mode:totals(v,cases,mode) for mode in next(iter(v.values()))} for v in versions]
    for v,(c,m) in packed[-1].items():
        assert c["steps"]==a_gate["by_pass"][v]["rows"]==100
        assert c["q_missing"]==a_gate["by_pass"][v]["missing_reactions"]
        assert dict(m)==a_gate["by_pass"][v]["moves"]
    handoff=read(args.work/"HANDOFF_DONE.json")
    status=handoff["holdout_status"]
    text=["# LedgerCredit v20 pilot8 双遍回归","",
          f"8 条轨迹每遍共 100 步的 a/b 两遍合计 {summary['requests']} 个请求，耗时 {summary['seconds']:.2f} 秒。",
          ("holdout42 与稳定性补跑均完成。" if status=="complete"
           else f"留出流程状态为 {status}。"),
          (f"服务恢复核验 {handoff['recovered_replicas']}/4，全部使用原端口。"),
          "T 具体实体步包含纯打开动作。D 与 Q 一致率沿用 v19.2 的配对规则。",
          "核心账本逐步比较归一化 bet、确认条件、排除对象及冲突条件。顺序、引文位置和 leads 不参与该指标。"
          "各版均以同一程序重算。单步事件按本步状态变化类型、归一化对象、条件、判决/题内标记与下一动作类别比较，"
          "不比较历史快照、证据编号及定位句。Q 反应一致率以同文档、同主体且两遍均有有效标签的对齐证据为分母。","",
          "## 门禁",""]
    gate_table=[
        ("工程零错"," / ".join(map(str,[a_gate["truncated"],a_gate["json_unjudged"],
           sum(v["missing_reactions"] for v in a_gate["by_pass"].values())]))+"（截断 / 未恢复 JSON / Q 缺反应）",
         "通过" if a_gate["checks"]["engineering"] else "未通过"),
        ("人工召回 ≥19/20",f"{selected}/20","通过" if selected>=19 else "未通过"),
    ]
    text += [table(("底线","实测","结论"),gate_table),"## 各版同口径",""]
    def both(values,fn):
        return " / ".join(str(fn(*each)) for each in values.values())
    grid=[
        ("T 具体实体步 a/b",lambda c,m:c["specific_steps"]),
        ("T 具体实体步（仅搜索） a/b",lambda c,m:rate(c["search_specific_steps"],c["search_steps"])),
        ("T 重查已确认 a/b",lambda c,m:c["recheck_steps"]),
        ("Q 缺反应 a/b",lambda c,m:c["q_missing"]),
        ("Q 没提定位归一 a/b",lambda c,m:c["q_cleared"]),
        ("Q 有效证据项 a/b",lambda c,m:c["q_evidence"]),
        ("D 裸名过滤数 a/b",lambda c,m:c["bare_name_filtered"]),
        ("D 跨角色否定拦截 a/b",lambda c,m:c["cross_role_negation_blocked"]),
        ("D 输入去噪句数 a/b",lambda c,m:c["d_input_removed"]),
        ("D 匿名主体回退 a/b",lambda c,m:c["anonymous_title_fallback"]),
        ("Q 单篇限流 a/b",lambda c,m:c["per_doc_cap"]),
        ("关联角色确认快照累计 a/b",lambda c,m:c["linked_after"]),
        ("没理会事件 a/b",lambda c,m:c["unheeded"]),
        ("旧规则输出中不符 v20 门槛 a/b",lambda c,m:c["legacy_unheeded_below_rule"]),
        ("未提及背景事实被抑制 a/b",lambda c,m:c["background_suppressed"]),
        ("自加限定命中 / 程序拦截 a/b",lambda c,m:f'{c["self_constraints"]} / {c["self_constraints_filtered"]}'),
        ("V 判为题外前提 a/b",lambda c,m:c["out_of_question"]),
        *[(label+" a/b",lambda c,m,k=k:c[k]) for label,k in
           (("无新证据重押","revisit_rejected_no_new_evidence"),
            ("新证据重开","reopen_rejected_with_evidence"),("带冲突继续押注","pursue_conflicted"))],
        *[(k+" a/b",lambda c,m,k=k:m[k]) for k in (*NEXT_MOVES,"unclassified")],
    ]
    compare=[(k,*(both(v,fn) for v in packed)) for k,fn in grid]
    compare.extend([
        (title,*[(rate(m[k],m[d]) if m is not None else "—") for m in paired_stability]) for title,k,d in (
            ("单步独立事件跨遍一致","step_local_events","stages"),("核心语义账本跨遍一致","ledger_core","stages"),("严格账本跨遍一致","ledger_exact","stages"),
            ("Q 反应跨遍一致","q_semantic","q_semantic_total"),
            ("D 逐事实跨遍配对","d_fact_matched","d_fact_union"),("下一步类型跨遍一致","next_same_type","next_common"))])
    prior_reviews=(read(args.baseline192/"RECALL_REVIEW_microcot.json"),
                   read(args.baseline194/"RECALL_REVIEW_v194_pilot8.json"),
                   read(args.baseline1941/"RECALL_REVIEW_v1941_pilot8.json"),
                   read(args.baseline195/"RECALL_REVIEW_v195_pilot8.json"))
    compare.append(("人工核对事实进入 Q",*[
        f"{sum(r['selected_hit'] for r in rr)}/{len(rr)}" for rr in (*prior_reviews,review)]))
    text += [table(("指标",*labels),compare),"## 本轮请求表现","",
             table(("组","实际请求","中位时延（秒）","平均输出 token","未判 / 截断 / JSON 重试"),[
                 (g,v["requests"],v["median_request_seconds"],v["mean_output_tokens"],
                  f"{v['unjudged']} / {v['truncated']} / {v['json_retries']}") for g,v in stats.items()]),
             "## 点名复核",""]
    role_roster=read(args.work/"pilot8/R0_ROSTER.json")
    role_stat=summary["counts"]["R0"]
    sections=[
        "## R0 角色清单与提示词长度","",
        f"R0 实际新发 {role_stat['new_requests']} 次，已有回执复用 {role_stat['reused_requests']} 次。"
        f"结构回退 {sum(r['role_fallback'] for r in role_roster)} 条轨迹。a/b 共用角色清单。",
        "同一题若有多个冻结条件版本，R0 一次读取该题条件的去重合并，并将角色映回各版本，"
        "每条轨迹仍使用原有条件 ID 和文本。R0 无轨迹内容、参考答案或删步标注。","",
        table(("Prompt","字符"),[(k,len(prompt_path(args.work,k,"microcot").read_text(encoding="utf8")))
                                 for k in KINDS]),"",
        table(("轨迹","目标角色","条件角色","关联角色"),[
            (base.safe_cell(r["id"]),r["answer_role"]," / ".join(f"{c['id']}={c['role']}" for c in r["conditions"]),
             ", ".join(r["linked_roles"]) or "—") for r in role_roster]),"",
        "## 点名复核","",
    ]
    text[-2:] = sections
    if args.focus_notes:
        text += [args.focus_notes.read_text(encoding="utf8"),""]
    text += ["## 20 项人工关键事实","",
             table(("轨迹 / 步 / 文档 / 遍","D 命中","送入 Q","依据"),[
                 (r["key"],"是" if r["hit"] else "否","是" if r["selected_hit"] else "否",base.safe_cell(r["reason"]))
                 for r in review])]
    (args.work/"DIAGNOSIS_v20_PILOT8.md").write_text("\n".join(text)+"\n",encoding="utf8")
    save(args.work/"PILOT_METRICS.json",dict(by_version=packed,stability=paired_stability,requests=stats))


def holdout_report(args, base, cases, summary, runs, request_stats, bs, blind, blind_request_stats):
    groups=list(request_stats)
    columns={}
    for group in groups:
        gr={k:v for k,v in runs.items() if k[0]==group}
        picked={k:v for k,v in blind.items() if k[0]==group}
        assert len(picked)==2
        both_a={k:gr[k] for k in picked}
        c,m=totals(gr,cases,"a")
        columns[group]=dict(traces=len(gr),main=c,moves=m,
                            paired=agreement(paired(both_a,picked)),requests=request_stats[group],
                            b_requests=blind_request_stats[group])
    grid=[
       ("轨迹",lambda d:d["traces"]),
       ("步",lambda d:d["main"]["steps"]),
       ("实际请求",lambda d:d["requests"]["requests"]),
       ("累计请求耗时（秒，含并发重叠）",lambda d:d["requests"]["request_seconds"]),
       ("单请求时延中位数",lambda d:d["requests"]["median_request_seconds"]),
       ("平均输出 token",lambda d:d["requests"]["mean_output_tokens"]),
       ("截断 / JSON 重试 / 未恢复 JSON / 未判",lambda d:" / ".join(str(d["requests"].get(k,0)) for k in
                                                              ("truncated","json_retries","failed_json","unjudged"))),
       ("Q 缺反应 / 归一化",lambda d:f'{d["main"]["q_missing"]} / {d["main"]["q_cleared"]}'),
       ("T 具体实体率",lambda d:rate(d["main"]["specific_steps"],d["main"]["steps"])),
       ("T 重查率",lambda d:rate(d["main"]["repeat_steps"],d["main"]["steps"])),
       ("T 重查已确认",lambda d:d["main"]["recheck_steps"]),
       ("D 事实 / 程序截句 / 裸名过滤",lambda d:
          f'{d["main"]["got_facts"]} / {d["main"]["d_transacted_trunc"]} / {d["main"]["bare_name_filtered"]}'),
       ("D 跨角色否定拦截",lambda d:d["main"]["cross_role_negation_blocked"]),
       ("Q 单篇限流",lambda d:d["main"]["per_doc_cap"]),
       ("未提背景被抑制",lambda d:d["main"]["background_suppressed"]),
       ("V 次数",lambda d:d["main"]["v_calls"]),
       ("V 成立率",lambda d:rate(d["main"]["v_established"],d["main"]["v_calls"])),
       ("V 回滚率",lambda d:rate(d["main"]["v_rollback"],d["main"]["v_calls"])),
       *[(k,lambda d,k=k:d["moves"][k]) for k in (*NEXT_MOVES,"unclassified")],
       ("盲测 b 请求",lambda d:d["b_requests"]["requests"]),
       ("盲测 b 截断 / JSON 失败",lambda d:f'{d["b_requests"].get("truncated",0)} / {d["b_requests"].get("failed_json",0)}'),
       ("盲测 D 逐事实配对",lambda d:rate(d["paired"]["d_fact_matched"],d["paired"]["d_fact_union"])),
       ("盲测 Q 反应一致",lambda d:rate(d["paired"]["q_semantic"],d["paired"]["q_semantic_total"])),
       ("盲测单步独立事件一致",lambda d:rate(d["paired"]["step_local_events"],d["paired"]["stages"])),
       ("盲测核心语义账本一致",lambda d:rate(d["paired"]["ledger_core"],d["paired"]["stages"])),
       ("盲测严格账本一致",lambda d:rate(d["paired"]["ledger_exact"],d["paired"]["stages"])),
    ]
    combined=agreement(paired({k:runs[k] for k in blind},blind))
    out=["# LedgerCredit v20 holdout42 泛化报告","",
         f"42 条、463 步单遍 a 运行 {summary['seconds']:.2f} 秒，{summary['requests']} 个请求，"
         f"吞吐 {summary['requests']/summary['seconds']:.2f} 请求／秒。",
         f"补跑 b 覆盖 8 条、{bs['roster']['steps']} 步，耗时 {bs['seconds']:.2f} 秒。"
         "每组取最长及较低中位轨迹，按步数与 ID 排序，抽样在回归开始前冻结。","",
         "Q 反应一致率按对齐且双遍有效的证据计。D 配对率以两遍的事实并集为分母。"
         "重叠的分组请求时间不等于各组墙钟耗时。各分组请求表不计 R0。","",
         f"R0 在 a 遍新发 {summary['counts']['R0']['new_requests']}、复用 {summary['counts']['R0']['reused_requests']}；"
         f"补跑 b 遍新发 {bs['counts']['R0']['new_requests']}、复用 {bs['counts']['R0']['reused_requests']}。","",
         table(("指标",*groups),[(label,*(fn(columns[g]) for g in groups)) for label,fn in grid]),"",
         "## 盲测合计","",
         table(("指标","值"),[(name,rate(combined[k],combined[d])) for name,k,d in
            (("D 逐事实配对","d_fact_matched","d_fact_union"),("Q 反应一致","q_semantic","q_semantic_total"),
             ("单步独立事件一致","step_local_events","stages"),("核心语义账本一致","ledger_core","stages"),("严格账本一致","ledger_exact","stages"),
             ("动作类型一致","next_same_type","next_common"))])]
    (args.work/"DIAGNOSIS_v20_HOLDOUT42.md").write_text("\n".join(out)+"\n",encoding="utf8")
    save(args.work/"HOLDOUT_METRICS.json",dict(groups=columns,blind_combined=combined))
    write_chain(args.work/"CHAIN_LINES_v20_holdout_sample.md",base,{k:cases[k] for k in blind},
                {k:runs[k] for k in blind},{})


def main(args):
    sys.path.append(str(args.baseline192))
    import diagnose_v192 as base
    root=args.work/"pilot8"
    summary=read(root/"SUMMARY.json")
    runs=read_runs(root,summary)
    cases=load_cases(args.input,"pilot8",args.subsets,args.conditions_dir)
    assert set(runs)==set(cases)
    assert sha256(args.input.read_bytes()).hexdigest()==summary["input_sha256"]
    ideal=read(args.ideal)["chains"]
    if args.packet:
        recall_packet(args,base,cases,runs,ideal)
        return
    versions=[]
    for p in (args.baseline192/"microcot",args.baseline194/"pilot8",args.baseline1941/"pilot8",args.baseline195/"pilot8"):
        s=read(p/"SUMMARY.json")
        assert s["input_sha256"]==summary["input_sha256"]
        versions.append(read_runs(p,s))
    versions.append(runs)
    pilot_report(args,base,cases,versions,summary,replay(args,root,summary,flat(runs,None),cases))
    write_chain(args.work/"CHAIN_LINES_v20_pilot8.md",base,cases,runs,{})
    h=args.work/"holdout42"
    b=args.work/"holdout_stab8"
    if (h/"SUMMARY.json").is_file() and (b/"SUMMARY.json").is_file():
        hs,bs=read(h/"SUMMARY.json"),read(b/"SUMMARY.json")
        hh,bb=read_runs(h,hs),read_runs(b,bs)
        hc=load_cases(args.input,"holdout42",args.subsets,args.conditions_dir)
        bc=load_cases(args.input,"holdout_stab8",args.subsets,args.conditions_dir)
        assert set(hh)==set(hc) and set(bb)==set(bc)
        assert set(runs).isdisjoint(hh) and set(bb)<set(hh)
        assert read(root/"PILOT_GATE.json")["passed"]
        for k in ("input_sha256","ledger_sha256","prompt_sha256","service_sha256","job"):
            assert summary[k]==hs[k]==bs[k]
        holdout_report(args,base,hc,hs,hh,replay(args,h,hs,flat(hh,None),hc),bs,bb,replay(args,b,bs,flat(bb,None),bc))
    print("replayed",summary["requests"],"pilot requests; holdout complete:",(b/"SUMMARY.json").is_file())


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for v in ("work","baseline192","baseline194","baseline1941","baseline195","input","subsets","conditions-dir","ideal"):
        p.add_argument(f"--{v}",type=Path,required=True)
    p.add_argument("--focus-notes",type=Path)
    p.add_argument("--packet",action="store_true")
    main(p.parse_args())

