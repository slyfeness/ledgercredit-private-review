"""Audit the rmpad coordinate layout before any GPU work."""
import json,os
from pathlib import Path
import torch
from fast_pad_ops import batch_layout,pack_positions,unpad_input

torch.set_num_threads(2)
j=Path(os.environ["j"])
diag=Path(os.environ["z"])/"data"
def check(ids,mask,positions):
    p,i,cu,*_=unpad_input(ids.unsqueeze(-1),mask)
    flat=pack_positions(positions,i)
    layout=batch_layout(mask,flat,cu)
    assert len(layout.spans)==1 and layout.cpu_offsets.tolist()==[0,int(mask.sum())]
    active=positions[...,mask[0].bool()]
    assert torch.equal(flat,active)
    assert torch.equal(p.reshape(1,-1),ids[:,mask[0].bool()])
    return {"effective":int(mask.sum()),"axes":flat.shape[0] if flat.ndim==3 else 1,
            "padded_width":ids.size(-1),"cu_seqlens":layout.cpu_offsets.tolist(),
            "identical":True}

order=json.loads((diag/"selection.json").read_text())["selected"]
cw=[]
for i in order:
    x=torch.load(diag/f"{i}.pt",map_location="cpu",weights_only=True)
    keep=x["attention_mask"].bool()
    cut=len(keep)-len(x["responses"])
    prompt=int(keep[:cut].sum())
    continuation=int(keep[cut:].sum())
    axes=x["position_ids"].clone()
    axes[:,cut:]=0
    axes[:,cut:cut+continuation]=torch.arange(prompt,prompt+continuation)
    cw.append(dict(index=i,**check(x["input_ids"][None,:],x["attention_mask"][None,:],axes[:,None,:])))
gi=[]
source=(j/"work/verl-agent/verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py").read_text()
assert "response_position_ids = position_ids[..., -1:] + delta_position_id" in source
assert "position_ids = torch.cat([position_ids, response_position_ids], dim=-1)" in source
for d,pl,rl in [(8,5,8),(17,13,137),(1024,835,10000)]:
    mask=torch.zeros((1,d+rl+3),dtype=torch.long)
    mask[:,d-pl:d+rl]=1
    prompt=(mask[:,:d].cumsum(-1)-1).clamp_min(0)
    p0=(prompt[:,-1:]+torch.arange(1,rl+4)).reshape(1,-1)
    positions=torch.cat([prompt,p0],dim=-1)
    ids=torch.arange(mask.numel()).reshape_as(mask)
    gi.append({"source":"vllm_rollout_spmd.py:361–378","axis_mode":"native text",**check(ids,mask,positions)})
    gi.append({"source":"vllm_rollout_spmd.py:361–378","axis_mode":"mrope broadcast fixture",
               **check(ids,mask,positions[None,:,:].expand(3,-1,-1))})
res={"cw_diag_reconstructed_with_CW_POSPAD":cw,"gigpo_vllm_layout_fixtures":gi}
(j/"proof/RMPAD_NOW_POSITIONS.json").write_text(json.dumps(res,indent=2)+"\n")
print("RMPAD CPU positions",len(cw),"CW",len(gi),"GiGPO")
