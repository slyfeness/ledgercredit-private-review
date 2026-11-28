"""Count retention and remaining false positives against the sealed design judgments."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re

from m22_audit import GROUPS
from m2_run import path_for
from replay_v212 import rows
from run_v201 import save

HEADER=re.compile(r"^## (.+)-(\d+) \| (old50|prior60|dev50_new)/([^/]+)/([^ ]+) s(\d+) \|",re.M)
METRIC_GROUP={m:g for g,values in GROUPS.items() for m in values}


def read_cases(audit):
    locations={}
    for mechanism in METRIC_GROUP:
        for name,id_,batch,group,trajectory,step in HEADER.findall(
                (audit/(mechanism+".md")).read_text(encoding="utf-8-sig")):
            key=(name,int(id_))
            assert name==mechanism and key not in locations,key
            locations[key]=(batch,group,trajectory,int(step))
    with (audit/"judgments.tsv").open(encoding="utf-8-sig",newline="") as source:
        table=list(csv.DictReader(source,delimiter="\t"))
    keys=[(x["mech"],int(x["id"])) for x in table]
    assert len(keys)==len(set(keys))==len(locations)==271 and set(keys)==set(locations)
    return [(x,locations[key]) for x,key in zip(table,keys,strict=True)]


def evaluate(audit,work):
    stats=defaultdict(Counter)
    grouped=defaultdict(Counter)
    rows_by_scope={}
    details=[]
    for card,(batch,g,t,step) in read_cases(audit):
        label=card["mech"]
        truth=card["verdict"].strip()
        assert truth in ("对","错","存疑"),truth
        key=(batch,g,t)
        if key not in rows_by_scope:
            rows_by_scope[key]={x["step"]:x for x in rows(path_for(work/batch,(g,t,"a")))}
        record=rows_by_scope[key][step]
        kept=label in record["mechanisms"]
        field={"对":"correct","错":"incorrect","存疑":"uncertain"}[truth]
        for stat in (stats[label],grouped[METRIC_GROUP[label]]):
            stat[field]+=1
            stat[field+"_still_triggered"]+=int(kept)
        if (truth=="错" and kept) or (truth=="对" and not kept) or truth=="存疑":
            details.append(dict(mechanism=label,card=card["id"],batch=batch,dataset=g,trajectory=t,step=step,
                                judgment=truth,still_triggered=kept))
    def summarize(all_counts):
        for v in all_counts.values():
            v["retention_correct"]=v["correct_still_triggered"]/v["correct"] if v["correct"] else None
            v["false_positive_removal"]=1-v["incorrect_still_triggered"]/v["incorrect"] if v["incorrect"] else None
        return dict(all_counts)
    return dict(reference_only=True,items=271,mechanisms=summarize(stats),groups=summarize(grouped),details=details)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for name in ("audit","work","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    save(a.output,evaluate(a.audit,a.work))
