"""Single-GPU adjudication of padded BF16 and rmpad BF16 against native FP32."""
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time

kind=sys.argv[1]
if kind=="fp32":
    sys.path[:]=[p for p in sys.path if '/fla_overlay_20261211/' not in p]
    os.environ["TRITON_F32_DEFAULT"]="ieee"
    os.environ["NVIDIA_TF32_OVERRIDE"]="0"

import torch
from omegaconf import OmegaConf
from transformers import AutoModelForImageTextToText
from transformers.models.qwen3_5 import modeling_qwen3_5
from verl.trainer.ppo.core_algos import compute_policy_loss_vanilla
from verl.utils.torch_functional import logprobs_from_logits
from fast_pad_ops import batch_layout,pack_positions,unpad_input
from fast_packing import install

root=Path(os.environ["j"])
inputs=Path(os.environ["z"])/"data"
stage=Path(os.environ["RMPAD_DIAG_WORK"])
evidence=stage/"evidence"
evidence.mkdir(exist_ok=True)
preset=OmegaConf.load(root/"cases/gate/CW-GRPO-base-4B/attempt-1/RESOLVED_CONFIG.yaml").actor_rollout_ref.actor
assert kind in ("fp32","bf16") and torch.cuda.device_count()==1
assert preset.loss_agg_mode=="token-mean"
torch.manual_seed(20261216)
torch.set_num_threads(2)
torch.backends.cuda.matmul.allow_tf32=False
torch.backends.cudnn.allow_tf32=False
torch.set_float32_matmul_precision("highest")
dtype=torch.float32 if kind=="fp32" else torch.bfloat16
model_path=next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
if kind=="fp32":
    from transformers.integrations import sdpa_attention
    sdpa_attention.use_gqa_in_sdpa=lambda attention_mask,key:False
    torch.backends.cuda.enable_math_sdp(False)
else:
    install()
model=AutoModelForImageTextToText.from_pretrained(
    model_path,local_files_only=True,dtype=dtype,attn_implementation="sdpa").cuda().train()
model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
assert all(p.dtype==dtype for p in model.parameters())
cfg=model.config.text_config
assert cfg.layer_types.count("full_attention")==8
assert all(m.attention_dropout==0 for m in model.modules() if isinstance(m,modeling_qwen3_5.Qwen3_5Attention))
mixer=next(m for m in model.modules() if isinstance(m,modeling_qwen3_5.Qwen3_5GatedDeltaNet))
assert mixer.chunk_gated_delta_rule.__module__.startswith("transformers." if kind=="fp32" else "fla.")
layers=[m for m in model.modules() if isinstance(m,modeling_qwen3_5.Qwen3_5DecoderLayer)]
assert len(layers)==len(cfg.layer_types)

def read(row,n,left,right,adv):
    orig=torch.load(inputs/f"{row}.pt",map_location="cpu",weights_only=True)
    ref=torch.load(inputs/f"{row}.D.pt",map_location="cpu",weights_only=True)
    active=orig["attention_mask"].bool()
    logical=orig["input_ids"][active].long()
    assert hashlib.sha256(logical.numpy().tobytes()).hexdigest()==ref["input_digest"]
    sample_mask=orig["response_mask"].bool()
    full=torch.zeros_like(active)
    full[-len(sample_mask):]=sample_mask
    all_positions=full[active].nonzero().flatten()
    assert torch.equal(all_positions,ref["index"])
    accept=all_positions<n
    ids=logical[:n].cuda()
    idx=all_positions[accept].cuda()
    assert idx[0]>0 and torch.equal(ids[idx].cpu(),ref["ids"][accept])
    p=int(active[:-len(sample_mask)].sum())
    audit=json.loads((inputs/f"{row}.audit.json").read_text())
    tools=[(p+s['end']-s['retained'],p+s['end']) for s in audit["tool_segments"]]
    return dict(row=row,length=n,left=left,right=right,adv=adv,ids=ids,index=idx,
                target=ids[idx][None,:],old=ref["logp"][accept].cuda()[None,:],
                prompt=p,tools=tools,hash=hashlib.sha256(logical[:n].numpy().tobytes()).hexdigest())

batch=[read(98,976,13,37,.65),read(26,1376,9,54,.45)]
def args(item,mode):
    ids=item["ids"]
    if mode=="fp32":
        return dict(input_ids=ids[None,:],attention_mask=None,
                    position_ids=torch.arange(len(ids),device="cuda")[None,:]),0
    left=item["left"]
    pad=torch.nn.functional.pad(ids,(left,item["right"]),value=0)[None,:]
    mask=torch.zeros_like(pad)
    mask[:,left:left+len(ids)]=1
    pos=(mask.cumsum(-1)-1).clamp_min(0)[None,:,:].expand(3,-1,-1)
    if mode=="padded":
        return dict(input_ids=pad,attention_mask=mask,position_ids=pos),left
    flat,i,cu,*_=unpad_input(pad.unsqueeze(-1),mask)
    p=pack_positions(pos,i)
    layout=batch_layout(mask,p,cu)
    assert layout.cpu_offsets.tolist()==[0,len(ids)] and torch.equal(flat.flatten(),ids)
    return dict(input_ids=flat.view(1,-1),attention_mask=None,position_ids=p,packed_layout=layout),0

def evaluate(mode,iteration,take_hidden):
    model.zero_grad(set_to_none=True)
    rows=[]
    started=time.monotonic()
    for item in batch:
        kwargs,origin=args(item,mode)
        hidden_layers=[]
        def capture(_,__,result):
            hidden_layers.append(result[0,origin:origin+item["length"]].detach().cpu())
        hooks=[layer.register_forward_hook(capture) for layer in layers] if take_hidden else []
        result=model.model(**kwargs,use_cache=False).last_hidden_state
        for hook in hooks:hook.remove()
        if take_hidden:assert len(hidden_layers)==len(layers)
        logits=model.lm_head(result)
        picked=logits[:,origin+item["index"]-1]
        current=logprobs_from_logits(picked,item["target"],inplace_backward=False)
        loss,_=compute_policy_loss_vanilla(item["old"],current,torch.full_like(current,item["adv"]),
            torch.ones_like(current),loss_agg_mode=preset.loss_agg_mode,config=preset)
        valid=logits[0,origin:origin+item["length"]].detach().cpu()
        selected=picked.detach().float().log_softmax(dim=-1).gather(2,item["target"][...,None]).reshape(-1).cpu()
        (loss/len(batch)).backward()
        rows.append(dict(logits=valid,selected=selected,loss=loss.item(),
                         native=current.detach().reshape(-1).double().cpu(),layers=hidden_layers))
        print(f"FORWARD_BACKWARD {mode} {iteration} {item['row']} {time.monotonic()-started:.2f}s",flush=True)
        del result, logits, valid, picked, current, loss
    return rows

def metadata():
    return {"environment":kind,"dtype":str(dtype),"model_path":str(model_path),
            "layer_types":cfg.layer_types,"attention":"torch SDPA",
            "torch":torch.__version__,
            "gated_delta":mixer.chunk_gated_delta_rule.__module__+"."+mixer.chunk_gated_delta_rule.__name__,
            "causal_conv1d":mixer.causal_conv1d_fn is not None,"tf32":torch.backends.cuda.matmul.allow_tf32,
            "loss_agg_mode":preset.loss_agg_mode,
            "samples":[{k:x[k] for k in ("row","length","left","right","adv","prompt","tools","hash")}|{"generated_targets":int(x["index"].numel())}
                       for x in batch]}

def gradients(reference=None):
    dot=0.; current_squared=0.; ref_squared=0.
    all_params=[]
    current_keys=set()
    for name,param in model.named_parameters():
        grad=param.grad
        if grad is None:continue
        current_keys.add(name)
        a=grad.reshape(-1).detach()
        sa=0.; sb=0.; d=0.
        if reference is not None:
            assert name in reference and reference[name].shape==grad.shape
            b=reference[name].reshape(-1)
        for offset in range(0,a.numel(),1<<20):
            v=a[offset:offset+(1<<20)].double()
            sa+=torch.dot(v,v).item()
            if reference is not None:
                w=b[offset:offset+(1<<20)].to(v.device,dtype=torch.float64)
                sb+=torch.dot(w,w).item()
                d+=torch.dot(v,w).item()
        current_squared+=sa
        ref_squared+=sb
        dot+=d
        all_params.append({"name":name,"shape":list(grad.shape),"elements":a.numel(),
                           "norm":math.sqrt(sa),"reference_norm":math.sqrt(sb) if reference is not None else None,
                           "cosine":d/math.sqrt(sa*sb) if sa and sb else None})
    if reference is not None:assert current_keys==set(reference)
    assert math.isfinite(current_squared)
    return {"norm":math.sqrt(current_squared),"reference_norm":math.sqrt(ref_squared) if reference is not None else None,
            "cosine":dot/math.sqrt(ref_squared*current_squared) if ref_squared and current_squared else None,
            "parameters":all_params,"elements":sum(p["elements"] for p in all_params),
            "parameters_without_gradient":len(list(model.parameters()))-len(current_keys)}

def store(path,data):
    destination=evidence/path
    temp=destination.with_suffix(".tmp")
    temp.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    temp.replace(destination)

def summarize(v):
    v=v.double().abs()
    assert torch.isfinite(v).all()
    return {"count":v.numel(),"mean":v.mean().item(),"p95":v.quantile(.95).item(),"max":v.max().item()}

def delta(reference,candidate):
    return summarize(torch.cat([x["selected"]-y["selected"] for x,y in zip(reference,candidate,strict=True)]))

def relative(a,b):
    if a==0.0:
        return 0.0 if b==0 else None
    return abs(a-b)/abs(a)

def avg_loss(rows):return sum(x["loss"] for x in rows)/len(rows)

def argmax_logits(padded,packed,response_only,ref,literal=False):
    maximum=-1.0
    record=None
    for item,a,b,d in zip(batch,padded,packed,ref,strict=True):
        selected_set=set(item["index"].tolist())
        query_positions=[i if literal else i-1 for i in sorted(selected_set)] if response_only else list(range(item["length"]))
        for low in range(0,len(query_positions),64):
            seq=query_positions[low:low+64]
            x=a["logits"][seq].float()
            y=b["logits"][seq].float()
            err=(x-y).abs()
            val=float(err.max())
            if val<=maximum:continue
            index=int(err.argmax())
            slot,vocab=divmod(index,err.size(1))
            token_position=seq[slot]
            tool=any(start<=token_position<end for start,end in item["tools"])
            region=("prompt" if token_position<item["prompt"] else "response" if token_position in selected_set
                    else "tool" if tool else "other")
            target=token_position+1
            record={"batch_index":item["row"],"logical_logit_index":token_position,
                    "padded_logit_index":token_position+item["left"],"tokens_from_left_padding_end":token_position,
                    "tokens_from_padded_sequence_start":token_position+item["left"],"region_of_logit_position":region,
                    "literal_response_mask_at_logit_index":token_position in selected_set,
                    "response_mask_at_predicted_token":target in selected_set,"predicted_token_index":target,
                    "input_id_at_logit_index":int(item["ids"][token_position]),"vocab_id":vocab,"delta_abs":val,
                    "fp32_D":float(d["logits"][token_position,vocab]),"padded_bf16":float(x[slot,vocab]),
                    "rmpad_bf16":float(y[slot,vocab])}
            if target in selected_set:
                gi=sorted(selected_set).index(target)
                record["selected_target"]={"vocab_id":int(item["ids"][target]),
                   "D_logprob":float(d["selected"][gi]),"padded_logprob":float(a["selected"][gi]),
                   "rmpad_logprob":float(b["selected"][gi])}
            maximum=val
    return record

def logits_noise(a,b):
    return max((x.float()-y.float()).abs().max().item()
               for l,r in zip(a,b,strict=True)
               for x,y in zip(l["logits"].split(64),r["logits"].split(64),strict=True))

def compare_layers(a,ref):
    rows=[]
    for i,layer_type in enumerate(cfg.layer_types):
        full=[]; resp=[]; norms=[]
        for item,x,y in zip(batch,a,ref,strict=True):
            actual=x["layers"][i].float()
            expected=y["layers"][i].float()
            difference=(actual-expected).abs()
            full.append(difference.reshape(-1))
            resp.append(difference[item["index"].cpu()-1].reshape(-1))
            norms.append(expected.square().sum().item())
        total=torch.cat(full)
        z=torch.cat(resp)
        rows.append(dict(layer=i+1,type=layer_type,all_max=total.max().item(),all_mean=total.mean().item(),
                         all_relative_l2=math.sqrt(total.square().sum().item()/sum(norms)),
                         response_prediction_max=z.max().item(),response_prediction_mean=z.mean().item()))
    return rows

store("ENV_"+kind+".json",metadata())
if kind=="fp32":
    ref=evaluate("fp32",1,True)
    diag=gradients()
    store("FP32_GRAD_NORMS.json",diag)
    torch.save(ref,stage/"D_OUTPUTS.pt")
    torch.save({n:p.grad.detach().cpu() for n,p in model.named_parameters() if p.grad is not None},stage/"D_GRADS.pt")
    store("FP32_REFERENCE.json",{"loss":avg_loss(ref),"norm":diag["norm"]})
else:
    ref=torch.load(stage/"D_OUTPUTS.pt",map_location="cpu",weights_only=True,mmap=True)
    ref_grad=torch.load(stage/"D_GRADS.pt",map_location="cpu",weights_only=True,mmap=True)
    reference=json.loads((evidence/"FP32_REFERENCE.json").read_text())
    record={}; first={}
    for mode in ("padded","rmpad"):
        a=evaluate(mode,1,True)
        g=gradients(ref_grad)
        store("GRAD_"+mode+".json",g)
        b=evaluate(mode,2,False)
        g2=gradients()
        path={"vs_D":{"selected_logprob":delta(ref,a),"loss_relative":relative(reference["loss"],avg_loss(a)),
                      "grad_norm_relative":relative(reference["norm"],g["norm"]),"full_gradient_cosine":g["cosine"]},
              "repeats":{"logits_max_abs":logits_noise(a,b),"loss_relative":relative(avg_loss(a),avg_loss(b)),
                         "grad_norm_relative":relative(g["norm"],g2["norm"]), "losses":[avg_loss(a),avg_loss(b)],
                         "grad_norms":[g["norm"],g2["norm"]]},
              "worst_five_parameters":sorted([p for p in g["parameters"] if p["cosine"] is not None],
                                               key=lambda p:p["cosine"])[:5]}
        record[mode]=path
        store("HIDDEN_"+mode+".json",compare_layers(a,ref))
        first[mode]=a
        print("MODE_COMPLETE",mode,path["vs_D"],flush=True)
        del b,g2
    old=first["padded"]; new=first["rmpad"]
    global_max=argmax_logits(old,new,False,ref)
    response_max=argmax_logits(old,new,True,ref)
    literal_max=argmax_logits(old,new,True,ref,literal=True)
    paired=delta(old,new)
    local_layers={}
    for label,where in (("global",global_max),("response",response_max)):
        which=next(i for i,x in enumerate(batch) if x["row"]==where["batch_index"])
        pos=where["logical_logit_index"]
        entries=[]
        for layer,layer_type in enumerate(cfg.layer_types):
            d=ref[which]["layers"][layer][pos].float()
            pa=old[which]["layers"][layer][pos].float()
            rp=new[which]["layers"][layer][pos].float()
            entries.append({"layer":layer+1,"type":layer_type,
                            "padded_vs_D_abs_max":float((pa-d).abs().max()),
                            "rmpad_vs_D_abs_max":float((rp-d).abs().max()),
                            "bf16_pair_abs_max":float((rp-pa).abs().max()),
                            "padded_vs_D_rel_l2":float((pa-d).norm()/d.norm()),
                            "rmpad_vs_D_rel_l2":float((rp-d).norm()/d.norm())})
        local_layers[label]=entries
    store("HIDDEN_LOCAL.json",local_layers)
    results={"baseline_D":reference,"bf16":record,"bf16_selected_logprob_delta":paired,
             "all_effective_logits_max":global_max,"response_target_vocab_logits_max":response_max,
             "response_literal_vocab_logits_max":literal_max,
             "samples":[]}
    for v,w,d,item in zip(old,new,ref,batch,strict=True):
        results["samples"].append(dict(index=item["row"],positions=item["index"].tolist(),
           target_ids=item["target"].flatten().tolist(),D_logprobs=d["selected"].tolist(),
           padded_logprobs=v["selected"].tolist(),rmpad_logprobs=w["selected"].tolist(),
           D_loss_logprobs=d["native"].tolist(),padded_loss_logprobs=v["native"].tolist(),
           rmpad_loss_logprobs=w["native"].tolist()))
    # Use response targets at logit t for generated token t+1, which is the loss convention.
    p=record["padded"]["vs_D"]; q=record["rmpad"]["vs_D"]
    cmp={}
    for k in ("mean","p95","max"):
        cmp[k]={"padded_error":p["selected_logprob"][k],"rmpad_error":q["selected_logprob"][k]}
    for k in ("loss_relative","grad_norm_relative"):
        cmp[k]={"padded_error":p[k],"rmpad_error":q[k]}
    for c in cmp.values():
        c["ratio"]=c["rmpad_error"]/c["padded_error"] if c["padded_error"] else None
        c["pass"]=c["rmpad_error"]<=1.10*c["padded_error"]
    local={}
    for label,x in (("global",global_max),("response",response_max)):
        pad_err=abs(x["padded_bf16"]-x["fp32_D"])
        remove_err=abs(x["rmpad_bf16"]-x["fp32_D"])
        local[label]={"padded_error":pad_err,"rmpad_error":remove_err,
                      "rmpad_within_10pct":remove_err<=1.10*pad_err}
    pass_local=not (global_max["response_mask_at_predicted_token"] or global_max["literal_response_mask_at_logit_index"]) or local["global"]["rmpad_within_10pct"]
    results.update(gate={"metrics":cmp,"max_location":local,"location_pass":pass_local,
                         "pass":pass_local and all(c["pass"] for c in cmp.values())})
    store("RESULTS.json",results)
    print("RMPAD_DIAG_COMPLETE",results["gate"],flush=True)
