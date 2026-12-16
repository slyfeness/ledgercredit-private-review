"""Compare padded and rmpad computations on two short real Qwen3.5 training inputs."""
import json
import os
from pathlib import Path

import torch
from transformers import AutoModelForImageTextToText
from omegaconf import OmegaConf
from fast_pad_ops import batch_layout, pack_positions, unpad_input
from fast_packing import install
from verl.trainer.ppo.core_algos import compute_policy_loss_vanilla
from verl.utils.torch_functional import logprobs_from_logits

j=Path(os.environ["j"])
base=Path(os.environ["b"])
diag=Path(os.environ["z"])/"data"
preset=OmegaConf.load(j/"cases/gate/CW-GRPO-base-4B/attempt-1/RESOLVED_CONFIG.yaml").actor_rollout_ref.actor
assert preset.loss_agg_mode=="token-mean"

model_id=next((base/"models").glob("Qwen3.5-4B--*"))
model=AutoModelForImageTextToText.from_pretrained(
    model_id,local_files_only=True,dtype=torch.bfloat16,attn_implementation="sdpa").cuda().train()
model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
install()
torch.backends.cuda.matmul.allow_tf32=False

def tiny_data(row,length,left,right):
    saved=torch.load(diag/f"{row}.pt",map_location="cpu",weights_only=True)
    ids=saved["input_ids"][saved["attention_mask"].bool()][:length].cuda()
    ref=torch.load(diag/f"{row}.D.pt",map_location="cpu",weights_only=True)
    accept=ref["index"]<length
    positions=ref["index"][accept].cuda()
    assert len(positions)>0 and positions[0]>0
    assert torch.equal(ids[positions].cpu(),ref["ids"][accept])
    padded=torch.nn.functional.pad(ids,(left,right),value=0)[None,:]
    mask=torch.zeros_like(padded)
    mask[:,left:left+length]=1
    position=(mask.cumsum(-1)-1).clamp_min(0)[None,:,:].expand(3,-1,-1)
    return dict(ids=padded,mask=mask,pos=position,old=ref["logp"][accept].cuda()[None,:],
                target=ids[positions][None,:],index=positions,length=length,left=left,row=row)

samples=[tiny_data(98,976,13,37),tiny_data(26,1376,9,54)]
# Only the inputs and prediction positions come from the diagnostic. Constant advantages
# keep the equivalence fixture independent of rewards.
fixed_adv=(0.65,0.45)

class Peak:
    def __init__(self):
        self.stop={}
    def run(self,label,fun):
        torch.cuda.synchronize()
        init=torch.cuda.memory_allocated()
        torch.cuda.reset_peak_memory_stats()
        result=fun()
        torch.cuda.synchronize()
        top=torch.cuda.max_memory_allocated()
        self.stop[label]={"allocated_peak_mib":top/(1024**2),"above_start_mib":(top-init)/(1024**2)}
        return result

def measure(packed):
    model.zero_grad(set_to_none=True)
    logits_cpu=[]
    stats=[]
    for item,adv in zip(samples,fixed_adv,strict=True):
        peak=Peak()
        ids,mask,pos=item["ids"],item["mask"],item["pos"]
        if packed:
            unpadded,indices,cu,_,_=unpad_input(ids.unsqueeze(-1),mask)
            rmpad_pos=pack_positions(pos,indices)
            layout=batch_layout(mask,rmpad_pos,cu)
            assert len(layout.spans)==1
            model_args=dict(input_ids=unpadded.view(1,-1),attention_mask=None,
                            position_ids=rmpad_pos,packed_layout=layout)
            origin=0
            context=unpadded.numel()
        else:
            model_args=dict(input_ids=ids,attention_mask=mask,position_ids=pos)
            origin=item["left"]
            context=ids.numel()
        hidden=peak.run("layers",lambda:model.model(**model_args,use_cache=False).last_hidden_state)
        logits=peak.run("lm_head",lambda:model.lm_head(hidden))
        valid=logits[0,origin:origin+item["length"]]
        logits_cpu.append(valid.detach().cpu())
        selected=logits[:,origin+item["index"]-1]
        current=peak.run("log_softmax",lambda:logprobs_from_logits(selected,item["target"],inplace_backward=False))
        advantages=torch.full_like(current,adv)
        train_mask=torch.ones_like(current)
        loss,_=compute_policy_loss_vanilla(item["old"],current,advantages,train_mask,
                                          loss_agg_mode=preset.loss_agg_mode, config=preset)
        peak.run("backward",lambda:(loss/len(samples)).backward())
        stats.append({"row":item["row"],"effective_tokens":item["length"],"projected_tokens":context,
                      "projected_vocab":int(logits.shape[2]),"loss":loss.item(),"gpu":peak.stop})
    norm=torch.stack([parameter.grad.detach().norm(dtype=torch.float32).square()
                      for parameter in model.parameters() if parameter.grad is not None]).sum().sqrt().item()
    model.zero_grad(set_to_none=True)
    return logits_cpu, sum(row["loss"] for row in stats)/len(stats),norm,stats

ref_logits,ref_loss,ref_grad,ref_stats=measure(False)
pack_logits,pack_loss,pack_grad,pack_stats=measure(True)
deltas=[]
for a,b in zip(ref_logits,pack_logits,strict=True):
    deltas.append(max((x.float()-y.float()).abs().max().item() for x,y in zip(a.split(64),b.split(64),strict=True)))
r=dict(logits_max_abs=max(deltas),per_row_logits_max_abs=deltas,
       loss_agg_mode=preset.loss_agg_mode,
       padded={"loss":ref_loss,"grad_norm":ref_grad,"rows":ref_stats},
       rmpad={"loss":pack_loss,"grad_norm":pack_grad,"rows":pack_stats},
       relative_loss=abs(ref_loss-pack_loss)/max(abs(ref_loss),1e-12),
       relative_grad_norm=abs(ref_grad-pack_grad)/max(abs(ref_grad),1e-12),
       dtype="Qwen3.5-4B single GPU bfloat16, formula and clip values from the frozen CW actor config",
       attention="Qwen3.5 full layers use torch SDPA, causal and scoped to one sequence")
r["accepted"]=max(r[x] for x in ["logits_max_abs","relative_loss","relative_grad_norm"])<=1e-3
(j/"proof/RMPAD_SHORT_GPU.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
print(json.dumps(r))
if not r["accepted"]:sys.exit(42)
