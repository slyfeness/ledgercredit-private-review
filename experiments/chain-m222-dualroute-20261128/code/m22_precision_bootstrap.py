"""Calculate sampled precision and bootstrap its 95% interval by trajectory."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import random


def estimate(sample):
    clusters=defaultdict(list)
    for key,value in sample:
        clusters[key].append(value)
    values=list(clusters.values())
    rng=random.Random(20261129)
    precision=[]
    for _ in range(2000):
        selected=[r for group in rng.choices(values,k=len(values)) for r in group]
        precision.append(sum(selected)/len(selected))
    precision.sort()
    return {"n":len(sample),"clusters":len(clusters),"precision":sum(x for _,x in sample)/len(sample),
            "bootstrap95":[precision[50],precision[1949]]}


def main():
    root=Path(__file__).resolve().parent
    examples={row["example_id"]:row for row in json.loads((root/"EXAMPLES.json").read_bytes())}
    with (root/"judgments.tsv").open(encoding="utf-8-sig",newline="") as source:
        rows=list(csv.DictReader(source,delimiter="\t"))
    assert len(rows)==len(examples) and {x["example_id"] for x in rows}==set(examples)
    assert all(x["verdict"] in ("0","1") for x in rows),"Complete all verdicts before evaluation"
    strata=defaultdict(list)
    for row in rows:
        example=examples[row["example_id"]]
        obs=(example["trajectory_id"],int(row["verdict"]))
        strata[example["group"]].append(obs)
        strata[example["mechanism"]].append(obs)
    print(json.dumps({n:estimate(x) for n,x in strata.items()},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
