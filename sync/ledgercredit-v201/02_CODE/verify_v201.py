"""Exact no-network replay of all sealed ledger receipts."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean,median

from ledger_v201 import NEXT_MOVES,run_chain,words
from pilot_gate_v201 import read_runs
from qwen_v201 import prompt_path,reasoning_checks
from run_v201 import (FORBIDDEN,KINDS,case_conditions,component,input_keys as nested_keys,
                      load_cases,prepare_roles,read,save,split_groups)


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
    assert summary["ledger_sha256"]==sha256(Path(__file__).with_name("ledger_v201.py").read_bytes()).hexdigest()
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
            if row["audit"]["q_skipped_empty_step"]:
                assert not row["unheeded"] and not q["missing_reactions"]
                assert folder/f'{row["step"]}/Q.json' not in consumed
                assert all(r["reaction"]=="没提" and r["said_in"] is None for r in q["reactions"].values())

    assert all_requests==summary["requests"]
    by_group={}
    for group,data in stats.items():
        secs,tokens=data["seconds"],data["tokens"]
        many=data["counts"]
        by_group[group]=dict(many)|dict(request_seconds=round(sum(secs),2),median_request_seconds=round(median(secs),3),
                                       mean_output_tokens=round(mean(tokens),1) if tokens else None)
    return by_group



def main(args):
    subsets=("pilot8",) if args.pilot_only else ("pilot8","holdout42","holdout_stab8")
    results={}
    signatures={}
    for subset in subsets:
        root=args.work/subset
        summary=read(root/"SUMMARY.json")
        assert summary["input_sha256"]==sha256(args.input.read_bytes()).hexdigest()
        signatures[subset]=summary
        cases=load_cases(args.input,subset,args.subsets,args.conditions_dir)
        runs=read_runs(root,summary)
        assert set(cases)==set(runs)
        rows=[(g,q,p,rs) for (g,q),modes in runs.items() for p,rs in modes.items()]
        statistics=replay(args,root,summary,rows,cases)
        results[subset]=dict(requests=summary["requests"],chains=len(rows),
                             stages=sum(len(rs) for _,_,_,rs in rows),
                             q_skipped=sum(r["audit"]["q_skipped_empty_step"] for _,_,_,rs in rows for r in rs),
                             requests_by_group=statistics)
    if not args.pilot_only:
        a,b,c=(signatures[k] for k in subsets)
        assert read(args.work/"pilot8/PILOT_GATE.json")["passed"]
        for k in ("input_sha256","ledger_sha256","prompt_sha256","service_sha256","job"):
            assert a[k]==b[k]==c[k]
        sets=[{(i["group"],i["id"]) for i in x["roster"]["items"]} for x in (a,b,c)]
        assert sets[0].isdisjoint(sets[1]) and sets[2]<sets[1]
        assert [results[k]["stages"] for k in subsets]==[200,463,96]
    assert results["pilot8"]["stages"]==200
    output=dict(chains=results,inconsistencies=0)
    save(args.work/"CHAIN_REPLAY.json",output)
    print(json.dumps(output,ensure_ascii=False),flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for arg in ("input","subsets","conditions-dir","work"):
        p.add_argument("--"+arg,type=Path,required=True)
    p.add_argument("--pilot-only",action="store_true")
    main(p.parse_args())
