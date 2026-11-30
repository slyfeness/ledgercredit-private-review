"""Compare locked manual TSV mechanism labels with the separately sealed output."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

GROUPS={
    "走错路组":("自加限定","沿限定走","知错不改","坚持无据候选"),
    "排除组":("无效排除",),"遗漏组":("放过线索",),
    "原地打转组":("原地打转","重复核实"),"有进展组":("有进展","改正"),
}
DETAIL=("知错不改","坚持无据候选","沿限定走")


def score(labels,sealed):
    with labels.open(encoding="utf-8-sig",newline="") as handle:
        truth=list(csv.DictReader(handle,delimiter="\t"))
    keys=[(r["trajectory"],int(r["step"]),r["mechanism"].strip()) for r in truth]
    assert len(keys)==len(set(keys)) and all(k[2] for k in keys)
    by={alias:{r["step"]:r for r in v["steps"]} for alias,v in sealed.items()}
    evaluated={}
    lookup={m:g for g,x in GROUPS.items() for m in x}|{"该交没交":"该交没交"}
    for route in "AB":
        counts=Counter()
        hits=Counter()
        evaluated[route]={}
        for tid,step,m in keys:
            assert m in lookup
            for tag in (m,lookup[m]):
                counts[tag]+=1
                hits[tag]+=m in by[tid][step][route]["mechanisms"]
        for m in (*GROUPS,*DETAIL,"该交没交"):
            rate=hits[m]/counts[m] if counts[m] else None
            evaluated[route][m]=dict(correct=hits[m],labeled=counts[m],recall=rate,
                                     meets_target=None if rate is None else rate>=.5)
    return evaluated


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("labels",type=Path,help="TSV columns trajectory, step, mechanism. Use recall_01-style identifiers.")
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    raw=(root/"M222_OUTPUTS_10.sealed.json").read_bytes()
    assert sha256(raw).hexdigest()==(root/"M222_OUTPUTS_10.sha256").read_text().split()[0]
    print(json.dumps(score(a.labels,json.loads(raw)),ensure_ascii=False,indent=2))
