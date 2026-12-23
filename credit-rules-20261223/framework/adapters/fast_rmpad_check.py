"""Check the two rmpad modes against the frozen fp32 scores before training any arm."""
import hashlib
import json
import os
from pathlib import Path
import sys

import torch
from torch.nn.utils.rnn import pad_sequence
from transformers import AutoModelForImageTextToText
from fast_packing import install
from fast_pad_ops import batch_layout,pack_positions,pad_input,unpad_input


here=Path(os.environ["j"])
diag=Path(os.environ["z"])/"data"
base=Path(os.environ["b"])
part=sys.argv[1]
model_path=next((base/"models").glob("Qwen3.5-4B--*"))
model=AutoModelForImageTextToText.from_pretrained(
    model_path,local_files_only=True,dtype=torch.bfloat16,attn_implementation="sdpa").cuda().eval()
torch.backends.cuda.matmul.allow_tf32=False
install()
order=json.loads((diag/"selection.json").read_text())["selected"]
sample={}


def load_case(i):
    x=torch.load(diag/f"{i}.pt",map_location="cpu",weights_only=True)
    mask=x["attention_mask"].bool()
    cut=len(mask)-x["responses"].numel()
    prefix=x["position_ids"][..., :cut][:,mask[:cut]]
    p=prefix.shape[-1]
    assert torch.equal(prefix,torch.arange(p).expand_as(prefix))
    end=int(mask[cut:].sum())
    # CW-POSPAD places the effective positions at the start of the response field.
    # Rebuild the response sequence and put it at those exact positions.
    newpos=x["position_ids"].clone()
    newpos[...,cut:]=0
    newpos[...,cut:cut+end]=torch.arange(p,p+end)
    ids=x["input_ids"][mask]
    gold=torch.load(diag/f"{i}.D.pt",map_location="cpu",weights_only=True)
    assert hashlib.sha256(ids.long().numpy().tobytes()).hexdigest()==gold["input_digest"]
    assert torch.equal(ids[gold["index"]],gold["ids"])
    return {"ids":x["input_ids"],"mask":mask,"pos":newpos,"ref":gold,
            "total":len(ids)}


@torch.inference_mode()
def score(ids_list,return_hidden=False):
    rows=[sample[i] for i in ids_list]
    ids=torch.stack([r["ids"] for r in rows]).cuda()
    mask=torch.stack([r["mask"] for r in rows]).cuda()
    mrope=torch.stack([r["pos"] for r in rows]).cuda().transpose(0,1)
    flat,index,cumulative,_,_=unpad_input(ids.unsqueeze(-1),mask)
    positions=pack_positions(mrope,index)
    packed=flat.reshape(1,-1)
    layout=batch_layout(mask,positions,cumulative)
    print("PACKED_LAYOUT",ids_list,layout.cpu_offsets.tolist(),flush=True)
    restored=pad_input(flat,index,len(rows),ids.shape[-1]).squeeze(-1)
    assert torch.equal(restored[mask],ids[mask])
    hidden=model.model(input_ids=packed,attention_mask=None,position_ids=positions,
                       use_cache=False,packed_layout=layout).last_hidden_state
    result={}
    for i,r,(begin,end) in zip(ids_list,rows,layout.spans,strict=True):
        x=r["ref"]
        loc=x["index"].cuda()+begin
        if return_hidden:
            result[i]=hidden[0,begin:end].clone()
            continue
        values=[]
        for sub in loc.split(256):
            logits=model.lm_head(hidden[0,sub-1]).float()
            values.append(logits.log_softmax(-1).gather(1,packed[0,sub,None]).reshape(-1).cpu())
        values=torch.cat(values)
        err=(values-x["logp"]).abs().double()
        assert torch.isfinite(err).all(),"GO2_NUMERIC_STOP non-finite logprob"
        result[i]=err
        print("SCORED",i,len(err),float(err.mean()),flush=True)
    return result


for i in order:
    sample[i]=load_case(i)
layout_log=[]
if part=="rmpad":
    groups=[[i] for i in order]
else:
    assert part=="dynamic"
    # Pack contiguous selected rows until reaching the unchanged 65,536-token budget.
    groups=[]
    cur=[]
    for i in order:
        if cur and sum(sample[k]["total"] for k in cur)+sample[i]["total"]>65536:
            groups.append(cur)
            cur=[]
        cur.append(i)
    if cur:groups.append(cur)

by_row={}
for group in groups:
    layout_log.append({"rows":group,"tokens":[sample[i]["total"] for i in group]})
    by_row.update(score(group))
combined=torch.cat(list(by_row.values()))
report={"n":combined.numel(),"mean":float(combined.mean()),"p95":float(combined.quantile(.95)),
        "maximum":float(combined.max()),"layouts":layout_log,
        "per_trajectory":{k:{"mean":float(v.mean()),"p95":float(v.quantile(.95)),"maximum":float(v.max())} for k,v in by_row.items()}}
report["accepted"]=report["mean"]<=0.012 and report["p95"]<=0.06
if part=="dynamic":
    pair=[98,26]
    packed=score(pair,return_hidden=True)
    maximum=0.0
    with torch.inference_mode():
        for i in pair:
            plain=score([i],return_hidden=True)[i]
            for p,b in zip(packed[i].split(256),plain.split(256),strict=True):
                delta=(model.lm_head(p).float()-model.lm_head(b).float()).abs().max().item()
                maximum=max(maximum,delta)
    report["paired_logits_max"]=maximum
    report["accepted"] &= maximum<=1e-3
case=here/"proof"/("FAST_CHECK_"+part+".json")
case.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
print(json.dumps(report))
