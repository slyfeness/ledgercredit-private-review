"""EG-GRPO algorithm adapter. Input attribution must come from an approved provider."""
from collections import defaultdict
from statistics import mean,stdev
from typing import Protocol

class EvidenceProvider(Protocol):
    def claims(self, qid): ...
    def earliest_citations(self, claims, numbered_blocks): ...
    def outcome(self, qid, answer): ...

def first_turns(claims, citation_turns, attribution):
    if not claims or len(set(claims))!=len(claims) or set(attribution)!=set(claims):
        raise ValueError('explicit evidence identifiers and attributions required')
    return [None if attribution[c] is None else citation_turns[attribution[c]] for c in claims]

def z(x,xs):
    if len(xs)<2:raise ValueError('normalization group too small')
    sd=stdev(xs)
    return (x-mean(xs))/sd if sd else 0.

def score(rows,m1=4):
    if m1<2:raise ValueError('M1')
    pools=defaultdict(list)
    outcomes=defaultdict(list)
    size={}
    result=[]
    for a in rows:
        if a.get('timeout') or a.get('tool_failure'):
            result.append(None)
            continue
        q,K,T,f=a['qid'],a['K'],a['turns'],a['first']
        if K<=0 or T<=0 or len(f)!=K or size.setdefault(q,K)!=K:raise ValueError('inconsistent K or T')
        if any(x is not None and (type(x)!=int or not 1<=x<=T) for x in f):raise ValueError('first turn')
        r=[];states=[];delta=[]
        for t in range(1,T+1):
            s=tuple(i for i,x in enumerate(f) if x is not None and x<t)
            if t==T and a.get('summary'):s=('SUMMARY STEP',)
            states.append(s)
            delta.append([i for i,x in enumerate(f) if x==t])
            r.append(len(delta[-1])/K)
        coverage=sum(r)
        if a['malformed']:r[-1]=-1.
        ret=r.copy()
        for j in range(T-2,-1,-1):
            if j==T-2 and r[-1]<0:continue
            ret[j]+=.95*ret[j+1]
        outcomes[q].append(a['outcome'])
        for s,v in zip(states,ret):
            for key in [(q,1,s),(q,2,len(s)),(q,3)]:pools[key].append(v)
        result.append(dict(r=r,states=states,delta=delta,returns=ret,coverage=coverage))
    for a,r in zip(rows,result):
        if r is None:continue
        q=a['qid']
        at=z(a['outcome'],outcomes[q])
        r.update(trajectory=at,levels=[],step=[],advantages=[])
        for s,v in zip(r['states'],r['returns']):
            for key in [(q,1,s),(q,2,len(s)),(q,3)]:
                if len(pools[key]) >= (2 if key[1]==3 else m1):break
            step=z(v,pools[key])
            r['levels'].append(key[1])
            r['step'].append(step)
            r['advantages'].append(at+.5*max(-5.,min(5.,step)))
    return result

def apply(data):
    """veRL DataProto. Split by native action mask, never assign observation tokens."""
    import torch
    rows=data.non_tensor_batch['eg_annotation']
    mask=data.batch['response_mask'].bool()
    uid=data.non_tensor_batch['uid']
    if len(rows)!=len(mask) or any(a['qid']!=q for q,a in zip(uid,rows)):
        raise ValueError('annotation batch mismatch')
    values=score(rows)
    adv=torch.zeros_like(mask,dtype=torch.float32)
    for i,obj in enumerate(values):
        if obj is None:
            raise ValueError('remove timeout / tool failures before policy update')
        active=mask[i]
        starts=active & ~torch.cat([active.new_zeros(1),active[:-1]])
        if int(starts.sum())!=len(obj['advantages']):raise ValueError('turn alignment')
        adv[i,active]=adv.new_tensor(obj['advantages'])[starts.long().cumsum(0)[active]-1]
    data.batch['advantages']=adv
    data.batch['returns']=adv.clone()
    return data


def reward(data):
    """Only consume externally supplied outcomes and first-support annotations."""
    import torch
    if 'eg_annotation' not in data.non_tensor_batch:
        raise RuntimeError('EG provider not configured. No implicit fallback reward.')
    rows=data.non_tensor_batch['eg_annotation']
    mask=data.batch['response_mask'].bool()
    if len(rows)!=len(mask):raise ValueError('missing rows')
    tensor=torch.zeros_like(mask,dtype=torch.float32)
    for i,row in enumerate(rows):
        if row.get('timeout') or row.get('tool_failure'):raise ValueError('exclude failed rollout')
        tensor[i,torch.where(mask[i])[0][-1]]=row['outcome']
    return tensor,{}

def policy_loss(old_log_prob,log_prob,advantages,response_mask,loss_agg_mode,config,rollout_is_weights=None):
    """Paper (15)-(16): per-trajectory decision-token means, then batch mean."""
    import torch
    if rollout_is_weights is not None or loss_agg_mode!='seq-mean-token-mean':
        raise ValueError('EG loss requires unweighted sequence means')
    ratio=(log_prob-old_log_prob).exp()
    eps=config.clip_ratio
    keep=response_mask.bool()
    n=keep.sum(-1)
    if torch.any(n==0):raise ValueError('missing decision tokens')
    gain=torch.minimum(ratio*advantages,ratio.clamp(1-eps,1+eps)*advantages)
    loss=-(gain.masked_fill(~keep,0).sum(-1)/n).mean()
    return loss,{'actor/pg_clipfrac':((ratio[keep]-1).abs()>eps).float().mean().item()}
