"""Read-only reconciliation of position IDs against recorded sequence lengths."""
import torch,sys,json,os
from pathlib import Path
rows=[]
for tag in ['A01','A23']:
    path=Path('data')/(tag+'.pt')
    if not path.is_file():continue
    x=torch.load(path,map_location='cpu',weights_only=True)
    cut=x['input_ids'].shape[-1]-x['response_mask'].shape[-1]
    m=x['attention_mask'].bool()
    pos=x['position_ids']
    lengths=m[:,cut:].sum(-1)
    for i in range(len(m)):
        mask=x['response_mask'][i].bool()
        n=int(lengths[i])
        start=int(m[i,:cut].sum())
        group=(i//32)*32
        maxlen=int(lengths[group:group+32].max())
        offset=maxlen-n
        resp=pos[i,:,cut:]
        reconstructed=torch.zeros_like(resp)
        reconstructed[...,offset:offset+n]=torch.arange(start,start+n)
        expected=torch.arange(start,start+n)
        bad=(resp[:,:n]!=expected).any(dim=0)
        assert mask[0] and not mask[n:].any()
        rows.append(dict(raw_index=len(rows),prompt=start,response=n,local_max_response=maxlen,
            mismatched=int(bad.sum()),generated=int(mask.sum()),mismatched_generated=int(bad[mask[:n]].sum()),
            all_zero_gen=int((resp[:,:n][:,mask[:n]]==0).all(dim=0).sum()),first_position=resp[:,0].tolist(),
            prompt_valid=bool((pos[i,:,:cut][:,m[i,:cut]]==torch.arange(start)).all()),
            exact_left_pad_reconstruction=torch.equal(resp,reconstructed)))
    del x
print(len(rows),sum(r['mismatched']>0 for r in rows),sum(r['exact_left_pad_reconstruction'] for r in rows),sum(r['mismatched_generated'] for r in rows),sum(r['generated'] for r in rows))
if len(rows)==128:Path('proof/ALIGNMENT.json').write_text(json.dumps(rows,indent=2)+'\n')
