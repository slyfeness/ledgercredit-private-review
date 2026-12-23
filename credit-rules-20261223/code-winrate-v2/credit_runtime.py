"""Attach credit rules at the boundary between GRPO advantage and policy update."""
import collections
from functools import lru_cache
import json
import numpy as np
import math
import os
from pathlib import Path
import time

from credit_facts import assign_peers, lines, read, save, trajectory, write_lines
import winrate_credit

@lru_cache(maxsize=1)
def load_catalog(path):
    return read(path)

def expected_questions(base,step):
    if step>40:
        base=Path(os.environ["GRPO_CONTINUATION"])
    reports=lines(base/"groups.jsonl")
    found=[row for row in reports if row["step"]==step and not row["validation"]]
    if len(found)!=1:
        raise ValueError((step,"could not find exactly one GRPO question batch",len(found)))
    return {group["qid"] for group in found[0]["groups"]}


def previous_fit(root,step):
    prior=read(winrate_credit.prior_path(root,step-1,"fit-{}.json"))
    if prior["step"]!=step-1 or prior["rule"]!="winrate2":
        raise ValueError("Prior fit belongs to a different step or rule")
    return prior

def score_winrate(items,baseline,step,root,seed=winrate_credit.FROZEN_SEED):
    train,sources=winrate_credit.history(step,seed,root)
    fallback=None
    prior=previous_fit(root,step) if step>1 else None
    try:
        with np.errstate(invalid="raise",divide="raise",over="raise"):
            models=winrate_credit.fit(train)
    except (ValueError,np.linalg.LinAlgError,FloatingPointError) as exc:
        if prior is None: raise
        models={k:np.asarray(v,dtype=np.float64) for k,v in prior["coefficients"].items()}
        fallback=str(exc)
        with (root/"ALERT").open("a") as f:
            print(f"WR2 step={step} reusing both models from step={step-1}: {exc}",file=f)
    results,nll=winrate_credit.credits(items,models)
    scales=winrate_credit.scale(results,baseline,prior["rho"] if prior else 3.8)
    details=dict(step=step,rule="winrate2",fit_steps=[s["step"] for s in sources],sources=sources,
                 buffer_steps=13,fit_trajectories=len(train),fit_rows=sum(len(r["rounds"]) for r in train),
                 coefficients={k:v.tolist() for k,v in models.items()},current_mean_nll=nll,
                 fit_fallback=fallback,**scales)
    return results,details

def metrics(items,fit,elapsed):
    n=len(items)
    rounds=[t for r in items for t in r["rounds"]]
    parts=[(count,p,r["N"]) for r in items for t in r["rounds"] for _,count,p in winrate_credit.parts(t)]
    special=[p for t in rounds for p in t["wasted_queries"]]
    early=[r for r in items if r["submitted"] and not r["rounds"][-1]["a"]]
    tokens=sum(r["N"] for r in items)
    waste=sum(t["waste"] for t in rounds)
    pos=math.fsum(count*p["A"]/N for count,p,N in parts if p["A"]>0)
    neg=-math.fsum(count*p["A"]/N for count,p,N in parts if p["A"]<0)
    return dict(step=fit["step"],rule=fit["rule"],n=n,accuracy=sum(r["Y"] for r in items)/n,
        reward_mean=sum(r["reward"] for r in items)/n,unsubmitted=sum(not r["submitted"] for r in items)/n,
        early_guess=sum(len(r["rounds"])<=10 for r in early)/n,guessed_total=len(early),
        correct_without_return=sum(r["Y"] and not r["rounds"][-1]["a"] for r in items),
        rounds=len(rounds),mean_rounds=len(rounds)/n,generated_tokens=tokens,
        wasted_rounds=waste,wasted_round_rate=waste/len(rounds),wasted_queries=len(special),
        wasted_query_tokens=sum(p["n"] for p in special),wasted_token_rate=sum(p["n"] for p in special)/tokens,
        unlocated_queries=sum(t["unlocated"] for t in rounds),
        wrong_submit_positive=sum(r["submitted"] and not r["Y"] and r["rounds"][-1]["A"]>0 for r in items),
        waste_positive=sum(t["waste"] and t["A"]>0 for t in rounds),
        query_positive=sum(p["A"]>0 for p in special),
        progress_negative=sum(t["progress"] and t["A"]<0 for t in rounds),
        negative_positive_ratio=neg/pos if pos else None,positive_mass=pos,negative_mass=neg,
        clipped_fraction=sum(count for count,p,N in parts if p["A_pre"]!=p["A"])/tokens,
        clipped_round_fraction=sum(t["A_pre"]!=t["A"] for t in rounds)/len(rounds),
        context_limit=sum(r["context_limit"] for r in items),
        queries_per_round=sum(t["queries"] for t in rounds)/len(rounds),
        query_histogram=collections.Counter(t["queries"] for t in rounds),
        bad_arguments=sum(t["bad_argument"] for t in rounds),http422=sum(t["http422"] for t in rounds),
        service_faults=sum(t["service_fault"] for t in rounds),seconds=elapsed,
        **{k:fit[k] for k in ("coefficients","pre_rms","post_rms","grpo_rms","rho","rho_fallback","fit_fallback")})

def record(root,items,fit,elapsed):
    step=fit["step"]
    write_lines(root/f"credits-{step}.jsonl",items)
    save(root/f"fit-{step}.json",fit)
    with (root/"credit_metrics.jsonl").open("a") as f:
        print(json.dumps(metrics(items,fit,elapsed),allow_nan=False),file=f)

def batch_facts(batch,catalog,tokenizer,stops):
    from train_audit import candidate_answer
    data=batch.batch
    meta=batch.non_tensor_batch
    if not data["token_level_scores"].equal(data["token_level_rewards"]):
        raise ValueError("Token scores differ from GRPO outcome rewards")
    labels=data["token_level_scores"].double().sum(-1).tolist()
    prompts=data["attention_mask"][:,:data["prompts"].shape[1]].sum(-1).tolist()
    out=[]
    for i,(extra,audit) in enumerate(zip(meta["extra_info"],meta["sampled_rollout_audit"],strict=True)):
        qid=str(extra["index"])
        rid=str(audit["request_id"])
        messages=meta["messages"][i]["messages"]
        if list(meta["reward_model"][i]["ground_truth"]["target"])!=catalog[qid]["reference"]:
            raise ValueError((qid,"reference mismatch"))
        submitted=bool(candidate_answer(messages[-1]))
        if stops:
            st=stops[rid]
            if (st["qid"],st["submitted"],st["reward"])!=(qid,submitted,labels[i]):
                raise ValueError((rid,"different judge record"))
        spans=audit["rounds"]
        end=spans[-1]["offset"]+spans[-1]["sampled"]
        out.append(trajectory(qid=qid,uid=str(meta["uid"][i]),rid=rid,reward=labels[i],
                   submitted=submitted,messages=messages,spans=spans,catalog=catalog,
                   prompt_len=int(prompts[i]),response_ids=data["responses"][i,:end].tolist(),
                   decoder=tokenizer,context_limit=(stops[rid]["context_limit"] if stops else
                                                   int(data["attention_mask"][i].sum())>=65536)))
    return assign_peers(out)

def writeback(batch,items,fit):
    import torch
    data=batch.batch
    mask=data["response_mask"].bool()
    new=torch.zeros_like(data["advantages"])
    if len(items)!=mask.shape[0]:
        raise ValueError("Credit row count mismatch")
    for i,row in enumerate(items):
        observed=torch.zeros_like(mask[i])
        for t in row["rounds"]:
            for start,n,p in winrate_credit.parts(t):
                span=slice(start,start+n)
                if start<0 or start+n>new.shape[1] or observed[span].any():
                    raise ValueError((row["rid"],t["t"],"bad span"))
                observed[span]=True
                new[i,span]=p["A"]
        if not observed.equal(mask[i]) or int(observed.sum())!=row["N"]:
            raise ValueError((row["rid"],"sampled spans disagree with response mask"))
    data["advantages"]=new
    data["returns"]=new.clone()
    if not data["returns"].equal(new) or not torch.isfinite(new).all() or torch.count_nonzero(new[~mask]):
        raise ValueError("Invalid token writeback")
    actual=math.sqrt(float((new.double().square().sum(-1)/mask.sum(-1)).mean()))
    if abs(actual-fit["post_rms"])>1e-5 or actual>fit["pre_rms"]+1e-5:
        raise ValueError(("Post-write RMS mismatch",actual,fit["post_rms"]))

def apply(batch,step,tokenizer,timing=None):
    from train_audit import check_advantage
    if os.environ["CREDIT_RULE"]!="winrate2" or int(os.environ.get("WR_BUFFER_STEPS","13"))!=13:
        raise ValueError("WR2 launch settings mismatch")
    before=time.perf_counter()
    root=Path(os.environ["GO2_CASE"]).resolve()
    checkpoint=os.getenv("RESUME_CHECKPOINT")
    if checkpoint and (root/"RESUMED_FROM").read_text().strip()!=checkpoint:
        raise ValueError("Resume record mismatch")
    data=batch.batch
    check_advantage(data,batch.non_tensor_batch["uid"].tolist())
    catalog=load_catalog(str(Path(__file__).resolve().parent/"data/catalog.json"))
    stops={}
    if (root/"trajectories.jsonl").exists():
        with (root/"trajectories.jsonl").open() as f:
            stops={x["request"]:x for x in map(json.loads,f) if not x["validation"] and x["step"]==step}
        if len(stops)!=128: raise ValueError("Missing outcome rows")
    items=batch_facts(batch,catalog,tokenizer,stops)
    qids={r["qid"] for r in items}
    reference=expected_questions(Path(os.environ["GRPO_COMPARE_RUN"]),step)
    if len(items)!=128 or len(reference)!=16 or qids!=reference:
        raise ValueError({"step":step,"missing":sorted(reference-qids),"unexpected":sorted(qids-reference)})
    baseline=[float(row[m][0]) for row,m in zip(data["advantages"],data["response_mask"].bool(),strict=True)]
    save(root/f"facts-{step}.json",dict(step=step,rows=items))
    results,fit=score_winrate(items,baseline,step,root)
    writeback(batch,results,fit)
    record(root,results,fit,time.perf_counter()-before)
    if timing is not None:
        timing["credit"]=time.perf_counter()-before
    return dict(step=step,rule="winrate2",grpo_rms=fit["grpo_rms"],rho=fit["rho"],
                credit_seconds=time.perf_counter()-before)
