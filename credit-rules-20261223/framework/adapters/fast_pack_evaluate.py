"""Read-only optimizer equivalence using two saved training rollouts."""
import json
import os
from pathlib import Path
import sys
import time

import torch
from omegaconf import OmegaConf
from torch.nn.utils.rnn import pad_sequence
from torch.utils.checkpoint import checkpoint
from transformers import AutoModelForImageTextToText
from fast_packing import PackedLayout,install
from verl.trainer.ppo.core_algos import compute_policy_loss_vanilla

device="cuda"
base=Path(os.environ["b"])
diag=Path(os.environ["z"])/"data"
tag=sys.argv[1]
source_model=(next((base/"models").glob("Qwen3.5-4B--*"))
              if tag=="4B" else base/"models/Qwen3.5-9B")
model=AutoModelForImageTextToText.from_pretrained(
    source_model,local_files_only=True,dtype=torch.bfloat16,attn_implementation="sdpa",
).to(device).train()
model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
outputs=Path(os.environ["j"])/"proof"
chosen=[98,26]
inputs=[]
targets=[]
gen_offsets=[]
old_scores=[]
for i in chosen:
    data=torch.load(diag/f"{i}.pt",map_location="cpu",weights_only=True)
    tokens=data["input_ids"][data["attention_mask"].bool()]
    mask=torch.zeros_like(data["input_ids"],dtype=torch.bool)
    mask[-data["response_mask"].numel():]=data["response_mask"].bool()
    idx=mask[data["attention_mask"].bool()].nonzero().flatten()
    assert idx[0]>0
    inputs.append(tokens.cuda())
    targets.append(tokens[idx].cuda())
    gen_offsets.append(idx.cuda()-1)
    old_scores.append(data["sampled_inference_log_probs"][data["response_mask"].bool()].cuda().float())
config=OmegaConf.create(dict(clip_ratio=0.2,clip_ratio_high=0.2,clip_ratio_low=0.2,clip_ratio_c=3.0))
advantages=(0.25,-0.75)
torch.backends.cuda.matmul.allow_tf32=False
layout=PackedLayout.from_lengths(list(map(len,inputs)),device=device)
install()

def project(hidden,ids):
    scores=model.lm_head(hidden).float().log_softmax(dim=-1)
    return scores.gather(1,ids[:,None]).squeeze(1)

def evaluate(packed):
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    start=time.perf_counter()
    model.zero_grad(set_to_none=True)
    if packed:
        ids=torch.cat(inputs)[None,:]
        pos=torch.cat([torch.arange(len(x),device=device) for x in inputs])[None,None,:].expand(3,-1,-1)
        hidden=model.model(input_ids=ids,attention_mask=None,position_ids=pos,
                           use_cache=False,packed_layout=layout).last_hidden_state
        parts=[hidden[0,begin+idx] for (begin,end),idx in zip(layout.spans,gen_offsets,strict=True)]
    else:
        ids=pad_sequence(inputs,batch_first=True,padding_value=0)
        mask=torch.arange(ids.shape[1],device=device)[None,:]<torch.tensor([len(x) for x in inputs],device=device)[:,None]
        pos=(mask.long().cumsum(dim=-1)-1).clamp_min(0)
        hidden=model.model(input_ids=ids,attention_mask=mask.long(),position_ids=pos,
                           use_cache=False).last_hidden_state
        parts=[hidden[i,idx] for i,idx in enumerate(gen_offsets)]
    selected=[]
    for part,labels in zip(parts,targets,strict=True):
        selected.append(torch.cat([checkpoint(project,h,y,use_reentrant=False)
                                   for h,y in zip(part.split(128),labels.split(128),strict=True)]))
    current=torch.cat(selected)[None,:]
    old=torch.cat(old_scores)[None,:]
    fixed_adv=torch.cat([torch.full_like(x,a) for x,a in zip(old_scores,advantages,strict=True)])[None,:]
    mask=torch.ones_like(old)
    loss,_=compute_policy_loss_vanilla(old,current,fixed_adv,mask,"token-mean",config=config)
    loss.backward()
    norms=[p.grad.detach().norm(dtype=torch.float32).square() for p in model.parameters() if p.grad is not None]
    grad=torch.stack(norms).sum().sqrt().item()
    torch.cuda.synchronize()
    assert torch.isfinite(current).all() and torch.isfinite(loss) and torch.isfinite(torch.tensor(grad))
    values=current.detach().cpu()
    metrics=dict(loss=loss.item(),grad_norm=grad,wall_s=time.perf_counter()-start,peak_bytes=torch.cuda.max_memory_allocated())
    model.zero_grad(set_to_none=True)
    return values,metrics

padded,base_metrics=evaluate(False)
packed,pack_metrics=evaluate(True)
delta=(padded-packed).abs()
rel=lambda metric:abs(base_metrics[metric]-pack_metrics[metric])/max(abs(base_metrics[metric]),1e-12)
out=dict(model=tag,trajectory_indices=chosen,input_lengths=list(map(len,inputs)),generation_tokens=delta.numel(),
         padded=base_metrics,packed=pack_metrics,logprob=dict(mean=delta.mean().item(),max=delta.max().item()),
         relative_loss=rel("loss"),relative_grad_norm=rel("grad_norm"),fixture_advantages=advantages)
(outputs/f"PACK_{tag}.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out))
