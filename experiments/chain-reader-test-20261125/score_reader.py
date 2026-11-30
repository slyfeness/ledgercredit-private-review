# -*- coding: utf-8 -*-
"""Score the reader test (Claude's own scoring; generic code, reads private files locally).
Truth = labels/tier from ledger_v133 on the hand reference record (REF_LABELS.internal.json, key ref_<q>).
Compares: reader on ref chains, reader on judge chains, program on judge chains (baseline), and a-vs-b stability.
Usage: python score_reader.py [results_dir]
"""
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results"
TRUTH = json.loads((HERE / "REF_LABELS.internal.json").read_text(encoding="utf-8"))
IDS = ["205", "18", "853", "270", "301", "183"]


def load(name):
    p = RES / name
    if not p.exists():
        return {}
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l]
    return {r["id"]: r for r in rows}


def reader_steps(stage, whole, source, q, mode):
    """{step: (labels set, tier)} for one chain."""
    out = {}
    if mode == "stage":
        for s in TRUTH[f"ref_{q}"]:
            r = stage.get(f"{source}_{q}_s{s['step']}")
            if r and r.get("passed") and isinstance(r.get("parsed"), dict):
                out[s["step"]] = (set(r["parsed"].get("labels") or []), r["parsed"].get("tier"))
    else:
        r = whole.get(f"{source}_{q}")
        if r and r.get("passed") and isinstance(r.get("parsed"), dict):
            for s in r["parsed"].get("steps", []):
                out[s.get("step")] = (set(s.get("labels") or []), s.get("tier"))
    return out


def compare(pred_of):
    per = collections.defaultdict(lambda: [0, 0, 0])
    tier_ok = n = missing = 0
    for q in IDS:
        pred = pred_of(q)
        for s in TRUTH[f"ref_{q}"]:
            n += 1
            if s["step"] not in pred:
                missing += 1
                continue
            labs, tier = pred[s["step"]]
            tier_ok += tier == s["tier"]
            truth = set(s["labels"])
            for x in truth | labs:
                per[x][0 if (x in truth and x in labs) else 1 if x in truth else 2] += 1
    return tier_ok, n, missing, dict(per)


def stability(a_of, b_of):
    ok = n = 0
    for q in IDS:
        a, b = a_of(q), b_of(q)
        for st in set(a) & set(b):
            n += 1
            ok += a[st][1] == b[st][1]
    return ok, n


def main():
    files = {k: load(f"{k}.jsonl") for k in ("R_stage_a", "R_stage_b", "R_whole_a", "R_whole_b")}
    prog = lambda q: {s["step"]: (set(s["labels"]), s["tier"]) for s in TRUTH[f"judge_{q}"]}
    t, n, m, per = compare(prog)
    print(f"program on judge chains: tier {t}/{n}")
    for mode in ("stage", "whole"):
        for source in ("ref", "judge"):
            fa = lambda q, r="a": reader_steps(files[f"R_stage_{r}"], files[f"R_whole_{r}"], source, q, mode)
            fb = lambda q: fa(q, "b")
            t, n, m, per = compare(fa)
            s_ok, s_n = stability(fa, fb)
            print(f"\nreader-{mode} on {source} chains (run a): tier {t}/{n}, unjudged {m}; a==b tier {s_ok}/{s_n}")
            for k, v in sorted(per.items(), key=lambda kv: -sum(kv[1])):
                print(f"  {k}: both {v[0]} / truth-only {v[1]} / reader-only {v[2]}")


if __name__ == "__main__":
    main()
