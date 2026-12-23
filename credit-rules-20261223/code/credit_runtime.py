"""Attach credit rules at the boundary between GRPO advantage and policy update."""
import collections
from functools import lru_cache
import hashlib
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

def batch_facts(batch,catalog):
    data=batch.batch
    meta=batch.non_tensor_batch
    labels=data["token_level_scores"].double().sum(-1).tolist()
    if not data["token_level_scores"].equal(data["token_level_rewards"]):
        raise ValueError("Token scores differ from the GRPO outcome rewards")
    from train_audit import candidate_answer
    out=[]
    for i,(extra,audit) in enumerate(zip(meta["extra_info"],meta["sampled_rollout_audit"],strict=True)):
        qid=str(extra["index"])
        messages=meta["messages"][i]["messages"]
        true_reference=list(meta["reward_model"][i]["ground_truth"]["target"])
        if true_reference!=catalog[qid]["reference"]:
            raise ValueError((qid,"training reference differs from catalog"))
        out.append(trajectory(qid=qid,uid=str(meta["uid"][i]),rid=audit["request_id"],reward=labels[i],
                              submitted=bool(candidate_answer(messages[-1])),messages=messages,
                              spans=audit["rounds"],catalog=catalog))
    return assign_peers(out)

def check_token_credit(batch,items,mode,rms_reference=None):
    import torch
    data=batch.batch
    mask=data["response_mask"].bool()
    for key in ("advantages","returns"):
        assert data[key].shape==mask.shape and torch.isfinite(data[key]).all(),key
        assert not torch.count_nonzero(data[key][~mask]),key
    assert torch.equal(data["advantages"], data["returns"])
    if mode=="winrate" or (mode=="v4" and os.getenv("V4_SCALE","raw")=="grpo"):
        mask_rms = sum(float(row.double().square().sum())/int(m.sum()) for row,m in zip(data["advantages"],mask,strict=True))/len(items)
        assert math.isclose(math.sqrt(mask_rms),rms_reference,abs_tol=1e-5,rel_tol=1e-5)
    if mode=="winrate":
        for i,row in enumerate(items):
            assert len(row["rounds"])==sum(m["role"]=="assistant" for m in batch.non_tensor_batch["messages"][i]["messages"])
            for stage in row["rounds"]:
                start,n=stage["offset"],stage["n"]
                v=data["advantages"][i,start:start+n]
                assert len(v)==n and bool((v==v[0]).all())
                assert math.isclose(float(v[0]),stage["A"],rel_tol=1e-6,abs_tol=1e-7)

    else:
        for i,row in enumerate(items):
            assert len(row["rounds"])==sum(m["role"]=="assistant" for m in batch.non_tensor_batch["messages"][i]["messages"])
            assigned=torch.zeros_like(mask[i])
            for stage in row["rounds"]:
                for part in stage["segments"]:
                    start,n=part["start"],part["n"]
                    view=data["advantages"][i,start:start+n]
                    assert not assigned[start:start+n].any() and bool(mask[i,start:start+n].all())
                    assigned[start:start+n]=True
                    assert len(view)==n and bool((view==view[0]).all()) and math.isclose(
                        float(view[0]),part["A"],rel_tol=1e-6,abs_tol=1e-7)
            assert not torch.count_nonzero(data["advantages"][i][~assigned])

def writeback(batch,items,rule):
    import torch
    data=batch.batch
    original=data["advantages"]
    mask=data["response_mask"].bool()
    rewritten=torch.zeros_like(original)
    if len(items)!=mask.shape[0]:
        raise ValueError("Credit row count mismatch")
    for i,row in enumerate(items):
        observed=torch.zeros_like(mask[i])
        for stage in row["rounds"]:
            start=stage["offset"]
            n=stage["n"]
            if start is None or start<0 or start+n>mask.shape[1] or observed[start:start+n].any():
                raise ValueError((row["rid"],stage["t"],"bad or overlapping span"))
            observed[start:start+n]=True
            if rule=="winrate":
                rewritten[i,start:start+n]=stage["A"]
            else:
                for p in stage["segments"]:
                    ix,npart=p["start"],p["n"]
                    assert start<=ix<=ix+npart<=start+n
                    rewritten[i,ix:ix+npart]=p["A"]
        if not torch.equal(observed,mask[i]):
            raise ValueError((row["rid"],"saved generation spans disagree with the optimizer mask"))
    data["advantages"]=rewritten
    data["returns"]=rewritten.clone()

def metrics(items,rho,elapsed,step,rule):
    n=len(items)
    kinds=collections.Counter(s["kind"] for r in items for s in r["rounds"])
    early=[r for r in items if r["rounds"][-1]["kind"]=="early_submit"]
    return dict(step=step,rule=rule,n=n,accuracy=sum(r["Y"]>0 for r in items)/n,
                reward_mean=sum(r["Y"] for r in items)/n,unsubmitted=sum(not r["submitted"] for r in items)/n,
                early_guess=sum(len(r["rounds"])<=10 for r in early)/n,
                guessed_total=len(early),repeat_avg=kinds["repeat"]/n,kind_counts=kinds,
                generated_tokens=sum(s["n"] for r in items for s in r["rounds"]),
                mean_rounds=sum(len(r["rounds"]) for r in items)/n,
                correct_without_return=sum(r["Y"]>0 and not any(s["answer_in_tools"] for s in r["rounds"]) for r in items),
                rho=rho,seconds=elapsed)

def remember_facts(root,step,items):
    save(root/f"facts-{step}.json",dict(step=step,rows=items))

def score_winrate(items,baseline,step,root,seed,resume=None):
    train,sources=winrate_credit.history(step,seed,root,resume,
                                        int(os.getenv("WR_BUFFER_STEPS",str(winrate_credit.DEFAULT_BUFFER_STEPS))))
    models=winrate_credit.fit(train)
    results,nll=winrate_credit.credits(items,models)
    factor=winrate_credit.scale(results,baseline)
    details=dict(step=step,fit_steps=[x["step"] for x in sources],sources=sources,
                 fit_trajectories=len(train),buffer_steps=int(os.getenv("WR_BUFFER_STEPS",str(winrate_credit.DEFAULT_BUFFER_STEPS))),
                 fit_rows=sum(len(r["rounds"]) for r in train),
                 coefficients={k:v.tolist() for k,v in models.items()},current_mean_nll=nll)
    return results,factor,details

def apply(batch,step,tokenizer,timing=None):
    rule=os.getenv("CREDIT_RULE","grpo")
    if rule=="grpo":
        return None
    if rule not in ("winrate","v4"):
        raise ValueError("Unknown CREDIT_RULE "+rule)
    import torch
    from train_audit import check_advantage
    before=time.perf_counter()
    root=Path(os.environ["GO2_CASE"])
    project=Path(__file__).resolve().parent
    data=batch.batch
    check_advantage(data,batch.non_tensor_batch["uid"].tolist())
    catalog=load_catalog(str(project/"data"/"catalog.json"))
    items=batch_facts(batch,catalog)
    qids={r["qid"] for r in items}
    reference=expected_questions(Path(os.environ["GRPO_COMPARE_RUN"]),step)
    if len(items)!=128 or len(reference)!=16 or qids!=reference:
        raise ValueError({"step":step,"missing":sorted(reference-qids),"unexpected":sorted(qids-reference)})
    mask=data["response_mask"].bool()
    baseline=[float(row[m][0]) for row,m in zip(data["advantages"],mask,strict=True)]
    rms=math.sqrt(sum(a*a for a in baseline)/len(baseline))
    remember_facts(root,step,items)
    if rule=="winrate":
        checkpoint=os.getenv("RESUME_CHECKPOINT")
        resume=Path(checkpoint).resolve().parent if checkpoint else None
        results,rho,fit=score_winrate(items,baseline,step,root,project/winrate_credit.FROZEN_SEED,resume)
    else:
        from v4_credit import online
        results,rho,fit=online(batch,items,baseline,tokenizer,step,catalog)
    writeback(batch,results,rule)
    check_token_credit(batch,results,rule,rms)
    seconds=time.perf_counter()-before
    write_lines(root/f"credits-{step}.jsonl",results)
    save(root/f"fit-{step}.json",fit)
    with (root/"credit_metrics.jsonl").open("a") as stream:
        import json
        stream.write(json.dumps(metrics(results,rho,seconds,step,rule),ensure_ascii=False,allow_nan=False)+"\n")
    if timing is not None:
        timing["credit"]=time.perf_counter()-before
    return {"step":step,"rule":rule,"grpo_rms":rms,"rho":rho,"credit_seconds":seconds}
