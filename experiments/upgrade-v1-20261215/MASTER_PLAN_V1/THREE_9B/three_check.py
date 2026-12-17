"""Independent offline reference comparison. No calls to a training estimator."""
import hashlib, json, os, sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
p=Path(os.environ['P'])
root=Path(os.environ['OUT'])
location=p/'BATCH_CHECK_4B/private/baseline_check'
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as g:
    while data:=g.read(2**20):h.update(data)
 return h.hexdigest()
assert digest(location/'ref_baselines.py')=='ce510db7078923ba44891681bac7fa134814c930712eabbb39e1603240d388e0'
sys.path.insert(0,str(location))
import ref_baselines as ref
def eg(group):
    valid=[i for i,x in enumerate(group) if not x['excluded']]
    adv=[[0.]*x['T'] for x in group]
    if valid:
        kept=[group[i] for i in valid]
        calc=ref.eg_grpo(kept,M1=4,gamma=.95,w=.5,C=5.,eps=0,ddof=1,sentinel='always',sentinel_size=1)
        for i,values in zip(valid,calc):
            if len(valid)==1:
                r=group[i]['R']
                values=[a-r+r/(1+ref.EPS) for a in values]
            adv[i]=values
    return adv
def read(path):return json.loads(path.read_bytes())
def mx(x):return float(np.abs(x).max(initial=0))
def verify(case,method,step):
 d=case/f'before-{step}'
 assert int((d/'DONE').read_text())==128
 meta=read(d/'meta.json')
 groups=defaultdict(list)
 for i,r in enumerate(meta):groups[r['uid']].append(i)
 assert len(groups)==16 and all(len(a)==8 for a in groups.values())
 if method=='CW-GRPO':
    if step==1:
        saved=read(case/'cw-advantage-input.json')
        for i,r in enumerate(meta):assert r['uid']==saved['index'][i]
    else:
        import torch
        saved=torch.load(case/'cw-advantage-step2.pt',weights_only=True,map_location="cpu")
        assert [[i for i,g in enumerate(saved['index']) if g==k] for k in range(16)]==list(groups.values())
 cw_diff=0.; counts=Counter(); flags=[]; ends=Counter(); rows=[];target=0
 for f in sorted(d.glob('tokens-*.npz')):
    lo=int(f.stem.split('-')[-1])
    with np.load(f) as z:
        tensors={name:z[name] for name in z.files if name not in ('position_ids','input_ids','ref_log_prob')}
    for offset in range(len(tensors['responses'])):
        i=lo+offset;assert i==len(rows)
        r=meta[i];t={k:a[offset] for k,a in tensors.items()}
        mask=t['response_mask'].astype(bool)
        ids=t['responses'];lp=t['sampled_inference_log_probs'];old=t['old_log_probs']
        att=t['attention_mask'][-len(ids):].astype(bool)
        spans=[(x['offset'],x['offset']+x['sampled']) for x in r['audit']['rounds']]
        native=np.zeros_like(mask)
        for a,b in spans:
            assert 0<=a<b<=len(ids) and not native[a:b].any()
            native[a:b]=True
            ends[int(ids[b-1])]+=1
        ann=r['eg']
        excluded=bool(ann and ann.get('exclusion'))
        expected=native if not excluded else np.zeros_like(native)
        counts.update(rows=1,rounds=len(spans),sampled=int(native.sum()),excluded=int(excluded),mask=int(mask.sum()))
        pad=ids==248044; one=lp==-1; sentinel=old==-1; after=np.r_[False,ids[:-1]==248046]
        for k,x in dict(extra=mask&~expected,missing=expected&~mask,attention_zero=mask&~att,
            post_end=mask&after,pad=mask&pad,sampled_minus1=mask&one,old_minus1=mask&sentinel,
            either=mask&(pad|one),both=mask&pad&one,masked_reward=(~mask)&(t['token_level_rewards']!=0)).items():
            counts[k]+=int(x.sum())
        for j in np.flatnonzero(mask&(pad|one|sentinel|after|~att)| (mask!=expected)):
            flags.append(dict(row=i,idx=int(j),id=int(ids[j]),prev=int(ids[j-1]) if j else None,sample=float(lp[j]),old=float(old[j]),native=bool(native[j]),mask=bool(mask[j]),end=any(b==j+1 for a,b in spans)))
        if method=='EG-GRPO':
            assert np.array_equal(t['eg_sampling_mask'].astype(bool),native)
            assert ann['turns']==len(spans)
            item=dict(R=ann['outcome'],T=len(spans),first_turn=dict(enumerate(ann['first'])),K=ann['K'],
              malformed=ann['malformed'],excluded=excluded,final_no_tool=ann.get('summary',False))
        else:
            item=dict(R=float(t['token_level_rewards'].sum()),T=len(spans))
        if method=='CW-GRPO':
            item['R']=float(saved['outcome_rewards'][i])
            assert item['R']==float(r['answer_reward'])
            c=np.asarray(saved['contribution_tensor'][i])
            pos=np.flatnonzero(t['round_last_token_mask'])
            assert len(pos)==len(spans) and np.array_equal(saved['eos_mask'][i],mask)
            assert np.count_nonzero(c)==np.count_nonzero(c[pos])
            raw=np.asarray([j['retrieval_reward']*j['thinking_reward'] for j in r['judge_results']])
            exp=raw/max(1e-6,sum(raw)) if len(pos)>1 else np.zeros_like(raw)
            cw_diff=max(cw_diff,mx(c[pos]-exp))
            item['p']=c[pos].tolist()
        target+=int(item['R']>0)
        rows.append((spans,item,t['advantages'],t['returns']))
 diffs=[]
 for members in groups.values():
    batch=[rows[i][1] for i in members]
    if method=='EG-GRPO':ad=ret=eg(batch)
    else:
        ret=ref.grpo(batch)
        ad=ref.cw_grpo_code(batch,gamma=100.) if method=='CW-GRPO' else ret
    for i,av,rv in zip(members,ad,ret,strict=True):
        spans,item,a,b=rows[i]
        vals={'row':i}
        for k,actual,expect in [('adv',a,av),('ret',b,rv)]:
            pred=np.zeros_like(actual,dtype=np.float64)
            for (st,en),val in zip(spans,expect,strict=True):pred[st:en]=val
            vals[k]=mx(pred-actual)
            vals[k+'_outside']=int(np.count_nonzero(actual[pred==0]))
        diffs.append(vals)
 result=dict(method=method,step=step,rows=len(diffs),positive=target,counts=counts,end_ids=ends,flags=flags,
   normalized_contribution_max_error=cw_diff if method=='CW-GRPO' else None,
   max_adv=max(x['adv'] for x in diffs),max_return=max(x['ret'] for x in diffs),
   adv_nonzero_on_expected_zero=sum(x['adv_outside'] for x in diffs),
   return_nonzero_on_expected_zero=sum(x['ret_outside'] for x in diffs))
 print(json.dumps(result)[:1040],flush=True)
 result['per_row']=sorted(diffs,key=lambda x:x['row'])
 result['sha256']={f.name:digest(f) for f in sorted(d.glob('*')) if f.is_file() and f.name!='CHECKED'}
 (root/f'{method}-{step}-B.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':verify(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
