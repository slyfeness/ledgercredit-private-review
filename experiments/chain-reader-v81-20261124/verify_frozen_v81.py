"""Regression checks tied to the frozen v8 receipts and v7 STATE."""
from pathlib import Path
import sys
from run_v81 import rows, load, put_json
from mechanisms_v81 import classify


def confirm(root, v8):
    checks={}
    for q,t in (("528",8),("231",11),("231",14)):
        tid=q+"__rep1"
        chain=load(root/"COMPACT"/tid/"R1.json")
        stage=chain["stages"][t-1]
        old=rows(v8/"READER"/tid/"R1a.jsonl")[t-1]
        assert old["stage"]==stage["stage"]==t and old["result"] is not None
        t_star=next(r["R1a"]["t_star"] for r in rows(v8/"MECH_V8.jsonl") if r["query_id"]==q)
        result=classify(stage,old["result"]["subgoals"],t_star)
        if q=="528":
            assert result!="同一缺口重试"
        else:
            assert stage["new_docs"]==0 and result!="有进展"
        checks[f"{q}:{t}"]={"category":result,"new_docs":stage["new_docs"]}
    beliefs=rows(root/"BELIEF_OLD.internal.jsonl")
    r1=next(r for r in beliefs if r["query_id"]=="170" and r["run"]=="R1")
    assert r1["t_belief"]==5
    checks["170:belief:R1"]={"step":r1["t_belief"]}
    put_json(root/"FROZEN_REGRESSION.json",checks)
    print(checks)


if __name__=="__main__":
    confirm(Path.cwd(),Path(sys.argv[1]))
