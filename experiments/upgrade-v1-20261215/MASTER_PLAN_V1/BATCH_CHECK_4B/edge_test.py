import os, json, sys, torch, numpy as np
from types import SimpleNamespace
from pathlib import Path
from eg_edges import apply_edge,apply_reward,local_scale,evaluate
from verl.trainer.ppo.eg_recipe import policy_loss,score
from verl import DataProto
torch.set_num_threads(1)
torch.manual_seed(7)
result=[]
def run(eligible):
    n=len(eligible)
    masks=torch.tensor([[1,1,0,1,1,1],[1,0,0,1,1,0]]*(n//2))
    a=[dict(qid=i//4,K=2,turns=2,first=[2,None],malformed=False,outcome=float(i%2),exclusion=None if val else 'timeout') for i,val in enumerate(eligible)]
    q=[x['qid'] for x in a]
    data=DataProto.from_dict(tensors={'response_mask':masks},non_tensors={'eg_annotation':np.array(a,dtype=object),'uid':np.array(q)})
    reward,_=apply_reward(data)
    apply_edge(data)
    v=data.batch['advantages'].double()
    mask=data.batch['response_mask'].bool()
    assert not mask[~eligible].any() and not v[~eligible].any() and not reward[~eligible].any()
    obs=evaluate(a)
    expected=torch.zeros_like(v)
    for k in sorted(set(q)):
        idx=[i for i,x in enumerate(q) if x==k and eligible[i]]
        if not idx:continue
        if len(idx)==1:
            # two steps in the last fallback pool with returns 0.475 and 0.5
            value=a[idx[0]]['outcome']/(1+1e-6)
            advantages=[[value-.5/2**.5,value+.5/2**.5]]
        else:advantages=[item["advantages"] for item in score([a[i] for i in idx])]
        for i,(first,last) in zip(idx,advantages):
            expected[i,:2]=first
            expected[i,3:]=last
    expected=expected.float().double()*masks
    assert torch.allclose(expected,v,atol=1e-7)
    x=(torch.randn(n,6,dtype=torch.float64)*.05).requires_grad_()
    old=torch.zeros_like(x)
    w=local_scale(mask,"cpu")
    policy=x.sum()*0
    for i in range(n):
        if mask[i].any():
            policy+=w*policy_loss(old[i:i+1],x[i:i+1],v[i:i+1],mask[i:i+1],
                            "seq-mean-token-mean",SimpleNamespace(clip_ratio=.2))[0]
    ratio=x.exp()
    actual=-torch.minimum(ratio*expected,ratio.clamp(.8,1.2)*expected).sum(-1)/masks.sum(-1)
    hand=actual[eligible].mean() if eligible.any() else x.sum()*0
    dx=torch.autograd.grad(policy,x)[0]
    ref=torch.autograd.grad(hand,x)[0]
    torch.testing.assert_close(dx,ref)
    torch.testing.assert_close(policy,hand)
    result.append(dict(valid=eligible.tolist(),loss=policy.item(),loss_abs=abs((hand-policy).item()),gradient_max_abs=float((dx-ref).abs().max())))
for flag in [[1,1,1,0,1,1,1,1],[0,1,0,0,1,1,1,1],[0,0,0,0,1,1,1,1],[0]*8]:
    run(torch.tensor(flag,dtype=torch.bool))
print([(r['loss_abs'],r['gradient_max_abs']) for r in result])
(Path(os.environ['OUT'])/'EG_EXCLUDE.json').write_text(json.dumps(result,indent=2)+'\n')
