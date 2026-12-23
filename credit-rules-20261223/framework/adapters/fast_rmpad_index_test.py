"""Verify mRoPE gather/scatter and next-token labels on unequal padded rows."""
import json
from pathlib import Path
import torch
from fast_pad_ops import unpad_input,pack_positions,batch_layout,pad_input

ids=torch.tensor([[0,0,11,12,13,14,15,0,0],[0,21,22,23,24,25,26,27,28]])
mask=ids.ne(0).long()
position=(mask.cumsum(-1)-1).clamp_min(0)
mrope=position.unsqueeze(0).repeat(3,1,1)
# Tool segments do occupy position IDs. They are not training targets.
generated=torch.tensor([[0,0,0,1,0,1,1,0,0],[0,0,1,1,0,1,0,1,1]],dtype=torch.bool)
report=[]
for selected in ([0],[1],[0,1]):
    x=ids[selected]
    keep=mask[selected]
    pos=mrope[:,selected,:]
    targets=generated[selected]
    packed,I,cu,_,_=unpad_input(x.unsqueeze(-1),keep)
    pp=pack_positions(pos,I)
    layout=batch_layout(keep,pp,cu)
    values=packed.squeeze(-1)
    dense_labels=pad_input(values.roll(-1).unsqueeze(-1),I,len(x),x.shape[-1]).squeeze(-1)
    assert torch.equal(dense_labels[:,:-1][targets[:,1:]],x[:,1:][targets[:,1:]])
    report.append({"rows":selected,"cu_seqlens":layout.cpu_offsets.tolist(),
                   "position_axes":pp.size(0),"generated_targets_verified":int(targets.sum())})
Path("proof/FAST_RMPAD_INDEX_CPU.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report))
