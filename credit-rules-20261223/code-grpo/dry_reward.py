"""Exercise the GRPO checks with the archived scoring receipts and a synthetic token batch."""
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import json
import os
import re

import numpy as np
import torch
from transformers import AutoTokenizer

from verl.trainer.ppo.core_algos import compute_grpo_outcome_advantage
from train_audit import check_reward, check_advantage
from go2_measure import save_rollout_receipt
from gate import check as check_logprob
from observe import audit
import production_status

root=Path(os.environ["PRE"])
receipts=[json.loads(x) for x in (root/"run/reward_audit.jsonl").read_bytes().splitlines()]
assert len(receipts)==405
assert sum(r["stats"]["validation"] for r in receipts)==400
assert sum(not r["terminal_generated"] for r in receipts)==404
assert not (root/"run/optimization.jsonl").exists()
assert not (root/"run/metrics.jsonl").exists()
assert not list((root/"run").glob("global_step_*"))
for r in receipts:
    row=torch.tensor([0.,0.,r["assigned"],0.])
    mask=torch.tensor([True,True,r["terminal_generated"],False])
    check_reward(row,mask,3,r["judge"],r["stats"]["penalty"])

# 16 trajectories, two uid groups with interleaved rows, one mixed and one all-wrong.
# Reward lives on an attended template newline outside the generated response.
n=16
mask=torch.tensor([[1,1,0,1,0,0]]*(n//2)+[[1,0,1,1,0,0]]*(n//2),dtype=torch.bool)
attention=torch.cat((torch.ones((n,2),dtype=torch.bool),torch.tensor([[1,1,1,1,1,0]]*n,dtype=torch.bool)),dim=1)
position=(attention.cumsum(1)-1)[:,None,:].expand(-1,3,-1).clone()
rewards=torch.zeros((n,6),dtype=torch.float32)
rewards[0,4]=1.
rewards[2,4]=.25
rewards[12,4]=1.
uids=np.array(["mixed","all_wrong"]*8,dtype=object)
a,r=compute_grpo_outcome_advantage(rewards,mask,uids)
base=a.clone()
moved=rewards.clone()
moved[:,3]=moved[:,4]
moved[:,4]=0
assert torch.equal(compute_grpo_outcome_advantage(moved,mask,uids)[0],base)
assert (a[~mask]==0).all() and a[0][mask[0]].abs().max()>0
assert (a[1]==0).all()
assert torch.equal(compute_grpo_outcome_advantage(rewards*mask,mask,uids)[0],torch.zeros_like(a))
ids=torch.full((n,6),5)
raw_audit=[]
for i in range(n):
    first=int(mask[i,1])+1
    next_start=first+1
    sampled=3-first
    parts=[dict(offset=0,sampled=first,matched=first),dict(offset=next_start,sampled=sampled,matched=sampled)]
    raw_audit.append(dict(request_id=f"mock-{i}",rounds=parts,tool_segments=[{"end":next_start}]))
data={"response_mask":mask,"attention_mask":attention,"position_ids":position,
      "input_ids":torch.cat((torch.ones((n,2),dtype=torch.int64),ids),dim=1),
      "responses":ids,"token_level_scores":rewards,"token_level_rewards":rewards,
      "advantages":a,"returns":r,"old_log_probs":torch.full((n,6),-2.0),
      "sampled_inference_log_probs":torch.full((n,6),-2.01)}
batch=SimpleNamespace(batch=data,non_tensor_batch={"uid":uids,"sampled_rollout_audit":np.array(raw_audit,dtype=object)})
tokenizer=AutoTokenizer.from_pretrained(next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*")),local_files_only=True)
save_rollout_receipt(batch,{"gen":1.0},1)
check_logprob(batch,tokenizer,1)
audit(batch,1)
error=check_advantage(data,uids)
for mode in ("outside","variation","all_wrong_var"):
    incorrect=a.clone()
    if mode=="outside":incorrect[0,4]=1.0
    elif mode=="variation":incorrect[0,0]+=1.0
    else:incorrect[1,mask[1]]=1.0
    try:
        check_advantage(dict(data,advantages=incorrect),uids)
    except AssertionError:
        continue
    raise RuntimeError("audit missed " + mode)
print("AUDIT_OK",json.dumps({"archived_receipts":len(receipts),"non_generated_terminal":404,"masked_advantage_errors":error,
      "negative_cases":3,"trial_updates":0}))
