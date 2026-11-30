"""Compute both pilot gates from saved traces and a bound manual audit."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

from ledger_v1941 import NEXT_MOVES, UNKNOWN, has_pair
from run_v1941 import component, read, save
from stability_v1941 import agreement


def read_runs(out, summary):
    runs={}
    for it in summary["roster"]["items"]:
        g,q=it["group"],it["id"]
        dest=out/"results"/component(g)/component(q)
        variants={}
        for mode in summary["passes"]:
            rows=[json.loads(l) for l in (dest/f"{mode}.jsonl").read_text(encoding="utf8").splitlines()]
            assert len(rows)==it["steps"]
            variants[mode]=rows
        runs[g,q]=variants
    return runs


def evaluate(summary, runs, profile):
    expected=summary["roster"]["steps"]
    assert summary["passes"]==["a","b"] and expected==100
    assert sum(summary["completed"].values())==2*len(runs)==16
    by_pass={}
    pairs=[]
    for v in summary["passes"]:
        rows=[r for variants in runs.values() for r in variants[v]]
        moves=Counter((r["parsed"].get("next_move") or {}).get("type","unclassified") for r in rows)
        unknown=sum(n for k,n in moves.items() if k not in NEXT_MOVES)
        by_pass[v]=dict(rows=len(rows),moves=dict(moves),unclassified=unknown,
                        missing_reactions=sum(len(r["verified_q"]["missing_reactions"]) for r in rows),
                        specific_steps=sum(any(t["object"]!=UNKNOWN for t in r["intent"]["targets"]) for r in rows),
                        alternative=sum(moves[k] for k in ("rephrase_retry","switch_condition","verify_locked")))
    for vs in runs.values():
        assert [r["step"] for r in vs["a"]]==[r["step"] for r in vs["b"]]
        pairs.extend(zip(vs["a"],vs["b"],strict=True))
    matched=agreement(pairs)
    assert matched["stages"]==expected
    c=profile["confirmation"]
    confirmed={}
    for variant,rs in runs[c["group"],c["id"]].items():
        row=next(r for r in rs if r["step"]==c["step"])
        cid=c["condition"]
        adopted=[f for f in row["evidence"]
                 if row["verified_q"]["reactions"].get(f["eid"],{}).get("reaction")=="采纳"
                 and any(k["id"]==cid and k["effect"]=="支持" for k in f["conditions"])]
        admitted=[f["eid"] for f in adopted if has_pair(row["ledger_after"]["confirmed"],f["object"],cid)]
        confirmed[variant]=dict(adopted_eids=[f["eid"] for f in adopted],confirmed_eids=admitted,
                               new_confirmations=sum(x["type"]=="确认" and x.get("condition")==cid for x in row["state_changes"]))
    trunc=sum(g.get("truncated",0) for g in summary["counts"].values())
    parse=sum(g.get("parse_unjudged",0) for g in summary["counts"].values())
    checks={
        "zero_truncated":trunc==0,
        "zero_json_failures":parse==0,
        "zero_missing_reactions":all(s["missing_reactions"]==0 for s in by_pass.values()),
        "core_ledger_stability":matched["ledger_core"]>=profile["ledger_minimum"]*expected,
        "q_reaction_stability":matched["q_semantic_total"]>0
            and matched["q_semantic"]>=profile["q_minimum"]*matched["q_semantic_total"],
        "required_condition_confirmation":all(bool(v["confirmed_eids"]) for v in confirmed.values()),
        "next_move_coverage":all(s["rows"]==expected and s["unclassified"]==0 for s in by_pass.values()),
        "next_move_diversity":all(s["alternative"]>=profile["min_alternative"] for s in by_pass.values()),
    }
    return dict(checks=checks,automatic_passed=all(checks.values()),by_pass=by_pass,agreement=dict(matched),
                confirmation=confirmed,truncated=trunc,json_unjudged=parse)


def main(mode,out,profile_file):
    profile=read(profile_file)
    file=out/"SUMMARY.json"
    summary=read(file)
    runs=read_runs(out,summary)
    digest=sha256(file.read_bytes()).hexdigest()
    result=evaluate(summary,runs,profile)|dict(summary_sha256=digest,profile=profile)
    if mode=="auto":
        save(out/"AUTO_GATE.json",result)
    else:
        assert result==read(out/"AUTO_GATE.json") and result["automatic_passed"]
        audit=read(out/"MANUAL_GATE_INPUT.json")
        assert audit["summary_sha256"]==digest
        reviews=audit["review"]
        assert len(reviews)==len(profile["recall_keys"])==20
        assert sorted(r["key"] for r in reviews)==sorted(profile["recall_keys"])
        by_id={q:vs for (_,q),vs in runs.items()}
        for r in reviews:
            q,n,d,v=r["key"].split("/")
            step=next(s for s in by_id[q][v] if s["step"]==int(n))
            assert type(r["selected_hit"]) is bool and r["reason"].strip()
            assert not r["selected_hit"] or any(f["doc"]==d for f in step["evidence"])
        hits=sum(r["selected_hit"] for r in reviews)
        result["checks"]["manual_recall"]=hits>=profile["min_recall"]
        result["manual_recall"]=dict(hits=hits,total=len(reviews))
        result["passed"]=all(result["checks"].values())
        save(out/"PILOT_GATE.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="profile"}),flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("auto","review"))
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--profile",type=Path,required=True)
    a=p.parse_args()
    main(a.mode,a.out,a.profile)

