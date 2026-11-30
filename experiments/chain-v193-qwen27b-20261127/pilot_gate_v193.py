"""Compute pilot acceptance metrics and bind manual review to the exact run."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from ledger_v193 import UNKNOWN
from run_v193 import component, load_cases, read, save


def steps_for(out, summary):
    import json
    for item in summary["roster"]["items"]:
        p=out/"results"/component(item["group"])/component(item["id"])/"a.jsonl"
        rows=[json.loads(line) for line in p.read_text(encoding="utf-8").splitlines()]
        assert len(rows)==item["steps"]
        yield item["group"],item["id"],rows


def safety_counts(rows, cases, focus):
    counts=Counter()
    labels=Counter()
    for group,qid,steps in rows:
        conds={c["id"] for c in cases[group,qid]["conditions"]}
        for row in steps:
            i=row["intent"]
            q=row["verified_q"]
            counts["steps"]+=1
            specific=any(t["object"]!=UNKNOWN for t in i["targets"])
            counts["specific_steps"]+=specific
            counts["missing_reactions"]+=len(q["missing_reactions"])
            counts["not_mentioned_said_in_cleared"]+=q["audit"].get("not_mentioned_said_in_cleared",0)
            if i["action"] in ("search","mixed"):
                counts["search_steps"]+=1
                counts["search_specific_steps"]+=specific
                if group==focus:
                    counts["focus_search_steps"]+=1
                    counts["focus_full_conditions"]+=bool(conds and any(set(t["conditions"])==conds for t in i["targets"]))
            labels[(q["next_move"] or {}).get("type") or "unclassified"]+=1
    return counts,labels


def main(args):
    profile=read(args.profile)
    summary_file=args.out/"SUMMARY.json"
    summary=read(summary_file)
    assert summary["roster"]["subset"]=="pilot8" and summary["passes"]==["a"]
    assert (summary["roster"]["total"],summary["roster"]["steps"])==(8,100)
    cases=load_cases(args.input,"pilot8",args.subsets,args.conditions_dir)
    assert sha256(args.input.read_bytes()).hexdigest()==summary["input_sha256"]
    rows=list(steps_for(args.out,summary))
    c,m=safety_counts(rows,cases,profile["search_full_group"])
    c["truncated"]=sum(x.get("truncated",0) for x in summary["counts"].values())
    c["json_unjudged"]=sum(x.get("parse_unjudged",0) for x in summary["counts"].values())
    c["unjudged"]=sum(x.get("unjudged",0) for x in summary["counts"].values())
    c["alternative_moves"]=sum(m[k] for k in ("rephrase_retry","switch_condition","verify_locked"))
    checks={
        "zero_truncated":c["truncated"]==0,
        "zero_json_failures":c["json_unjudged"]==0,
        "zero_missing_reactions":c["missing_reactions"]==0,
        "alternative_moves":c["alternative_moves"]>=profile["min_alternative_moves"],
        "specific_entities":c["specific_steps"]>=profile["entity_min"],
        "focus_full_conditions":c["focus_search_steps"]==profile["search_full_denominator"]
                                    and c["focus_full_conditions"]<=profile["search_full_max"],
    }
    digest=sha256(summary_file.read_bytes()).hexdigest()
    gate=dict(checks=checks,profile=profile,metrics=dict(c),next_move=dict(m),summary_sha256=digest,
              automatic_passed=all(checks.values()))
    if args.mode=="auto":
        save(args.out/"AUTO_GATE.json",gate)
    else:
        assert gate==read(args.out/"AUTO_GATE.json") and gate["automatic_passed"]
        audit=read(args.out/"MANUAL_GATE_INPUT.json")
        reviews=audit["review"]
        assert audit["summary_sha256"]==digest
        assert len(reviews)==len(profile["recall_keys"])==10
        assert sorted(r["key"] for r in reviews)==sorted(profile["recall_keys"])
        stages={(qid,row["step"]):row for _,qid,rs in rows for row in rs}
        for item in reviews:
            qid,n,doc,variant=item["key"].split("/")
            assert variant=="a" and type(item["selected_hit"]) is bool and item["reason"].strip()
            assert not item["selected_hit"] or any(f["doc"]==doc for f in stages[qid,int(n)]["evidence"])
        hits=sum(r["selected_hit"] for r in reviews)
        gate["checks"]["manual_recall"]=hits>=profile["min_recall"]
        gate["manual_recall"]={"hits":hits,"total":10}
        gate["passed"]=all(gate["checks"].values())
        save(args.out/"PILOT_GATE.json",gate)
    print(gate,flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("auto","review"))
    for arg in ("out","profile","input","subsets","conditions-dir"):
        p.add_argument(f"--{arg}",type=Path,required=True)
    main(p.parse_args())

