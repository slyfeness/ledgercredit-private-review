"""Record completed step metrics and pre-update wiring diagnostics."""
import json
import os
import re
import time
from pathlib import Path

import torch

CAP = 10000

def jappend(name, row):
    with (Path(os.environ["GO2_CASE"])/name).open("a") as out:
        out.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+"\n")

def masked_stats(values):
    if not values.numel():
        return None
    values=values.double()
    if not values.isfinite().all():
        raise FloatingPointError("Non-finite sampled/training logprob discrepancy")
    # torch.quantile requires inputs below 2^24; sorting also avoids that limit.
    ranked=values.sort().values
    rank=(ranked.numel()-1)*.95
    low=int(rank)
    p95=ranked[low]+(ranked[min(low+1,ranked.numel()-1)]-ranked[low])*(rank-low)
    return {"mean":values.mean().item(),"p95":p95.item(),"max":values.max().item()}

def collect(batch, timings, step, metrics=None):
    data,meta=batch.batch,batch.non_tensor_batch
    mask=data["response_mask"].bool()
    if "eg_annotation" in meta:
        mask=data["eg_sampling_mask"].bool()
    if "sampled_inference_log_probs" in data.keys():
        audit=meta["sampled_rollout_audit"].tolist()
        rounds=[turn for row in audit for turn in row["rounds"]]
        same=sum(turn["matched"] for turn in rounds)
        total=sum(turn["sampled"] for turn in rounds)
        calls=len(rounds)
        maximum=sum(turn["sampled"]==CAP for turn in rounds)
        probability=data["sampled_inference_log_probs"]
        outcomes=data["token_level_scores"].sum(dim=1)
        if "answer_reward" in meta:
            outcomes=torch.as_tensor(meta["answer_reward"])
        valid=0
        for msg in meta["messages"]:
            for turn in msg["messages"]:
                if turn["role"]=="assistant":
                    answer=re.findall(r"<answer>\s*(\S.*?)</answer>",turn["content"],re.S)
                    valid+=bool(turn.get("tool_calls") or answer)
        trajectories=len(audit)
        nonzero=int((outcomes!=0).sum())
    else:
        mask_native=torch.arange(mask.shape[1],device=mask.device)[None,:]<data["native_sample_lengths"][:,None]
        if not torch.equal(mask,mask_native):
            raise ValueError("GiGPO training mask differs from native generated token spans")
        total=int(mask.sum())
        same=int(((data["native_sample_ids"]==data["responses"]) & mask).sum())
        calls=len(mask)
        maximum=int((data["native_sample_lengths"]==CAP).sum())
        probability=data["rollout_log_probs"]
        outcomes=dict(zip(meta["traj_uid"],meta["episode_rewards"]))
        valid=sum(bool(v) for v in meta["is_action_valid"])
        trajectories=len(outcomes)
        nonzero=int(sum(v!=0 for v in outcomes.values()))
    if same!=total or total!=int(mask.sum()):
        raise ValueError("Training sampled token IDs must match the engine output IDs")
    old=data["old_log_probs"]
    if probability.shape!=mask.shape or old.shape!=mask.shape:
        raise ValueError("Training/sampling logprob shapes differ")
    stats=masked_stats((probability[mask]-old[mask]).abs())
    extra={}
    if os.environ.get("GO2_MODE")=="EG-GRPO":
        gate=json.loads((Path(os.environ["GO2_CASE"])/f"delta-{step}.json").read_text())
        extra=dict(raw_logprob=stats,comparison=gate['comparison'])
        stats=gate['eg_comparison']['all']['aligned']
    jappend("metrics.jsonl",dict(step=int(step),epoch=time.time(),timings={k:float(v) for k,v in timings.items()},**extra,
        trajectories=trajectories,generated_tokens=total,mean_rounds=calls/trajectories if trajectories else None,
        mean_generated_tokens=total/trajectories if trajectories else None,call_count=calls,cap_count=maximum,
        valid_action_count=valid,nonzero_rewards=nonzero,matched_ids=same,total_ids=total,logprob=stats,
        grad_norm=float(metrics["actor/grad_norm"]) if metrics and "actor/grad_norm" in metrics else None))

    if step==1 and os.environ.get("GO2_FAST_EXPORT") in ("GiB","Three9"):
        from b_export import wait_check
        wait_check()

def wire(batch, config, timing, step, tokenizer):
    mode=os.environ["GO2_MODE"]
    if mode in ("GRPO","CW-GRPO"):
        from wire_hook import capture
        collect(batch,timing,step)
        capture(batch,config,mode,tokenizer)
        return True
    return False

def save_rollout_receipt(batch, timings, step):
    """Persist the generated prefix evidence before the actor allocates logit tensors."""
    data,meta=batch.batch,batch.non_tensor_batch
    mask=data["response_mask"].bool()
    from position_audit import verify
    position=verify(data)
    if os.environ.get("GO2_FAST_MTP")=="1" and os.environ.get("GO2_FAST_FINAL")!="1":
        from fast_mtp_snapshot import capture
        capture(data,step)
    total=int(mask.sum())
    if "sampled_rollout_audit" in meta:
        audit=meta["sampled_rollout_audit"].tolist()
        rows=[entry for item in audit for entry in item["rounds"]]
        sampled=sum(entry["sampled"] for entry in rows)
        matched=sum(entry["matched"] for entry in rows)
        cap=sum(entry["sampled"]==CAP for entry in rows)
        trajectories=len(audit)
        calls=len(rows)
    else:
        native=data["native_sample_lengths"]
        generated=torch.arange(mask.shape[1],device=mask.device)[None,:]<native[:,None]
        if not torch.equal(generated,mask):
            raise ValueError("GiGPO training mask differs from native generated token spans")
        sampled=int(native.sum())
        matched=int(((data["native_sample_ids"]==data["responses"]) & mask).sum())
        cap=int((native==CAP).sum())
        trajectories=len(set(meta["traj_uid"]))
        calls=len(native)
    if matched!=sampled or total!=sampled:
        raise ValueError("Training sampled token IDs must match the engine output IDs")
    jappend("rollout-receipts.jsonl",{"step":int(step),"rollout_wall_s":timings.get("gen"),
                                     "native_ids":total,"matched_ids":matched,
                                     "calls":calls,"at_generation_cap":cap,"trajectories":trajectories,"position":position})

def save_timing_receipt(phase, timings, step):
    jappend("phase-receipts.jsonl", {"phase":phase, "step":int(step), "epoch":time.time(),
                                    "timings":{k:float(v) for k,v in timings.items()}})
