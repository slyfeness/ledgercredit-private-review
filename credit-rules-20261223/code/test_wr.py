import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import numpy as np

from credit_facts import norm,tn,queries_of,trajectory,assign_peers,lines,read,save,write_lines
from winrate_credit import FROZEN_SEED, fit, credits, apply_interaction_rule
from credit_runtime import score_winrate, metrics, apply, expected_questions

ROOT=Path.cwd()
BASE=Path(os.environ["BASE_RUN"])
SEED=ROOT/FROZEN_SEED
GOLD={
    "U":[-.8369,-5.3603,1.1927,1.0965,1.5813],
    "Q":[-.6631,-4.8942,1.1667,.7915,1.4930,-.4042,-.6341,-2.2845,-.7162,2.1750],
    "V":[-.3526,-4.3433,.7984,.8540,1.4397,.7843],
}

def examples():
    assert norm("Ａ–an THE; cat!")=="cat" and tn("A Cat (the animal)")=="cat"
    assert queries_of({"tool_calls":[{"function":{"arguments":'{"query_list":["A","B"]}'}},
                                     {"function":{"arguments":"{"}}]})==["A","B"]
    # The printed example provides V1=32%, consistent with z=log(0.6).
    e=[0,1/3,1/3,2/3,2/3,2/3,2/3]
    a=[0,0,0,1,1,1,1]
    b=[0,0,0,0,0,1,1]
    kinds=("new","repeat","new","repeat","similar","repeat","spoken_submit")
    example=dict(Y=1,z=math.log(.6),rid="section8.1",rounds=[
        dict(t=i+1,tau=i/20,a=a[i],b=b[i],e=e[i],kind=kinds[i],n=1) for i in range(7)])
    output,_=credits([example],{k:np.array(v) for k,v in GOLD.items()})
    measured=[100*r["c"] for r in output[0]["rounds"]]
    published=[17.4,-8.3,28.9,-9.4,14.3,-11.4,28.5]
    assert max(abs(x-y) for x,y in zip(measured,published))<=.1
    assert apply_interaction_rule("early_submit",0,.2,.01,-.15,-.07)==(-.2,-.2,-.2)
    assert apply_interaction_rule("early_submit",1,.2,.01,.8,.7)==(.01,.8,.7)
    assert apply_interaction_rule("repeat",1,.2,-.04,.2,.9)==(-.04,.2,-.04)
    rounded=[round(r["c"]*5.94,2) for r in output[0]["rounds"]]
    assert rounded==[1.03,-.49,1.72,-.56,.85,-.68,1.70]
    return measured

def coefficients():
    seed=read(SEED)
    result=fit(seed)
    errors={k:max(abs(result[k]-v)) for k,v in GOLD.items()}
    summary=dict(errors=errors,coefficients={k:v.tolist() for k,v in result.items()},
                 stages=sum(len(x["rounds"]) for x in seed),n=len(seed))
    save(ROOT/"seed-fit-check.json",summary)
    print("Seed fit comparison",json.dumps(summary),flush=True)
    return summary

def replay():
    root=ROOT/"replay"
    snapshots=sorted(root.glob("facts-*.json"),key=lambda p:int(p.stem.split("-")[-1]))
    for p in snapshots:
        stored=read(p)
        step=stored["step"]
        rows=stored["rows"]
        assert len(rows)==128 and {r["qid"] for r in rows}==expected_questions(BASE,step)
        groups={}
        for row in rows:
            groups.setdefault(row["uid"],[]).append(row["Y"])
        baselines={}
        for key,y in groups.items():
            assert len(y)==8
            mean=statistics.mean(y)
            sd=statistics.stdev(y)
            baselines[key]=(mean,sd)
        a=[(r["Y"]-baselines[r["uid"]][0])/(baselines[r["uid"]][1]+1e-6) for r in rows]
        results,rho,details=score_winrate(rows,a,step,root,SEED)
        write_lines(root/f"credits-{step}.jsonl",results)
        save(root/f"fit-{step}.json",details)
        record=metrics(results,rho,0.,step,"winrate")
        before=statistics.mean(x*x for x in a)
        after=statistics.mean(sum(s["n"]*s["A"]**2 for s in r["rounds"])/sum(s["n"] for s in r["rounds"]) for r in results)
        assert abs(math.sqrt(before)-math.sqrt(after))<=1e-5
        save(root/f"metrics-{step}.json",record)
    return len(snapshots)

def actual_entry(step,tokenizer=None):
    import torch
    from verl import DataProto
    from verl.trainer.ppo.ray_trainer import compute_advantage
    from verl.trainer.ppo.core_algos import AdvantageEstimator
    checkpoint=torch.load(BASE/f"checkB-{step}.pt",map_location="cpu",weights_only=False)
    raw={r["stats"]["request"]:r for r in lines(BASE/f"train{step}.jsonl")}
    catalog=read(ROOT/"data/catalog.json")
    archive=checkpoint["audit"]
    assert len(archive)==len(raw)==128
    rids=[r["request_id"] for r in archive]
    assert set(rids)==set(raw)
    extras=[{"index":raw[rid]["stats"]["qid"]} for rid in rids]
    rewards=[{"ground_truth":{"target":catalog[e["index"]]["reference"]}} for e in extras]
    meta=dict(uid=np.array(checkpoint["uid"],dtype=object),messages=np.array([{"messages":raw[rid]["messages"]} for rid in rids],dtype=object),
              sampled_rollout_audit=np.array(archive,dtype=object),extra_info=np.array(extras,dtype=object),
              reward_model=np.array(rewards,dtype=object))
    data={key:checkpoint[key] for key in ("response_mask","responses","token_level_scores")}
    data["token_level_rewards"]=data["token_level_scores"].clone()
    batch=DataProto.from_dict(tensors=data,non_tensors=meta)
    batch=compute_advantage(batch,AdvantageEstimator.GRPO,num_repeat=8,norm_adv_by_std_in_grpo=True)
    torch.testing.assert_close(batch.batch["advantages"],checkpoint["advantages"],atol=0,rtol=0)
    result=apply(batch,step,tokenizer)
    assert not torch.equal(batch.batch["advantages"],checkpoint["advantages"])
    assert result["grpo_rms"]>0
    return result

if __name__=="__main__":
    computation=coefficients()
    sample=examples()
    total=replay()
    os.environ["CREDIT_RULE"]="winrate"
    os.environ["GRPO_COMPARE_RUN"]=str(BASE)
    os.environ["GO2_CASE"]=str(ROOT/"tmp"/"integration-buffer13")
    Path(os.environ["GO2_CASE"]).mkdir(exist_ok=True)
    confirmed=[actual_entry(step) for step in (1,2)]
    result=dict(seed=computation,seven_round_percentage_points=sample,replayed_steps=total,real_batched_entry=confirmed)
    save(ROOT/"A_CPU.json",result)
    print("A_RESULTS",json.dumps(result),flush=True)
    if max(computation["errors"].values())>.001:
        print("FIT_TARGET_MISMATCH",flush=True)
        raise SystemExit(2)
