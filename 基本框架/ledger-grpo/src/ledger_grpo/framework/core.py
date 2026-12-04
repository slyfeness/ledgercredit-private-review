"""Deterministic settlement, utility and token-capacity credit allocation.

No network, tokenization or semantic model calls. Inputs are already verified
semantic events, not strings from which reward weights are guessed.
"""
from copy import deepcopy
from dataclasses import asdict, dataclass
import hashlib
import json
import math

from ledger_grpo.hf_native import native_turn_layout


def finite(value, name, low=0., high=float('inf')):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f'{name}: expected finite number in [{low}, {high}]')
    return float(value)


def native_binding(traces):
    """Only canonical native input; derived layout must be rebuilt independently."""
    fields=('id','query_id','policy_id','rounds','outcome','policy_state_sha256','question')
    rows=[{k:t.get(k) for k in fields} for t in traces]
    return hashlib.sha256(json.dumps(rows,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()


@dataclass(frozen=True)
class Config:
    group_size: int = 8
    horizon: int = 20
    rho_r: float = .5
    beta_n: float = .2
    g: float = .3
    w_max: float = .2
    psi: float = 1.
    gamma_o: float = .5
    waste_lambda: float = .05
    failure_w_scale: float = .1
    kappa: float = 3.
    epsilon: float = .2
    learning_rate: float = 1e-6
    loss_denominator: int = 512
    mode: str = 'production'
    error_strategy: str | None = None
    omission_strategy: str | None = None
    waste_strategy: str | None = None
    resource_denominator: float | None = None
    mismatch_strategy: str | None = None
    no_receiver_strategy: str | None = None

    @classmethod
    def demo(cls):
        return cls(mode='demo',error_strategy='explicit_verified',omission_strategy='explicit_verified',
                   waste_strategy='fixed_stage',mismatch_strategy='identity',no_receiver_strategy='identity')

    def validate(self):
        if type(self.group_size) is not int or self.group_size < 2: raise ValueError('group_size >= 2')
        if type(self.horizon) is not int or self.horizon < 1: raise ValueError('positive horizon')
        if type(self.loss_denominator) is not int or self.loss_denominator <= 0: raise ValueError('fixed denominator required')
        if self.mode not in {'production','demo'}:raise ValueError('invalid config mode')
        for name in ('rho_r','gamma_o','w_max','failure_w_scale'):finite(getattr(self,name),name,0,1)
        if self.gamma_o >= 1:raise ValueError('gamma_o must be below 1')
        for name in ('beta_n','g','psi','waste_lambda','learning_rate'):finite(getattr(self,name),name)
        finite(self.kappa,'kappa',1);finite(self.epsilon,'epsilon',0,1)
        for name, allowed in [('error_strategy',{'explicit_verified'}),('omission_strategy',{'explicit_verified','confirmation_share'}),
                              ('waste_strategy',{'fixed_stage','scoped_tokens'}),('mismatch_strategy',{'identity'}),
                              ('no_receiver_strategy',{'identity'})]:
            if getattr(self,name) is not None and getattr(self,name) not in allowed:raise ValueError(f'unknown {name}')
        if self.mode!='demo' and (self.mismatch_strategy=='identity' or self.no_receiver_strategy=='identity'):
            raise ValueError('identity fallback is demonstration-only until research rule is frozen')
        if self.waste_strategy=='scoped_tokens':finite(self.resource_denominator,'resource_denominator',1e-12)
        return self


def build_trace(query_id, trajectory_id, rounds, *, outcome, policy_id, horizon=20, question=None):
    """Adapt native sampled rounds without retokenizing or manufacturing units."""
    if not query_id or not trajectory_id or not policy_id:raise ValueError('stable IDs required')
    if not rounds or len(rounds)>horizon:raise ValueError('real generation rounds must be 1..H')
    if outcome.get('status') not in {'valid','unknown','infrastructure_failure'}:raise ValueError('explicit outcome status required')
    if type(outcome.get('submitted')) is not bool:raise ValueError('submitted must be boolean')
    if outcome.get('correct') is not None and type(outcome['correct']) is not bool:raise ValueError('correct must be boolean or null')
    layout=native_turn_layout({'segments':rounds})
    stages=[]
    for i,(rd,turn) in enumerate(zip(rounds,layout['turns'])):
        if any(lp>0 for lp in rd['vllm_logprobs']):raise ValueError('sampled log probabilities cannot be positive')
        calls=rd.get('calls',[]);answer=rd.get('answer')
        if not isinstance(calls,list):raise ValueError('calls must be a list')
        if answer and (calls or i!=len(rounds)-1):raise ValueError('Final must be terminal and separate from tool actions')
        if not calls and not answer and i!=len(rounds)-1:raise ValueError('unfinished generation is terminal')
        ids=[c['id'] for c in calls]
        if len(ids)!=len(set(ids)):raise ValueError('duplicate subcall ID')
        for call in calls:
            if type(call.get('delivered')) is not bool:raise ValueError('tool delivery must be explicit')
            if not isinstance(call.get('arguments'),dict):raise ValueError('raw tool arguments required')
            if any(type(t) is not int or t<0 for t in call.get('return_ids',[])):raise ValueError('native return IDs required')
        stages.append(dict(id=i+1,type='final' if answer else 'stage' if calls else 'unfinished',
                           start=turn['token_start'],end=turn['token_end'],span_index=turn['span_index'],
                           n_gen=len(rd['completion_ids']),n_ret=sum(len(c.get('return_ids',[])) for c in calls),
                           parallel=len(calls)>1,calls=deepcopy(calls),text=rd.get('text',''),answer=answer))
    if outcome['submitted']!=bool(stages[-1]['type']=='final'):raise ValueError('submission disagrees with actual Final')
    if outcome['correct'] is True and not outcome['submitted']:raise ValueError('unsubmitted cannot be correct')
    return dict(schema_version=1,query_id=query_id,id=trajectory_id,policy_id=policy_id,rounds=deepcopy(rounds),
                stages=stages,layout=layout,outcome=deepcopy(outcome),question=question,
                termination=rounds[-1].get('termination','submitted' if outcome['submitted'] else 'budget'))


def token_advantages(trace, advantages):
    if len(advantages)!=len(trace['stages']):raise ValueError('stage advantage count mismatch')
    result=[0.]*len(trace['layout']['response_mask']);visited=set()
    for stage,a in zip(trace['stages'],advantages):
        finite(a,'advantage',-float('inf'))
        for pos in range(stage['start'],stage['end']):
            if pos in visited or trace['layout']['response_mask'][pos]!=1:raise ValueError('overlap or observation in action interval')
            visited.add(pos);result[pos]=float(a)
    if len(visited)!=sum(trace['layout']['response_mask']):raise ValueError('generated token coverage mismatch')
    return result


def settle(trace, semantic, cfg):
    """M4. Current candidate state is separate from shared historical payments.

    E/O cross-label de-duplication uses a common behavior_id, E before O. W is
    separately scoped: it may coexist with P/E/O but its resource union is paid
    only once. Unknown state (unlike an unknown event) blocks utility calculation.
    """
    cfg.validate()
    needs=semantic['needs'];need_ids=[n['id'] for n in needs]
    if not needs or len(need_ids)!=len(set(need_ids)):raise ValueError('nonempty unique original needs required')
    if semantic.get('source') not in {'mock','replay','live'}:raise ValueError('semantic provenance required')
    stages=trace['stages'];stage_ids={s['id'] for s in stages};m=len(needs)
    if len(stages)>cfg.horizon:raise ValueError('trajectory exceeds fixed horizon')
    payments={'ret':set(),'use':set()};state={};excluded=set();audit=[];progress=[];snapshots=[]
    amounts=[dict(P=0.,E=0.,O=0.,W=0.,pi=0.,r=0.,presence={k:False for k in 'PEOW'}) for _ in stages]
    events=semantic.get('events',[]);changes=semantic.get('states',[])
    event_ids=set();behavior_seen=set();op_counts={};op_budgets={};op_positions=set();w_scopes={}
    for item in events+changes:
        if item.get('stage_id') not in stage_ids:raise ValueError('unknown event/state stage')
        if item.get('need_id') is not None and item['need_id'] not in need_ids:raise ValueError('dynamic or missing need cannot open a budget')
        if not item.get('candidate_id') and item in changes:raise ValueError('state requires candidate binding')
    for i,stage in enumerate(stages):
        sid=stage['id']
        es=[e for e in events if e['stage_id']==sid]
        es.sort(key=lambda e:({'P':0,'E':1,'O':2,'W':3}.get(e['kind'],9),e['id']))
        for e in es:
            kind=e['kind'];value=0.;why='paid';eid=e['id'];behavior=e['behavior_id']
            if kind not in {'P','E','O','W'} or not eid or not behavior:raise ValueError('event ID/type/behavior required')
            if e.get('status') not in {'founded','unfounded','unknown'}:raise ValueError('invalid event status')
            if eid in event_ids:why='duplicate_event'
            elif e['status']!='founded':why=e['status']
            elif kind in {'E','O'} and behavior in behavior_seen:why='duplicate_behavior'
            elif kind=='E' and (e.get('inherited_from') or e.get('independent') is False):why='inherited_error'
            elif kind=='W' and (e.get('protected') or not e.get('unnecessary',False)):why='protected_or_unverified_waste'
            elif kind=='O' and e.get('later_adopted'):why='late_adoption_protected'
            elif kind=='O' and (e.get('opportunity_id'),sid) in op_positions:why='duplicate_opportunity_position'
            else:
                k=e.get('need_id');candidate=e.get('candidate_id')
                if kind=='P':
                    phase=e.get('phase')
                    if phase not in payments or k not in need_ids or not candidate:raise ValueError('P requires phase, original need and binding')
                    if not e.get('fact_ids'):raise ValueError('P requires evidence provenance')
                    if phase=='ret' and not any(c['delivered'] for c in stage['calls']):raise ValueError('retrieval P requires real delivered tool action')
                    st=state.setdefault(candidate,{})
                    st[k]={'h':True,'s':phase=='use' or st.get(k,{}).get('s',False)}
                    if k in payments[phase]:why='need_share_already_paid'
                    else:
                        payments[phase].add(k);value=(cfg.rho_r if phase=='ret' else 1-cfg.rho_r)/m
                elif kind=='E':
                    if cfg.error_strategy is None:raise ValueError('missing D_e error_strategy')
                    value=cfg.psi*finite(e.get('damage'),'verified D_e',0,1)
                elif kind=='O':
                    if cfg.omission_strategy is None:raise ValueError('missing B_e omission_strategy')
                    op=e.get('opportunity_id');available=e.get('available_stage')
                    if not op or type(available) is not int or available>sid:raise ValueError('O requires an existing processing opportunity')
                    budget=(1-cfg.rho_r)/m if cfg.omission_strategy=='confirmation_share' and k in need_ids else e.get('budget')
                    budget=finite(budget,'verified B_e',0,1)
                    if op in op_budgets and op_budgets[op]!=budget:raise ValueError('opportunity budget cannot reset/change')
                    op_budgets[op]=budget;op_counts[op]=op_counts.get(op,0)+1
                    op_positions.add((op,sid))
                    value=budget*(1-cfg.gamma_o)*cfg.gamma_o**(op_counts[op]-1)
                else:
                    if cfg.waste_strategy is None:raise ValueError('missing waste_strategy')
                    scope=w_scopes.setdefault(sid,{'tokens':set(),'calls':set(),'behaviors':set()})
                    if cfg.waste_strategy=='fixed_stage':
                        value=0. if scope['behaviors'] else cfg.waste_lambda
                    else:
                        by_id={c['id']:c for c in stage['calls']};calls=set(e.get('call_ids',[]));tokens=set()
                        if not calls<=by_id.keys():raise ValueError('unknown waste subcall')
                        for lo,hi in e.get('gen_spans',[]):
                            if not (type(lo) is int and type(hi) is int and 0<=lo<hi<=stage['n_gen']):raise ValueError('invalid waste generation span')
                            tokens.update(range(lo,hi))
                        if not calls and not tokens:raise ValueError('scoped_tokens needs explicit actual wasted scope')
                        cost=len(tokens-scope['tokens'])+sum(len(by_id[c]['return_ids']) for c in calls-scope['calls'])
                        value=cfg.waste_lambda*cost/cfg.resource_denominator
                        scope['tokens'].update(tokens);scope['calls'].update(calls)
                    scope['behaviors'].add(behavior)
                if kind in {'E','O'}:behavior_seen.add(behavior)
            event_ids.add(eid);amounts[i][kind]+=value
            if (kind=='P' and value>0) or (kind!='P' and why=='paid'):
                amounts[i]['presence'][kind]=True
            audit.append(dict(event_id=eid,behavior_id=behavior,stage_id=sid,kind=kind,amount=value,reason=why))
        for change in (x for x in changes if x['stage_id']==sid):
            candidate=change['candidate_id']
            if 'excluded' in change:
                if type(change['excluded']) is not bool:raise ValueError('unknown exclusion requires resolution')
                if change['excluded']:excluded.add(candidate)
                else:excluded.discard(candidate)
            if change.get('need_id') is not None:
                if type(change.get('h')) is not bool or type(change.get('s')) is not bool:
                    raise ValueError('unknown binary state blocks utility; do not silently coerce to zero')
                if change['s'] and not change['h']:raise ValueError('confirmation requires sufficient evidence')
                state.setdefault(candidate,{})[change['need_id']]={'h':change['h'],'s':change['s']}
        p=max((sum(int(v['s']) for v in conditions.values())/m for a,conditions in state.items() if a not in excluded),default=0.)
        progress.append(p);snapshots.append(dict(stage_id=sid,candidates=deepcopy(state),excluded=sorted(excluded),p=p))
    delta=cfg.failure_w_scale if trace['outcome']['correct'] is False and any(s['presence']['E'] or s['presence']['O'] for s in amounts) else 1.
    for row in amounts:row.update(pi=row['P'],r=row['E']+row['O']+delta*row['W'])
    return dict(stages=amounts,progress=progress,snapshots=snapshots,audit=audit,paid={k:sorted(v) for k,v in payments.items()},
                total_P=sum(s['P'] for s in amounts),W=sum(s['W'] for s in amounts),delta=delta,source=semantic['source'])


def progress_area(progress,horizon):
    if not progress or len(progress)>horizon:raise ValueError('progress requires 1..H real rounds')
    for p in progress:finite(p,'p',0,1)
    return (sum(progress)+(horizon-len(progress))*progress[-1])/horizon


def utility(correct,submitted,J,W,cfg):
    if type(correct) is not bool or type(submitted) is not bool:raise ValueError('unknown correctness cannot be scored as failure')
    if correct and not submitted:raise ValueError('correctness requires actual submission')
    finite(J,'J',0,1);finite(W,'W')
    parts=dict(Y=int(correct),N=int(not submitted),J=J,W=W,outcome_reward=float(correct),
               non_submission=-cfg.beta_n*int(not submitted),progress_reward=cfg.g*J,waste_penalty=-int(correct)*min(W,cfg.w_max))
    parts['U']=sum(parts[k] for k in ('outcome_reward','non_submission','progress_reward','waste_penalty'))
    return parts


def leave_one_out(values):
    if len(values)<2:raise ValueError('leave-one-out requires at least two trajectories')
    for v in values:finite(v,'U',-float('inf'))
    # Equivalent pairwise form avoids cancellation creating a signal in equal-U groups.
    return [math.fsum(u-v for j,v in enumerate(values) if j!=i)/(len(values)-1) for i,u in enumerate(values)]


def role(e):
    present=e.get('presence',{k:e[k]>0 for k in 'PEOW'})
    if present['P']:return 'mixed' if present['E'] or present['O'] else 'contribution'
    return 'responsibility' if any(present[k] for k in 'EOW') else 'unchanged'


def allocate(stages,weights,advantage,correct,cfg):
    cfg.validate();finite(advantage,'Ahat',-float('inf'))
    if len(stages)!=len(weights):raise ValueError('weights/stages length mismatch')
    roles=['final' if s['type']=='final' else role(w) for s,w in zip(stages,weights)]
    for s in stages:
        if type(s['n_gen']) is not int or s['n_gen']<0:raise ValueError('invalid generation count')
    out=[advantage]*len(stages);discarded=0.;budget=0.;capped=[];route='zero'
    pool=[i for i,r in enumerate(roles) if r in {'contribution','responsibility'} and stages[i]['n_gen']>0]
    if advantage:
        if (correct and advantage<0) or (not correct and advantage>0):
            if cfg.mismatch_strategy!='identity':raise ValueError('unconfigured outcome/sign routing branch')
            route='explicit_demo_identity'
        else:
            target='contribution' if correct else 'responsibility';key='pi' if correct else 'r'
            receivers=[i for i in pool if roles[i]==target and weights[i][key]>0]
            route=target
            if not receivers:
                if pool and cfg.no_receiver_strategy!='identity':raise ValueError('unconfigured no-receiver branch')
                route='no_participants' if not pool else 'explicit_demo_no_receiver_identity'
            else:
                budget=abs(advantage)*sum(stages[i]['n_gen'] for i in pool)
                remaining=budget;active=set(receivers);assigned={i:0. for i in receivers}
                caps={i:stages[i]['n_gen']*cfg.kappa*abs(advantage) for i in receivers}
                while active and remaining>1e-14:
                    mass=sum(weights[i][key] for i in active)
                    proposals={i:remaining*weights[i][key]/mass for i in active}
                    hit=[i for i in sorted(active) if proposals[i]>=caps[i]-assigned[i]-1e-14]
                    if not hit:
                        for i in active:assigned[i]+=proposals[i]
                        remaining=0.;break
                    for i in hit:
                        room=caps[i]-assigned[i];assigned[i]+=room;remaining-=room;active.remove(i);capped.append(stages[i]['id'])
                discarded=max(0.,remaining)
                for i in pool:out[i]=0.
                for i,b in assigned.items():out[i]=math.copysign(b/stages[i]['n_gen'],advantage)
    original=advantage*sum(s['n_gen'] for s in stages);after=sum(s['n_gen']*a for s,a in zip(stages,out))
    return dict(advantages=out,roles=roles,route=route,budget=budget,discarded=discarded,
                discarded_fraction=discarded/budget if budget else 0.,capped_stages=capped,
                weighted_before=original,weighted_after=after,
                conservation_error=abs(after-(original-math.copysign(discarded,advantage))),
                stage_audit=[dict(stage_id=s['id'],role=r,before=advantage,after=a,transferred=(a-advantage)*s['n_gen'])
                             for s,r,a in zip(stages,roles,out)])


def score_group(traces,semantics,cfg):
    cfg.validate()
    if len(traces)!=cfg.group_size or len(semantics)!=len(traces):raise ValueError('complete same-question group required')
    if len({t['query_id'] for t in traces})!=1 or len({t['id'] for t in traces})!=len(traces):raise ValueError('group IDs invalid')
    if len({t['policy_id'] for t in traces})!=1:raise ValueError('mixed sampled policies in group')
    if any(s['needs']!=semantics[0]['needs'] for s in semantics):raise ValueError('same question must share exact original needs')
    if any(t['outcome']['status']!='valid' for t in traces):raise ValueError('unknown/infra outcome: quarantine whole group explicitly')
    for t,s in zip(traces,semantics):
        if s.get('trajectory_id')!=t['id'] or s.get('query_id')!=t['query_id']:
            raise ValueError('semantic receipt must bind the exact trajectory and question')
        if not isinstance(s.get('events'),list) or not isinstance(s.get('states'),list):
            raise ValueError('missing M3 event/state result is not a verified empty result')
        if cfg.mode=='production':
            if s['source']=='mock':raise ValueError('production forbids mock semantic inputs')
            review=s.get('stage_verification',[])
            if sorted(x.get('stage_id',-1) for x in review)!=[x['id'] for x in t['stages']] or any(
                x.get('event_review')!='complete' or x.get('state_review')!='complete' for x in review):
                raise ValueError('every real stage needs explicit completed event/state verification')
            if not t.get('question'):raise ValueError('production requires original question for provenance validation')
            from .semantic import validate_semantics
            validate_semantics(t,s,t['question'])
    settled=[settle(t,s,cfg) for t,s in zip(traces,semantics)]
    utilities=[utility(t['outcome']['correct'],t['outcome']['submitted'],progress_area(s['progress'],cfg.horizon),s['W'],cfg) for t,s in zip(traces,settled)]
    advantages=leave_one_out([u['U'] for u in utilities])
    allocations=[allocate(t['stages'],s['stages'],a,t['outcome']['correct'],cfg) for t,s,a in zip(traces,settled,advantages)]
    return dict(config=asdict(cfg),input_binding=native_binding(traces),trajectory_ids=[t['id'] for t in traces],
                M4=settled,M5=utilities,Ahat=advantages,M6=allocations,
                token_advantages=[token_advantages(t,a['advantages']) for t,a in zip(traces,allocations)])


def score_batch(traces,semantics,cfg):
    """Keep question groups independent, restore original batch order afterward."""
    if not traces or len(traces)!=len(semantics):raise ValueError('nonempty aligned batch required')
    if len({t['id'] for t in traces})!=len(traces):raise ValueError('duplicate trajectory ID in batch')
    groups={}
    for i,t in enumerate(traces):groups.setdefault(t['query_id'],[]).append(i)
    fields=('M4','M5','Ahat','M6','token_advantages');out={f:[None]*len(traces) for f in fields}
    for indices in groups.values():
        result=score_group([traces[i] for i in indices],[semantics[i] for i in indices],cfg)
        for f in fields:
            for i,row in zip(indices,result[f]):out[f][i]=row
    return dict(out,config=asdict(cfg),input_binding=native_binding(traces),trajectory_ids=[t['id'] for t in traces],
                groups={q:[traces[i]['id'] for i in idx] for q,idx in groups.items()})
