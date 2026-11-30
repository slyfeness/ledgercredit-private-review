"""Measure per-mechanism precision with a trajectory-cluster bootstrap."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import random


def target(mechanism):
    if mechanism == "该交没交":
        return None
    return {"原地打转":.85,"有进展":.75}.get(mechanism,.70)


def score(examples, judgments, *, repeats=2000, seed=20261129, mechanisms=()):
    lookup = {(x["mechanism"],x["id"]):x for x in examples}
    expected = [(x["mech"],x["id"]) for x in judgments]
    assert len(expected) == len(set(expected)) == len(lookup) and set(expected) == lookup.keys()
    clusters = defaultdict(lambda:defaultdict(list))
    unsure = defaultdict(int)
    for row, ident in zip(judgments,expected,strict=True):
        value=row["verdict"].strip()
        assert value in {"1","0","对","错","存疑"}, ident
        card=lookup[ident]
        if value == "存疑":
            unsure[ident[0]]+=1
            continue
        cluster=(card["batch"],card["group"],card["trajectory_id"])
        clusters[ident[0]][cluster].append(value in {"1","对"})
    rng=random.Random(seed)
    result={}
    for mech in sorted(set(mechanisms) | {key[0] for key in lookup}):
        items = [clusters[mech][key] for key in sorted(clusters[mech])]
        size=sum(map(len,items))
        precision=sum(map(sum,items))/size if size else None
        distribution=[]
        for _ in range(repeats if items else 0):
            sampled=rng.choices(items,k=len(items))
            distribution.append(sum(map(sum,sampled))/sum(map(len,sampled)))
        distribution.sort()
        ci=[distribution[int(.025*repeats)],distribution[int(.975*repeats)-1]] if distribution else None
        limit=target(mech)
        result[mech]=dict(n=size,uncertain=unsure[mech],clusters=len(items),precision=precision,
            ci95=ci,threshold=limit,meets_target=precision>=limit if precision is not None and limit is not None else None)
    return result


if __name__ == "__main__":
    root=Path(__file__).resolve().parent
    examples=json.loads((root/"EXAMPLES.json").read_bytes())
    mechanisms=json.loads((root/"SAMPLE_COUNTS.json").read_bytes())
    with (root/"judgments.tsv").open(encoding="utf-8-sig",newline="") as handle:
        result=score(examples,list(csv.DictReader(handle,delimiter="\t")),mechanisms=mechanisms)
    print(json.dumps(result,ensure_ascii=False,indent=2))

