"""Read-only recomputation on the actual GiGPO export, no solver calls."""
import json, os, sys, hashlib
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np

base=Path(os.environ["P"])/'BATCH_CHECK_4B/private/baseline_check'
assert hashlib.sha256((base/'ref_baselines.py').read_bytes()).hexdigest()=='ce510db7078923ba44891681bac7fa134814c930712eabbb39e1603240d388e0'
sys.path.insert(0,str(base))
import ref_baselines as ref
def check(path,step,expected=(128,16)):
    pre=path/f'before-{step}'
    def log(n):
        return next(r for r in map(json.loads,(path/n).read_text().splitlines()) if r['step']==step)
    real=log('gi-shape.jsonl')['real']
    order=sum(log('gi-dp-order.jsonl')['groups'],[])
    rows=int((pre/'DONE').read_text())
    assert sorted(order)==list(range(rows))
    meta=json.loads((pre/'rows.json').read_bytes())
    def col(n):return np.asarray(meta[n]).reshape(rows).tolist()
    uid,tr,turn,valid,episode,rew,anchor,assigned=map(col,['uid','traj_uid','wire_round','is_action_valid','episode_rewards','rewards','anchor_obs','groups'])
    trajs=defaultdict(dict); qids=defaultdict(list)
    for i in range(rows):
        qids[uid[i]].append(i)
        if order[i]<real: 
            assert turn[i] not in trajs[tr[i]]
            trajs[tr[i]][turn[i]]=i
    ret={}; collapsed=[]
    for name,rec in trajs.items():
        a=[rec[j+1] for j in range(len(rec))]
        values=[rew[j] for j in a]
        ret[name]=ref._disc(values,.95)
        collapsed.append(abs(sum(values)-episode[a[0]]))
    assert (len(trajs),len(qids))==expected
    copies=[i for i in range(rows) if order[i]>=real]
    original={i:trajs[tr[i]][turn[i]] for i in copies}
    for i,o in original.items():
        assert all(x[i]==x[o] for x in (uid,turn,anchor,rew,episode,valid))
    penalty=np.asarray([0. if x else .01 for x in valid])
    target=np.asarray([ret[tr[i]][turn[i]-1] for i in range(rows)])
    expected=np.zeros(rows)
    clusters=[]
    for u,idx in qids.items():
        group=[dict(R=episode[i],states=[anchor[i]],valid=[valid[i]],step_r=[target[i]]) for i in idx]
        expected[idx]=np.ravel(ref.gigpo_code(group,invalid_coef=.01,gamma=.95,omega=1.,mode='mean_std_norm',cross_steps=True,sim=True,thresh=.9))
        clusters.extend((i,(u,j)) for i,j in zip(idx,ref._cluster([anchor[i] for i in idx],True,.9)))
    misses=sum((a==b)!=(assigned[i]==assigned[j]) for i,a in clusters for j,b in clusters if i<j)
    files=sorted(pre.glob('part-*.npz'))
    pieces=defaultdict(list)
    for f in files:
        with np.load(f) as z:
            for k in z.files:pieces[k].append(z[k])
    t={k:np.concatenate(v) for k,v in pieces.items()}
    n=t['native_sample_lengths'].reshape(-1)
    m=t['response_mask'].astype(bool)
    exp=np.arange(m.shape[1])[None,:]<n[:,None]
    ids=t['responses']; native=t['native_sample_ids']
    lp=t['rollout_log_probs']; old=t['old_log_probs']
    pad=ids==248044; special=lp==-1
    after=np.pad(ids[:,:-1]==248046,((0,0),(1,0)))
    loc=np.nonzero(m&(pad|special|(old==-1)|after))
    suspicious=[dict(row=int(i),turn=turn[i],idx=int(j),id=int(ids[i,j]),prev=int(ids[i,j-1]) if j else None,lp=float(lp[i,j]),old=float(old[i,j]),inside_native=bool(exp[i,j]),last=bool(j==n[i]-1)) for i,j in zip(*loc)]
    assert n.min()>0
    counts={k:int(v.sum()) for k,v in dict(mask=m,outside=m&~exp,missing=exp&~m,
         mismatched_id=exp&(ids!=native),attention_mismatch=exp!=t['attention'].astype(bool),
         pad=m&pad,minus1=m&special,either=m&(pad|special),both=m&pad&special,old_minus1=m&(old==-1),after_eos=m&after).items()}
    colidx=np.arange(rows)
    terminal=np.zeros_like(lp,dtype='float64')
    terminal[colidx,n-1]=np.asarray(episode)-penalty
    def maximum(x):return float(np.max(np.abs(x),initial=0))
    ans=dict(step=step,questions=len(qids),trajectories=len(trajs),rows=rows,real=real,copies=len(copies),copy_pairs=list(original.items()),
              invalid=int(np.count_nonzero(penalty)),invalid_copies=int(np.count_nonzero(penalty[copies])),
              mask_counts=counts,flagged=suspicious,anchor_pair_mismatches=misses,episode_vs_sum=max(collapsed),
              discounted_step=maximum(t['step_rewards'].reshape(-1)-target+penalty),
              score=maximum(t['token_level_scores']-terminal),reward=maximum(t['token_level_rewards']-terminal),
              nonterminal_reward_nonzero=int(np.count_nonzero(t['token_level_rewards'])-np.count_nonzero(t['token_level_rewards'][colidx,n-1])))
    for k in ['advantages','returns']:
        err=t[k]-exp*expected[:,None]
        ans[k]=dict(max=maximum(err),copied=maximum(err[copies]),invalid=maximum(err[penalty>0]),outside=maximum(t[k][~exp]),
          worst_row=int(np.argmax(np.max(np.abs(err),axis=1))))
    ans['duplicates_exact'] = all(np.array_equal(t[k][o],t[k][i]) for i,o in original.items() for k in ('responses','response_mask','step_rewards','token_level_scores','advantages','returns'))
    ans['delta']=log('delta-pre-update.jsonl')
    import torch
    def zn(x,k):
        y=torch.zeros_like(x)
        for key in dict.fromkeys(k):
            ix=[i for i,a in enumerate(k) if a==key]
            if len(ix)>1:y[ix]=(x[ix]-x[ix].mean())/(x[ix].std()+1e-6)
        return y
    # Same observed score precision and torch reductions. Groups are independently reconstructed.
    ep=zn(torch.from_numpy(t['token_level_rewards'].sum(axis=1)),uid)
    st=zn(torch.from_numpy(t['step_rewards'].reshape(-1)),[dict(clusters)[i] for i in range(rows)])
    fp=(ep+st).numpy()[:,None]*exp
    worst=ans['advantages']['worst_row']
    ans['float32_normalize']={k:maximum(fp-t[k]) for k in ['advantages','returns']}
    ans['ref_worst']=dict(row=worst,turn=int(turn[worst]),response_length=int(n[worst]),ref=float(expected[worst]),actual=float(t['advantages'][worst,0]),float32=float(fp[worst,0]))
    print(json.dumps(ans)[:1700],flush=True)
    (Path(os.environ['OUT'])/f'CHECK_B_{step}.json').write_text(json.dumps(ans,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':check(Path(sys.argv[1]),int(sys.argv[2]))
