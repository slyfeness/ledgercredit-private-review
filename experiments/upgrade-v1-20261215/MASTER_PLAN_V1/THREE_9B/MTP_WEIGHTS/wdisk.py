"""Map local BF16 checkpoint to native TP1 SGLang layout. Compare full byte digests."""
from pathlib import Path
from safetensors import safe_open
import json,os,sys,hashlib,torch
from collections import defaultdict
p=Path(os.environ['OUT'])/'private'/('weight_audit'+sys.argv[1])
case=p/'task'
model=next((Path(os.environ['b'])/'models').glob('Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a'))
def meta(x):
    x=x.contiguous()
    return dict(shape=list(x.shape),dtype=str(x.dtype),sha256=hashlib.sha256(x.view(torch.uint8).numpy()).hexdigest(),norm=float(x.float().norm()))
if sys.argv[2]=='disk':
    files=json.loads((model/'model.safetensors.index.json').read_bytes())['weight_map']
    names=sorted(k for k in files if k.startswith('mtp.'))
    assert len(names)==15
    out={};mapping=defaultdict(list)
    for name in names:
        k=name.replace('mtp.','model.',1).replace('model.fc','fc').replace('model.pre_fc','pre_fc').replace('.self_attn.','.')
        n=0
        for tgt,parts in [('qkv_proj',['q_proj','k_proj','v_proj']),('gate_up_proj',['gate_proj','up_proj'])]:
            for ix,key in enumerate(parts):
                if '.'+key+'.' in k:
                    k=k.replace('.'+key+'.','.'+tgt+'.');n=ix
        mapping[k].append((n,name))
    for k,els in mapping.items():
        vs=[]
        for i,name in sorted(els):
            with safe_open(model/files[name],framework='pt',device='cpu') as f:vs.append(f.get_tensor(name))
        out[k]=meta(torch.cat(vs,dim=0) if len(vs)>1 else vs[0])
    e='model.language_model.embed_tokens.weight'
    with safe_open(model/files[e],framework='pt',device='cpu') as f:em=meta(f.get_slice(e)[:32])
    doc=dict(mapping=mapping,checkpoint=out,embed_slice=em)
    (p/'disk.json').write_text(json.dumps(doc,indent=2)+'\n')
    print(len(names),len(out),out['fc.weight'],sorted(out))
else:
    doc=json.loads((p/'disk.json').read_bytes());out=doc['checkpoint']
    heads=doc['embed_slice']['sha256']
    for f in sorted(case.glob('actor-*.jsonl')):print(f.name,f.read_text().strip()[:256])
    records=[]
    for i,f in enumerate(sorted(case.glob('draft-*.jsonl'))):
        for raw in f.read_text().splitlines():
            r=json.loads(raw)
            if 'error' in r:print('error',r['error']);continue
            got=r['tensors']
            diff=[k for k in sorted(set(out)|set(got)) if out.get(k,{}).get('sha256')!=got.get(k,{}).get('sha256')]
            result=dict(process=i,phase=r['phase'],tensors=len(got),matched=len([k for k in out if k not in diff]),different=diff,
                  fc=got['fc.weight']['norm'],embed_ok=r['embed_slice']['sha256']==heads,head_ok=r['head_slice']['sha256']==heads,
                  shared=r['shared'],updates=r['updates'])
            records.append(result)
            print(i,r['phase'],result['matched'],result['fc'],result['embed_ok'],result['head_ok'],r['shared'],r['updates'],diff if i==0 else '')
    (p/'summary.json').write_text(json.dumps(records,indent=2)+'\n')
