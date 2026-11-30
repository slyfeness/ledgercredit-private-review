"""Aggregate measured attempt latency and completion tokens from existing receipts."""
from collections import defaultdict
import json
from pathlib import Path
from statistics import median
import sys


def aggregate(root):
    summary = json.loads((root/"SUMMARY.json").read_bytes())
    attempts = defaultdict(list)
    for path in (root/"receipts").rglob("*.json"):
        row = json.loads(path.read_bytes())
        attempts[row["kind"]].extend(row["attempts"])
    assert sum(map(len,attempts.values())) == summary["requests"]
    assert all(len(rows)==summary["counts"][k]["requests"] for k,rows in attempts.items())

    def describe(rows):
        seconds = [a["elapsed_seconds"] for a in rows]
        tokens = [a["output_tokens"] for a in rows if type(a["output_tokens"]) is int]
        return dict(requests=len(rows), token_counted=len(tokens), completion_tokens=sum(tokens),
                    mean_completion_tokens=sum(tokens)/len(tokens) if tokens else None,
                    median_seconds=median(seconds) if seconds else None)

    return dict(all=describe([a for rows in attempts.values() for a in rows]),
                by_kind={k:describe(rows) for k,rows in attempts.items()})


if __name__ == "__main__":
    dest,*paths = map(Path,sys.argv[1:])
    dest.write_text(json.dumps({p.name:aggregate(p) for p in paths})+"\n",encoding="utf-8")
