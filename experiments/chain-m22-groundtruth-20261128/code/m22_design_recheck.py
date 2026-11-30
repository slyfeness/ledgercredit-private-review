"""Compare M2.2 with M2.1.1 against the optional design-set judgments TSV."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from pathlib import Path

from m22_runner import DESIGN
from replay_v212 import rows
from run_v201 import save


def load_roles(folders):
    indexed={}
    for group in DESIGN:
        for path in (folders/group/"V1/results").glob("*/*/*.jsonl"):
            for row in rows(path):
                key=(path.parent.parent.name,path.parent.name,path.stem,row["step"])
                assert key not in indexed,key
                indexed[key]=set(row["mechanisms"])
    return indexed


def field(row,*names,default=None):
    for name in names:
        if row.get(name):
            return row[name].strip()
    return default


def recheck(judgments,before,after,output):
    if not judgments.is_file():
        return None
    a,b=load_roles(before),load_roles(after)
    assert a.keys()==b.keys()
    stats=defaultdict(Counter)
    items=[]
    with judgments.open(encoding="utf-8-sig",newline="") as source:
        for row in csv.DictReader(source,delimiter="\t"):
            traj=field(row,"trajectory_id","trajectory","qid","轨迹")
            step=int(field(row,"step","stage","stage_id","步").lower().removeprefix("s"))
            pass_=field(row,"pass","pass_","遍",default="a")
            group=field(row,"dataset","group","组")
            mech=field(row,"mechanism","label","机制")
            verdict=field(row,"verdict","judgment","correct","人工").casefold()
            decisions={"1":True,"true":True,"yes":True,"正确":True,"是":True,
                       "0":False,"false":False,"no":False,"误报":False,"错误":False,"否":False}
            assert verdict in decisions and mech
            ident=[k for k in a if k[1:]==(traj,pass_,step) and (not group or k[0]==group)]
            assert len(ident)==1,ident
            key=ident[0]
            truth=decisions[verdict]
            old,new=(mech in db[key] for db in (a,b))
            branch=stats[mech]
            branch.update(verified=int(truth),false_positive=int(not truth),
                          kept_correct=int(truth and new),removed_false_positive=int(not truth and not new),
                          baseline_flagged=int(old),m22_flagged=int(new))
            items.append(dict(group=key[0],trajectory=traj,pass_=pass_,step=step,mechanism=mech,
                              judgment=truth,baseline_flagged=old,m22_flagged=new))
    assert len(items)==271,len(items)
    return save(output,dict(reference_only=True,count=len(items),mechanisms=dict(stats),items=items))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for name in ("judgments","baseline","results","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    recheck(a.judgments,a.baseline,a.results,a.output)
