import math
from pathlib import Path
from collections import defaultdict
from statistics import mean,stdev
import time
from credit_facts import read,save
from credit_runtime import score_winrate,record

def replay(root):
    start=time.monotonic()
    count=0
    for step in range(1,80):
        before=time.monotonic()
        stored=read(root/f"facts-{step}.json")
        assert stored["step"]==step
        rows=stored["rows"]
        groups=defaultdict(list)
        for r in rows: groups[r["uid"]].append(r["reward"])
        assert len(groups)==16 and all(len(g)==8 for g in groups.values())
        params={uid:(mean(g),stdev(g)) for uid,g in groups.items()}
        baseline=[(r["reward"]-params[r["uid"]][0])/(params[r["uid"]][1]+1e-6) for r in rows]
        results,fit=score_winrate(rows,baseline,step,root)
        record(root,results,fit,time.monotonic()-before)
        count+=sum(len(r["rounds"]) for r in rows)
        print(step,fit["fit_trajectories"],fit["rho"],fit["fit_fallback"],flush=True)
    save(root/"REPLAY_DONE",dict(steps=79,trajectories=79*128,rounds=count,seconds=time.monotonic()-start))

if __name__=="__main__":
    root=Path(__file__).resolve().parent/"replay"
    assert not (root/"REPLAY_DONE").exists()
    replay(root)
