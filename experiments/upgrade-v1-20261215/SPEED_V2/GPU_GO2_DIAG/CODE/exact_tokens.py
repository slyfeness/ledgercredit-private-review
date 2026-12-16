import torch, os, json, hashlib
from pathlib import Path
base=Path(os.environ['GO2_CASE']).parents[1]
folder=base/'data'
def selected():
    return json.loads((folder/'selection.json').read_text())['selected']
def read(k):
    item=torch.load(folder/f'{k}.pt',weights_only=True,map_location='cpu')
    rid=item['responses']
    ids=item['input_ids']
    att=item['attention_mask'].bool()
    assert ids.ndim==att.ndim==1 and att.shape==ids.shape
    start=ids.numel()-rid.numel()
    rmask=item['response_mask'].bool()
    assert start>0 and torch.equal(rid,ids[start:]) and not (rmask & ~att[start:]).any()
    mask=torch.zeros_like(att)
    mask[start:]=rmask
    valid=att.nonzero().flatten()
    assert (valid[1:]==valid[:-1]+1).all()
    pos=item['position_ids'][...,att]
    prompt=int(att[:start].sum())
    assert prompt>0 and mask[att].nonzero()[0].item()>=prompt
    ix=mask[att].nonzero().flatten()
    return item,ids[att].long(),pos,prompt,ix

def exact_ids(ids):
    return hashlib.sha256(ids.contiguous().numpy().tobytes()).hexdigest()

def emit(k,tag,ids,ix,values,extras):
    assert values.shape==ix.shape and torch.isfinite(values).all(),(k,tag,'invalid logprobs')
    out=folder/f'{k}.{tag}.pt'
    temp=out.with_suffix('.tmp')
    torch.save(dict(ids=ids[ix],index=ix,logp=values.cpu().float(),input_digest=exact_ids(ids),meta=extras),temp)
    temp.replace(out)
    print('SCORED',tag,k,len(ids),len(ix),flush=True)
