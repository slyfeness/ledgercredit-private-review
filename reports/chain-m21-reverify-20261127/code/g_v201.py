"""Isolated answer relevance audit. This module never runs within the ledger."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

from pilot_gate_v201 import read_runs
from run_v201 import load_cases,read,save

RELATIONS = {"命中答案","关键线索","无关干扰"}


def reference_value(value):
    if isinstance(value,str):
        return value.strip() or None
    if isinstance(value,list):
        items = [s.strip() for s in value if isinstance(s,str) and s.strip()]
        return items or None
    return None


def g_label(value):
    if not isinstance(value,dict) or set(value)!={"reason","answer_relation"}:
        return None
    reason,relation = value["reason"],value["answer_relation"]
    if (not isinstance(reason,str) or not reason.strip() or
            not isinstance(relation,str) or relation not in RELATIONS):
        return None
    return dict(reason=reason,answer_relation=relation)


def g_plan(case,reference,variants,scope):
    reference=reference_value(reference)
    if reference is None:
        return {},[]
    requests,records={},[]
    conditions=[{k:c[k] for k in ("id","text","role") if k in c} for c in case["conditions"]]
    for variant,rows in variants.items():
        for row in rows:
            for fact in row["unheeded"]:
                payload = dict(question=case["question"],conditions=conditions,
                               reference_answer=reference,
                               fact={k:fact[k] for k in ("object","role","quote","conditions")})
                fact_id=fact["id"]
                key=sha256(json.dumps([scope,fact_id,payload],ensure_ascii=False,sort_keys=True).encode("utf8")).hexdigest()
                requests[key]=payload
                records.append((dict(variant=variant,step=row["step"],fact_id=fact_id),key))
    return requests,records


def role_ready(root):
    passed=read(root/"pilot8/PILOT_GATE.json")
    assert passed["passed"]
    a,b,c=(read(root/d/"SUMMARY.json") for d in ("pilot8","holdout42","holdout_stab8"))
    for k in ("prompt_sha256","input_sha256","ledger_sha256","service_sha256","job"):
        assert a[k]==b[k]==c[k]
    assert [(x["roster"]["total"],x["roster"]["steps"],x["passes"]) for x in (a,b,c)] == [
        (8,100,["a","b"]),(42,463,["a"]),(8,96,["b"])]
    return a,b


def build_requests(args):
    a,b=role_ready(args.work)
    answers=read(args.reference)
    requests,occurrences={},[]
    counts=Counter()
    by_subset={}
    for subset,summary in (("pilot8",a),("holdout42",b)):
        local=Counter()
        cases=load_cases(args.input,subset,args.subsets,args.conditions_dir)
        roles={(x["group"],x["id"]):x["conditions"] for x in read(args.work/subset/"R0_ROSTER.json")}
        results=read_runs(args.work/subset,summary)
        assert set(cases)==set(results)==set(roles)
        for (group,qid),case in cases.items():
            group_answers=answers.get(group,{})
            reference=reference_value(group_answers.get(qid)) if isinstance(group_answers,dict) else None
            local["trajectories"]+=1
            local["trajectories_with_reference"]+=reference is not None
            local["unheeded"]+=sum(len(row["unheeded"]) for rows in results[group,qid].values() for row in rows)
            plan,rows=g_plan(case|{"conditions":roles[group,qid]},reference,results[group,qid],[group,qid])
            requests.update(plan)
            occurrences.extend((dict(subset=subset,group=group,id=qid)|row,key) for row,key in rows)
            local["with_reference"]+=len(rows)
        local["missing_reference_facts"]=local["unheeded"]-local["with_reference"]
        by_subset[subset]=dict(local)
        counts.update(local)
    return requests,occurrences,dict(counts),by_subset


def run(args):
    from qwen_v201 import checked_clients, prompt_path, wire, reasoning_checks
    requests,occurrences,counts,by_subset=build_requests(args)
    prompt=prompt_path(Path(__file__).resolve().parent,"G","microcot").read_text(encoding="utf8")
    model_args=None
    if not args.replay:
        model_args=checked_clients(read(args.service),args.job,args.work,save,args.smoke)
    folder=args.work/"g_receipts"
    start=monotonic()

    def one(item):
        index,(key,payload)=item
        path=folder/f"{key}.json"
        request=wire(prompt,payload,"microcot")
        if path.is_file():
            rec=read(path)
        else:
            assert model_args is not None, f"Missing G receipt {key}"
            model=model_args[index%len(model_args)]
            attempts=[model.complete(request)]
            first=attempts[0]
            if first["finish_reason"]!="stop" or g_label(first["parsed"]) is None:
                attempts.append(model.complete(request))
            last=attempts[-1]
            rec=dict(attempts=attempts,label=g_label(last["parsed"]) if last["finish_reason"]=="stop" else None)
            save(path,rec)
        assert 1<=len(rec["attempts"])<=2
        for a in rec["attempts"]:
            assert a["request"]==request
            if a["http_status"]==200:
                flags=reasoning_checks(a)
                assert flags and all(flags.values())
        last=rec["attempts"][-1]
        assert rec["label"]==(g_label(last["parsed"]) if last["finish_reason"]=="stop" else None)
        return key,rec

    with ThreadPoolExecutor(max_workers=24) as pool:
        results=dict(pool.map(one,enumerate(requests.items())))
    assert set(results)=={p.stem for p in folder.glob("*.json")}
    rows=[identity|{"key":key,"label":results[key]["label"]} for identity,key in occurrences]
    summary=dict(counts,by_subset=by_subset,unique=len(results),
                 requests=sum(len(row["attempts"]) for row in results.values()),
                 valid=sum(row["label"] is not None for row in rows),
                 relations=dict(Counter(row["label"]["answer_relation"] for row in rows if row["label"] is not None)),
                 invalid=sum(row["label"] is None for row in rows),
                 reason_over_25=sum(row["label"] is not None and len(row["label"]["reason"].split())>25
                                    for row in rows))
    if args.replay:
        assert rows==read(args.work/"G_LABELS.json")
        old=read(args.work/"G_SUMMARY.json")
        assert summary=={k:v for k,v in old.items() if k!="seconds"}
        print(json.dumps({"verified_g_receipts":len(results),"inconsistent_g":0}),flush=True)
    else:
        summary["seconds"]=round(monotonic()-start,2)
        save(args.work/"G_LABELS.json",rows)
        save(args.work/"G_SUMMARY.json",summary)
        print(json.dumps(summary,ensure_ascii=False),flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for arg in ("input","subsets","conditions-dir","work","reference"):
        p.add_argument("--"+arg,type=Path,required=True)
    p.add_argument("--service",type=Path)
    p.add_argument("--smoke",type=Path)
    p.add_argument("--job")
    p.add_argument("--replay",action="store_true")
    run(p.parse_args())
