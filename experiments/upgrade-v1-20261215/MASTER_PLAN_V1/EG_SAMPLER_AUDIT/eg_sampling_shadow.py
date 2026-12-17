"""Diagnostic-only log probabilities. Never feed these values to actor loss or advantages."""
import torch
from contextvars import ContextVar
from contextlib import contextmanager
from pathlib import Path
import json,os
_current=ContextVar('eg_check_only',default=None)

def attach_turns(batch,config):
    if config.algorithm.adv_estimator!='eg-grpo':return
    r=config.actor_rollout_ref.rollout
    assert r.temperature==1 and r.presence_penalty==1.1 and r.top_p==0.95 and r.top_k==20
    data=batch.batch
    spans=torch.zeros_like(data['responses'],dtype=torch.int32)
    for i,row in enumerate(batch.non_tensor_batch['sampled_rollout_audit']):
        for turn,s in enumerate(row['rounds'],1):
            a=s['offset']
            spans[i,a:a+s['sampled']]=turn
    assert torch.equal(spans.ne(0),data['response_mask'].bool())
    data['eg_check_turn']=spans

@contextmanager
def observe(micro,collector):
    spans=micro.get('eg_check_turn')
    if spans is None:
        yield
        return
    assert not torch.is_grad_enabled() and spans.shape[0]==1
    keep=micro['attention_mask'][0].bool()
    # Logit row j predicts target j+1. Only actual assistant targets enter this audit.
    target=torch.zeros_like(micro['input_ids'][0],dtype=torch.int32)
    target[-spans.size(1):]=spans[0]
    turns=target[keep].roll(-1)
    assert int(turns[-1])==0 and (turns>0).sum()==(spans>0).sum()
    state=Shadow(turns,micro['input_ids'][0,keep].roll(-1))
    h=_current.set(state)
    try:
        yield
        values=state.finish()
        packed=torch.zeros_like(spans,dtype=torch.float32)
        packed[spans>0]=values
        collector.append(packed)
    finally:
        _current.reset(h)

class Shadow:
    def __init__(self,turns,ids):
        self.ids=ids
        self.offset=0
        self.runs=[]
        self.pieces=[]
        ts=turns.cpu().tolist()
        # First occurrence map for each independent SGLang request. History, tools and padding are excluded.
        ids_cpu=ids.cpu().tolist()
        start=0
        while start<len(ts):
            end=start+1
            while end<len(ts) and ts[end]==ts[start]:end+=1
            if ts[start]:
                seen={}
                for k in range(start,end):seen.setdefault(ids_cpu[k],k)
                self.runs.append((start,end,torch.tensor(list(seen),device=ids.device),torch.tensor(list(seen.values()),device=ids.device)))
            start=end
        self.expected=sum(y-x for x,y,*_ in self.runs)

    def update(self,logits,labels):
        assert not torch.is_grad_enabled() and logits.shape[0]==1
        end=self.offset+logits.size(1)
        assert torch.equal(labels[0],self.ids[self.offset:end])
        for a,b,vocab,first in self.runs:
            last=min(b,end)
            for pos in range(max(a,self.offset),last,64):
                stop=min(pos+64,last)
                block=logits[0,pos-self.offset:stop-self.offset].to(dtype=torch.float32,copy=True)
                seen=first.unsqueeze(0)<torch.arange(pos,stop,device=block.device).unsqueeze(1)
                # Subtract once, regardless of how often an ID already occurred.
                block[:,vocab]-=seen.float()*1.1
                target=self.ids[pos:stop].long()
                lp=torch.log_softmax(block,dim=-1).gather(1,target[:,None]).squeeze(1)
                self.pieces.append(lp)
        self.offset=end

    def finish(self):
        assert self.offset==self.ids.numel()
        v=torch.cat(self.pieces) if self.pieces else self.ids.new_empty((0,),dtype=torch.float32)
        assert len(v)==self.expected and torch.isfinite(v).all()
        return v

def observe_logits(logits,labels):
    state=_current.get()
    if state is not None:state.update(logits,labels)

def check_values(batch,report):
    data=batch.batch
    if 'eg_check_turn' not in data.keys():return
    from go2_measure import masked_stats
    mask=data['response_mask'].bool()
    assert torch.equal(mask,data['eg_check_turn']>0)
    samp=data['sampled_inference_log_probs']
    old=data['old_log_probs']
    shadow=data['eg_check_logp']
    raw=(samp.double()-old.double()).abs()
    aligned=(samp.double()-shadow.double()).abs()
    seen=torch.zeros_like(mask)
    starts=torch.zeros_like(mask)
    for i,row in enumerate(batch.non_tensor_batch['sampled_rollout_audit']):
        for r in row['rounds']:
            a=r['offset'];b=a+r['sampled']
            if a==b:continue
            starts[i,a]=True
            ids=set()
            flags=[]
            for t in data['responses'][i,a:b].tolist():
                flags.append(t in ids)
                ids.add(t)
            seen[i,a:b]=torch.tensor(flags)
    def stats(m):
        return dict(n=int(m.sum()),raw=masked_stats(raw[m]),aligned=masked_stats(aligned[m]))
    diagnostic=dict(all=stats(mask),seen=stats(mask&seen),new=stats(mask&~seen),first=stats(starts))
    diagnostic['rows']=[dict(row=i,n=int(m.sum()),raw=masked_stats(raw[i,m]),aligned=masked_stats(aligned[i,m])) for i,m in enumerate(mask)]
    report['raw_accepted']=report['raw_diagnostics']['accepted']
    report['comparison']='presence_1.1_before_top_k_top_p'
    report['eg_comparison']=diagnostic
    adj=diagnostic['all']['aligned']
    assert report['accepted']==(adj['mean']<=.03 and adj['p95']<=.15)
    del data['eg_check_turn']
    del data['eg_check_logp']
