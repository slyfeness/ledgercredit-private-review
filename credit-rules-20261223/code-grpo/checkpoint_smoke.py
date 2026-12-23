"""Exercise the production worker update, save and resume on four archived rollouts."""
import collections
from copy import deepcopy
import json
import math
import os
import time
from pathlib import Path

import numpy as np
import torch

from verl import DataProto
from verl.trainer.ppo.core_algos import compute_grpo_outcome_advantage

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "run-060"

def read(path):
    return json.loads(Path(path).read_bytes())

def records(path):
    return [json.loads(x) for x in Path(path).read_bytes().splitlines()]

def select():
    rows = records(SOURCE / "train1.jsonl")
    groups = collections.defaultdict(list)
    assert len(rows) == 128
    for row in rows:
        groups[row["stats"]["qid"]].append(row)
    choices = []
    for group in groups.values():
        positive = sorted([r for r in group if r["stats"]["reward"] > 0], key=lambda r: len(r["ids"]))
        negative = sorted([r for r in group if r["stats"]["reward"] == 0], key=lambda r: len(r["ids"]))
        if positive and negative:
            chosen = [positive[0], *negative[:3]]
            chosen.extend(positive[1:5-len(chosen)])
            if len(chosen)==4:
                choices.append(chosen)
    return min(choices, key=lambda group:sum(len(r["ids"]) for r in group))

def make_batch(tokenizer):
    chosen = select()
    archived = torch.load(SOURCE / "checkB-1.pt", map_location="cpu", weights_only=False)
    by_request = {r["request_id"]: i for i, r in enumerate(archived["audit"])}
    prefix_lengths = [read(ROOT/"trace"/(r["stats"]["request"]+".setup"))["length"] for r in chosen]
    prompt_width=max(prefix_lengths)
    response_width=max(len(r["ids"])-k for r,k in zip(chosen,prefix_lengths,strict=True))
    shape=(len(chosen),prompt_width+response_width)
    ids=torch.full(shape,tokenizer.pad_token_id,dtype=torch.long)
    attention=torch.zeros(shape,dtype=torch.long)
    response_mask=torch.zeros((len(chosen),response_width),dtype=torch.long)
    rewards=torch.zeros((len(chosen),response_width),dtype=torch.float)
    question=chosen[0]["stats"]["qid"]
    for i,(row,n) in enumerate(zip(chosen,prefix_lengths,strict=True)):
        raw=torch.tensor(row["ids"])
        end=len(raw)-n
        ids[i,prompt_width-n:prompt_width+end]=raw
        attention[i,prompt_width-n:prompt_width+end]=1
        index=by_request[row["stats"]["request"]]
        assert torch.equal(archived["responses"][index,:end],raw[n:])
        response_mask[i,:end]=archived["response_mask"][index,:end]
        assert int(response_mask[i].sum())==sum(x["sampled"] for x in row["rounds"])
        rewards[i,:end]=archived["token_level_scores"][index,:end]
        assert float(rewards[i].sum())==row["stats"]["reward"]
    uids=np.array([question]*len(chosen),dtype=object)
    positions=(attention.cumsum(1)-1).masked_fill(attention==0,0).unsqueeze(1).expand(-1,3,-1).contiguous()
    advantage,_=compute_grpo_outcome_advantage(rewards,response_mask,uids)
    tensors=dict(input_ids=ids,attention_mask=attention,position_ids=positions,
                 responses=ids[:,prompt_width:],response_mask=response_mask,advantages=advantage,
                 go2_batch_row=torch.arange(len(chosen)))
    meta=dict(temperature=1.0,multi_turn=True,global_token_num=attention.sum(1).tolist())
    batch=DataProto.from_dict(tensors=tensors,meta_info=meta)
    return batch,question,rewards.sum(1).tolist()

def run_smoke(trainer):
    run=Path(os.environ["GO2_CASE"]).resolve()
    if os.getenv("GRPO_CKPT_DIAG") == "1":
        assert run == ROOT/"ckpt-smoke-reload" and trainer.global_steps==1
        return run_reload(trainer, run)
    assert run == ROOT/"ckpt-smoke" and trainer.global_steps==0
    batch,qid,labels=make_batch(trainer.tokenizer)
    mask=batch.batch["response_mask"].bool()
    actor=trainer.actor_rollout_wg
    a=actor.compute_log_prob(deepcopy(batch))
    batch.batch["old_log_probs"]=a.batch["old_log_probs"]
    reference=(actor if trainer.ref_in_actor else trainer.ref_policy_wg).compute_ref_log_prob(deepcopy(batch))
    batch.batch["ref_log_prob"]=reference.batch["ref_log_prob"]
    t=time.monotonic()
    update=actor.update_actor(deepcopy(batch))
    update_s=time.monotonic()-t
    norms=np.asarray(update.meta_info["metrics"]["actor/grad_norm"]).astype(float)
    assert np.isfinite(norms).all() and (norms>0).any()
    wanted=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"][mask]
    delta=float((wanted-a.batch["old_log_probs"][mask]).abs().max())
    assert delta>0, "first update must change policy logprobs"
    trainer.global_steps=1
    t=time.monotonic()
    trainer._save_checkpoint()
    save_s=time.monotonic()-t
    checkpoint=run/"global_step_1"
    # Validate all four FSDP shards and dataloader state before testing resume.
    from production_status import checkpoint as verify_checkpoint
    verify_checkpoint(run,1)
    second=actor.update_actor(deepcopy(batch))
    perturbed=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"][mask]
    assert not torch.equal(wanted,perturbed)
    trainer.config.trainer.resume_mode="resume_path"
    trainer.config.trainer.resume_from_path=str(checkpoint)
    trainer.global_steps=0
    t=time.monotonic()
    trainer._load_checkpoint()
    load_s=time.monotonic()-t
    assert trainer.global_steps==1
    restored=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"][mask]
    torch.testing.assert_close(restored,wanted,rtol=0,atol=0)
    # A repeated update after resume also checks the restored optimizer and scheduler.
    replay=actor.update_actor(deepcopy(batch))
    replayed=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"][mask]
    torch.testing.assert_close(replayed,perturbed,rtol=1e-5,atol=1e-5)
    assert len(list(run.glob("gpumem-*.jsonl")))==4
    data=dict(qid=qid,rollouts=len(batch),labels=labels,generated_tokens=int(mask.sum()),
              full_input_tokens=batch.batch["attention_mask"].sum(dim=1).tolist(),
              grad_norm=norms.tolist(),max_logprob_change=delta,restore_logprob_max_error=float((restored-wanted).abs().max()),
              repeat_update_logprob_max_error=float((replayed-perturbed).abs().max()),
              update_s=update_s,save_s=save_s,load_s=load_s,saved_checkpoint=str(checkpoint))
    (run/"CHECKPOINT_OK.json").write_text(json.dumps(data,indent=2)+"\n")
    print("CHECKPOINT_SMOKE_OK",json.dumps(data),flush=True)


def run_reload(trainer,run):
    checkpoint=ROOT/"ckpt-smoke"/"global_step_1"
    batch,qid,labels=make_batch(trainer.tokenizer)
    mask=batch.batch["response_mask"].bool()
    actor=trainer.actor_rollout_wg
    old=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"]
    batch.batch["old_log_probs"]=old
    reference=(actor if trainer.ref_in_actor else trainer.ref_policy_wg).compute_ref_log_prob(deepcopy(batch))
    batch.batch["ref_log_prob"]=reference.batch["ref_log_prob"]
    update=actor.update_actor(deepcopy(batch))
    first=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"][mask]
    time_start=time.monotonic()
    trainer._load_checkpoint()
    reload_s=time.monotonic()-time_start
    restored=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"][mask]
    torch.testing.assert_close(restored,old[mask],rtol=0,atol=0)
    update2=actor.update_actor(deepcopy(batch))
    second=actor.compute_log_prob(deepcopy(batch)).batch["old_log_probs"][mask]
    state_report=[]
    for rank in range(4):
        a,b,c,d=records(run/f"state-{rank}.jsonl")
        state_report.append({"rank":rank,"before_equal":a==c,
                             "after_equal":b==d,"before_scheduler_equal":a["scheduler"]==c["scheduler"],
                             "mismatch_counts":{key:sum(x.get(key)!=y.get(key) for x,y in zip(a["state"],c["state"],strict=True))
                                                for key in ("step","exp_avg","exp_avg_sq","param")}})
    metrics1=update.meta_info["metrics"]
    metrics2=update2.meta_info["metrics"]
    result={"qid":qid,"labels":labels,"tokens":int(mask.sum()),"checkpoint":str(checkpoint),
            "reload_s":reload_s,"before_equal":torch.equal(restored,old[mask]),
            "max_update_delta":float((first-second).abs().max()),
            "mean_update_delta":float((first-second).abs().mean()),
            "first_grad_norm":metrics1["actor/grad_norm"],"second_grad_norm":metrics2["actor/grad_norm"],
            "first_lr":metrics1["actor/lr"],"second_lr":metrics2["actor/lr"],"state":state_report}
    (run/"RELOAD_DIAG.json").write_text(json.dumps(result,indent=2)+"\n")
    print("RELOAD_DIAG",json.dumps(result),flush=True)
    assert all(x["before_equal"] for x in state_report)
    torch.testing.assert_close(first,second,atol=1e-5,rtol=1e-5)
    (run/"RELOAD_OK").touch()
