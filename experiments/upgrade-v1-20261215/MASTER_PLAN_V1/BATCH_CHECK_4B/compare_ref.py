from pathlib import Path
import json,os
base=Path(os.environ["DATA"])
out=Path(os.environ["OUT"])
paths={"GRPO":base/"01-projection/GRPO-4B/attempt-1","CW":base/"cw-judge-d/CW-GRPO-4B/attempt-1","EG":base/"eg-d/EG-GRPO-4B/attempt-1","GiV1":Path(os.environ["w"])/"wiring227951/private/GiGPO-2"}
import numpy as np,sys
from collections import defaultdict,Counter
sys.path.insert(0,str(out/'private/baseline_check'))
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
fixture=dict(K=2,T=1,first_turn={0:None,1:None},R=1.,excluded=False)
for n in [0,1,3]:
    g=[dict(fixture,excluded=i>=n) for i in range(8)]
    a=eg(g)
    assert all(a[i]==[0.] for i in range(n,8))
    if n==1:assert a[0]==[1/(1+ref.EPS)]
def gi(group):
    # Reconstruct each unique trajectory first, then restore copies in actual batch order.
    bytraj=defaultdict(dict)
    for r in group:bytraj[r['traj_uid']][r['rollout_round']]=r['environment_reward']
    ret={}
    for uid,pairs in bytraj.items():
        rounds=sorted(pairs)
        ret[uid]=dict(zip(rounds,ref._disc([pairs[t] for t in rounds],.95)))
    rows=[dict(R=r['episode_reward'],states=[r['anchor_state']],valid=[r['action_valid']],step_r=[ret[r['traj_uid']][r['rollout_round']]]) for r in group]
    return ref.gigpo_code(rows,invalid_coef=.01,gamma=.95,omega=1.,mode='mean_std_norm',cross_steps=True,sim=True,thresh=.9)
results={}
for k,p in paths.items():
    folder=out/'private'/k
    data=json.loads((folder/'rows.json').read_bytes())
    byq=defaultdict(list)
    for i,row in enumerate(data):byq[row['uid']].append(i)
    if k=='CW':
        saved=json.loads((p/'cw-advantage-input.json').read_bytes())
        max_contribution=0.
    diffs=[]
    for u,idx in byq.items():
        members=[data[i] for i in idx]
        if k=='GiV1':adv=ret=gi(members)
        if k=='EG':
            batch=[dict(R=a['outcome'],K=a['K'],T=a['turns'],first_turn=dict(enumerate(a['first'])),excluded=bool(a['exclusion']),malformed=a['malformed'],final_no_tool=a.get('summary',False)) for a in (m['eg_annotation'] for m in members)]
            adv=ret=eg(batch)
        if k in ('GRPO','CW'):
            batch=[dict(R=r['em_score'],T=len(r['bounds'])) for r in members]
            if k=='CW':
                for i,s,r in zip(idx,batch,members):
                    assert saved['index'][i]==u and saved['outcome_rewards'][i]==s['R']
                    pos=r['native_round_last_token_indices']
                    actual=np.array(saved['contribution_tensor'][i])
                    assert np.count_nonzero(actual)==np.count_nonzero(actual[pos])
                    raw=np.array(r['judge_p'])
                    expected=raw/max(1e-6,sum(raw)) if len(pos)>1 else np.zeros_like(raw)
                    max_contribution=max(max_contribution,float(abs(expected-actual[pos]).max()))
                    s['p']=actual[pos].tolist()
            ret=ref.grpo(batch)
            adv=ret if k=='GRPO' else ref.cw_grpo_code(batch,gamma=100.)
        for i,r,v,y in zip(idx,members,adv,ret,strict=True):
            vals={'row':i}
            with np.load(folder/f'{i}.npz') as t:
                if k=='CW':assert np.array_equal(t['response_mask'],saved['eos_mask'][i])
                for name,refv in (('advantages',v),('returns',y)):
                    refarr=np.zeros_like(t[name],dtype=np.float64)
                    for (st,en),val in zip(r['bounds'],refv,strict=True):refarr[st:en]=val
                    vals[name]=float(abs(refarr-t[name]).max())
            diffs.append(vals)
    results[k]=dict(n=len(diffs),questions=len(byq),max_adv=max(d['advantages'] for d in diffs),max_ret=max(d['returns'] for d in diffs))
    if k=='CW':results[k]['max_normalized_p_diff']=max_contribution
    print(k,results[k])
    results[k]['per_row']=sorted(diffs,key=lambda d:d['row'])
(out/'REF_V2.json').write_text(json.dumps(results,indent=1)+'\n')
