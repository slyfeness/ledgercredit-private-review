"""Compute both pilot gates from saved traces and a bound manual audit."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

from ledger_v201 import NEXT_MOVES, UNKNOWN
from run_v201 import component, read, save
from stability_v201 import agreement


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
    trunc=sum(g.get("truncated",0) for g in summary["counts"].values())
    parse=sum(g.get("parse_unjudged",0) for g in summary["counts"].values())
    details={
        "zero_truncated":trunc==0,
        "zero_json_failures":parse==0,
        "zero_missing_reactions":all(s["missing_reactions"]==0 for s in by_pass.values()),
    }
    checks=dict(engineering=all(details.values()))
    return dict(checks=checks,details=details,automatic_passed=all(checks.values()),
                by_pass=by_pass,agreement=dict(matched),truncated=trunc,json_unjudged=parse)



def main(out,profile_file):
    profile=read(profile_file)
    file=out/"SUMMARY.json"
    summary=read(file)
    runs=read_runs(out,summary)
    digest=sha256(file.read_bytes()).hexdigest()
    result=evaluate(summary,runs,profile)|dict(summary_sha256=digest,profile=profile)
    save(out/"AUTO_GATE.json",result)
    save(out/"PILOT_GATE.json",result|{"passed":result["automatic_passed"]})
    print(json.dumps({k:v for k,v in result.items() if k!="profile"}),flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--profile",type=Path,required=True)
    a=p.parse_args()
    main(a.out,a.profile)

