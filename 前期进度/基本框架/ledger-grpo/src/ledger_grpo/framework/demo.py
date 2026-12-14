"""Synthetic on-policy CPU integration, not an experiment on task performance.

The small autoregressive model really samples tokens and records their actual
log probabilities. The scripted environment/semantic fixture is explicitly mock.
"""
from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
from pathlib import Path

import torch

from .core import Config,build_trace,score_group
from .training import state_digest,update


class TinyPolicy(torch.nn.Module):
    def __init__(self):
        super().__init__();self.embedding=torch.nn.Embedding(32,16)
        self.gru=torch.nn.GRU(16,24,batch_first=True);self.head=torch.nn.Linear(24,32)
    def logits(self,ids):
        hidden,_=self.gru(self.embedding(ids));return self.head(hidden)
    def forward(self,ids,positions,observe_entropy=True):
        logps=self.logits(ids).log_softmax(-1)[0,positions-1]
        selected=logps.gather(1,ids[0,positions,None]).squeeze(1)
        entropy=-(logps.exp()*logps).sum(-1)
        return selected,entropy
    def clip_grad_norm_(self,value):return torch.nn.utils.clip_grad_norm_(self.parameters(),value)
    @torch.no_grad()
    def sample(self,prompt,count):
        ids=list(prompt);tokens=[];probs=[]
        for _ in range(count):
            distribution=self.logits(torch.tensor([ids])).log_softmax(-1)[0,-1]
            token=int(torch.multinomial(distribution.exp(),1))
            ids.append(token);tokens.append(token);probs.append(float(distribution[token]))
        return tokens,probs


def synthetic_group(model,cfg):
    policy_id='tiny-'+state_digest(model);traces=[];semantics=[]
    needs=[dict(id='c1',text='synthetic attribute',question_quote='attribute')]
    for i in range(cfg.group_size):
        prompt=[1];rounds=[]
        for step in range(3):
            ids,lp=model.sample(prompt,2+(i+step)%3);text=' '.join(f'token{t}' for t in ids)
            calls=[]
            if step<2:
                calls=[dict(id=f'call{step}',name='synthetic_lookup',arguments={'query':text},
                            returned='synthetic item has attribute',return_ids=[30,31],delivered=True,doc_ids=['synthetic-document'])]
                if i%2==0 and step==0:calls.append(dict(calls[0],id='parallel',doc_ids=['synthetic-other']))
            submit=step==2 and ids[-1]%3!=0
            rd=dict(prompt_ids=list(prompt),completion_ids=ids,vllm_logprobs=lp,text=text,calls=calls,
                    answer=text if submit else None,termination='submitted' if submit else 'budget')
            rounds.append(rd);prompt=prompt+ids+[tok for c in calls for tok in c['return_ids']]
        correct=submit and rounds[-1]['completion_ids'][-1]%2==0
        trace=build_trace('synthetic-question',f'synthetic-{i}',rounds,
                    outcome=dict(correct=correct,submitted=submit,status='valid',evaluator_source='mock'),policy_id=policy_id,question='synthetic attribute')
        trace['on_policy']=True;trace['policy_state_sha256']=policy_id.removeprefix('tiny-');traces.append(trace)
        fact=dict(id='f1',need_id='c1',candidate_id='item',arrival_stage=1,
                  quote=dict(stage_id=1,field='return',call_id='call0',text='synthetic item has attribute'))
        events=[dict(id='ret',behavior_id='acquire',kind='P',phase='ret',status='founded',stage_id=1,
                     need_id='c1',candidate_id='item',fact_ids=['f1'])]
        states=[]
        adoption=rounds[1]['completion_ids'][0]%2==0
        if adoption:
            events.append(dict(id='use',behavior_id='use',kind='P',phase='use',status='founded',stage_id=2,
                 need_id='c1',candidate_id='item',fact_ids=['f1'],quote=dict(stage_id=2,field='generation',text=rounds[1]['text'])))
        events.append(dict(id='waste',behavior_id='repeat',kind='W',status='founded',stage_id=2,need_id='c1',
                           candidate_id='item',unnecessary=True,protected=False,
                           quote=dict(stage_id=2,field='generation',text=rounds[1]['text'])))
        if not correct:
            events.append(dict(id='error',behavior_id='decision',kind='E',status='founded',stage_id=2,need_id='c1',
                               candidate_id='item',damage=.2,independent=True,
                               quote=dict(stage_id=2,field='generation',text=rounds[1]['text'])))
        semantics.append(dict(source='mock',trajectory_id=trace['id'],query_id=trace['query_id'],
                    stage_verification=[dict(stage_id=s['id'],event_review='complete',state_review='complete') for s in trace['stages']],
                    fixture_version='binary-needs-demo-v1',needs=deepcopy(needs),facts=[fact],
                    events=events,states=states,rows=[dict(stage_id=s['id'],reason='synthetic protocol',target=s['text'],
                        evidence=[c['returned'] for c in s['calls']],understanding='fixed mock fixture, not semantic verification') for s in trace['stages']]))
    return traces,semantics,policy_id


def dump(path,obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def run(output,cfg=None):
    from .semantic import validate_semantics
    cfg=cfg or Config.demo();output=Path(output);output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(1);torch.manual_seed(20261204)
    model=TinyPolicy().eval();traces,semantics,policy_id=synthetic_group(model,cfg)
    for t,s in zip(traces,semantics):validate_semantics(t,s,'synthetic attribute')
    scores=score_group(traces,semantics,cfg);again=score_group(deepcopy(traces),deepcopy(semantics),cfg)
    if scores!=again:raise AssertionError('deterministic M4–M6 replay mismatch')
    optimizer=torch.optim.AdamW(model.parameters(),lr=cfg.learning_rate,weight_decay=0)
    report=update(traces,scores,model,optimizer,cfg,output=output/'training',policy_id=policy_id)
    if report['optimizer_steps_this_batch']!=1 or not report['full_parameter_state_changed']:raise AssertionError('actual update did not change parameters')
    saved=torch.load(output/'training/checkpoint.pt',weights_only=True,map_location='cpu')
    restored=TinyPolicy();restored.load_state_dict(saved['model'])
    if state_digest(restored)!=report['policy_after_sha256']:raise AssertionError('checkpoint reload mismatch')
    result=dict(schema_version=1,scope='synthetic CPU M4–M7 integration; semantic quality not evaluated',
                model='TinyPolicy GRU 32-token synthetic vocabulary',semantic_source='mock',seed=20261204,
                trajectory_count=len(traces),stage_count=sum(len(t['stages']) for t in traces),
                outcome_counts={k:sum(('C' if t['outcome']['correct'] else 'W' if t['outcome']['submitted'] else 'N')==k for t in traces) for k in ['C','W','N']},
                replay_inconsistencies=0,loo_sum=sum(scores['Ahat']),
                max_conservation_error=max(x['conservation_error'] for x in scores['M6']),
                cap_violations=sum(abs(a)>cfg.kappa*abs(base)+1e-12 for r,base in zip(scores['M6'],scores['Ahat']) for a in r['advantages']),
                tool_loss_tokens=sum(a!=0 for t,ax in zip(traces,scores['token_advantages']) for a,m in zip(ax,t['layout']['response_mask']) if not m),
                checkpoint_reload_equal=True,update=report)
    dump(output/'native_batch.json',dict(policy_id=policy_id,trajectories=traces))
    dump(output/'semantic_input.json',semantics);dump(output/'config.json',asdict(cfg))
    dump(output/'M4_M7.json',scores);dump(output/'RESULT.json',result)
    return result
