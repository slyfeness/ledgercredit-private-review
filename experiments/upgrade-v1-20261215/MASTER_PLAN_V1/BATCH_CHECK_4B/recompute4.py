from pathlib import Path
import json,os
base=Path(os.environ["DATA"])
out=Path(os.environ["OUT"])
paths={"GRPO":base/"01-projection/GRPO-4B/attempt-1","CW":base/"cw-judge-d/CW-GRPO-4B/attempt-1","EG":base/"eg-d/EG-GRPO-4B/attempt-1","GiV1":Path(os.environ["w"])/"wiring227951/private/GiGPO-2"}
from collections import defaultdict,Counter
from difflib import SequenceMatcher
import numpy as np
def stat(a):
 return dict(n=len(a),mean=float(np.mean(a)),median=float(np.median(a)),p95=float(np.percentile(a,95)),max=int(max(a)),zero=sum(x==0 for x in a),lt20=sum(x<20 for x in a))
def summary(turns):
 return dict(thinking=stat([x['think_length'] for x in turns]),turn=stat([x['generated'] for x in turns]),blank=sum(x['blank'] for x in turns),closed=Counter(x['closes'] for x in turns),prefill=Counter(x['prefix'] for x in turns))
def z(x,p,zero=False,eps=1e-6):
 if len(p)==1:return 0. if zero else x/(1+eps)
 sd=np.std(p,ddof=1)
 return 0. if sd==0 else (x-np.mean(p))/(sd+eps)
def normalize(groups,values,**kw):
 p=defaultdict(list)
 for g,v in zip(groups,values):p[g].append(v)
 return [z(x,p[g],**kw) for g,x in zip(groups,values)]
def eg(data,report):
 pools=defaultdict(list);obs=[];y=[];q=[]
 for j,row in enumerate(data):
    e=row['eg_annotation']
    assert not e['exclusion'] and not e.get('summary') and e['turns']==len(row['bounds'])
    q.append(row['uid']);y.append(e['outcome'])
    first=e['first'];assert len(first)==e['K']
    freq=Counter(t for t in first if t is not None)
    T=e['turns']
    for t in range(1,T+1):
        known=frozenset(i for i,v in enumerate(first) if v is not None and v<t)
        reward=sum(freq[u]/len(first)*(.95**(u-t)) for u in range(t,T+1))
        assert not e['malformed']
        ids=((q[-1],known),(q[-1],len(known)),(q[-1],))
        obs.append((j,ids,reward))
        for key in ids:pools[key].append(reward)
 traj=normalize(q,y,eps=0.)
 adv=[[] for _ in data];depths=Counter();delta=[]
 for j,keys,v in obs:
    level=next(i for i,n in enumerate((4,4,2)) if len(pools[keys[i]])>=n)
    step=z(v,pools[keys[level]],eps=0.)
    depths[level+1]+=1
    delta.append(abs(v-data[j]['eg_step_scores']['returns'][len(adv[j])]))
    adv[j].append(traj[j]+.5*min(5.,max(-5.,step)))
 report.update(levels=depths,discounted_return_max_diff=max(delta))
 return adv,adv
def gi(data,report):
 pools=defaultdict(list); group=[]; steps=[];eps=[]
 for i,r in enumerate(data):
    loc=r['anchor_state']; q=r['uid']
    for rep,cluster in pools[q]:
        if SequenceMatcher(None,loc,rep).ratio()>=.9:break
    else:
        cluster=i
        pools[q].append((loc,i))
    group.append(cluster)
    invalid=.01*int(not r['action_valid'])
    steps.append(sum(b['environment_reward']*(.95**(b['rollout_round']-r['rollout_round'])) for b in {item['rollout_round']:item for item in data if item['traj_uid']==r['traj_uid']}.values() if b['traj_uid']==r['traj_uid'] and b['rollout_round']>=r['rollout_round'])-invalid)
    eps.append(r['episode_reward']-invalid)
 anchor=[r['anchor_group_uid'] for r in data]
 err=sum((group[i]==group[j])!=(anchor[i]==anchor[j]) for i in range(len(data)) for j in range(i))
 report.update(anchor_pair_mismatches=err,step_reward_max_diff=max(abs(a-b['step_rewards']) for a,b in zip(steps,data)),episode_reward_max_diff=max(abs(a-b['reward']) for a,b in zip(eps,data)))
 ep=normalize([r['uid'] for r in data],eps)
 st=normalize(group,steps,zero=True)
 adv=[[a+b] for a,b in zip(ep,st)]
 return adv,adv
def grpo(data,cw):
 base_adv=normalize([r['uid'] for r in data],[r['em_score'] for r in data])
 ret=[[v]*len(row['bounds']) for v,row in zip(base_adv,data)]
 if not cw:return ret,ret
 adv=[]
 for row,v in zip(data,base_adv):
    ps=row['judge_p']; m=len(ps)-1
    assert m+1==len(row['bounds'])
    prefix=[v]*m if v<0 else [v*m*p/max(1e-6,sum(ps)) for p in ps[:-1]]
    adv.append(prefix+[v])
 return adv,ret
stats={};reasoning={}
for k in paths:
 p=out/'private'/k
 rows=json.loads((p/'rows.json').read_bytes())
 result=stats[k]=dict(rows=len(rows),source=str(paths[k].relative_to(os.environ['w'])),tokens=0,active=0,mask_errors=0)
 if k!='GiV1':
    turns=json.loads((out/(k+'_THINK.json')).read_bytes())
    reasoning[k]={n:summary([x for x in turns if fn(x)]) for n,fn in [('all',lambda x:True),('first',lambda x:x['turn']==1),('later',lambda x:x['turn']>1)]}
    reasoning[k]['exceptions']=[x for x in turns if x['closes']!=1]
 if k=='GiV1':adv,ret=gi(rows,result)
 elif k=='EG':adv,ret=eg(rows,result)
 else:adv,ret=grpo(rows,k=='CW')
 for i,row in enumerate(rows):
    with np.load(p/f'{i}.npz') as saved:
        resp=saved['responses']; mask=saved['response_mask']
        spans=row['bounds']
        if k!='GiV1':
            ends=row['native_round_last_token_indices']
            assert [b-1 for a,b in spans]==ends
            independent=np.zeros_like(mask)
            boundary=np.array([248046,198,248045,74455,198,248068,198])
            starts=[0]+[j+7 for j in np.flatnonzero(resp==248046) if np.array_equal(resp[j:j+7],boundary)]
            stops=np.flatnonzero((resp==248044)|(resp==248046))
            for start in starts:
                end=stops[np.searchsorted(stops,start)]
                independent[start:end+1]=1
            result['mask_errors']+=int(np.count_nonzero(independent!=mask))
        else:
            result['mask_errors']+=int(np.count_nonzero(mask!=(np.arange(len(resp))<=(np.flatnonzero((resp==248046)|(resp==248044)).tolist()+[len(resp)-1])[0])))
        result['tokens']+=len(resp);result['active']+=int(mask.sum())
        for field,expected in [('advantages',adv[i]),('returns',ret[i])]:
            vec=np.zeros(len(resp))
            for (a,b),v in zip(spans,expected,strict=True):vec[a:b]=v
            delta=np.abs(vec-saved[field])
            diff=result.setdefault(field,dict(max=0,abs_sum=0,nonzero_outside=0))
            diff['max']=max(diff['max'],float(delta.max()))
            diff['abs_sum']+=float(delta.sum())
            diff['nonzero_outside']+=int(np.count_nonzero(saved[field][mask==0]))
 print(k,result,flush=True)
for f,info in [('INDEPENDENT.json',stats),('THINK.json',reasoning)]:
 (out/f).write_text(json.dumps(info,allow_nan=False,indent=2)+'\n')
