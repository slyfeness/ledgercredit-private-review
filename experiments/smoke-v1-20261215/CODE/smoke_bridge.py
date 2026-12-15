"""Smoke-only, literal M3 projection. No artificial provenance, prices, or training fallbacks."""
import copy,types,re
from ledger_grpo.framework import core,semantic
def project(mapped,trace):
    return project_units(mapped,trace['id'],{('Final' if x['type']=='final' else 'S'+str(x['id'])):x['id'] for x in trace['stages']})

def project_units(mapped,trajectory_id,ids):
    if mapped['key']!=trajectory_id:raise ValueError('wrong trajectory')
    events=[];states=[];lines=set();projections={}
    for section in ('events','states'):
        for rec in mapped[section]:
            loc=rec['location'];unit=loc['unit'];line=rec['original_line']
            if loc.get('issues') or not unit or unit not in ids:raise ValueError('ambiguous or missing unit')
            label,need,obj,where,h,s,act,history,reason=rec['original_cells']
            if where!=loc['raw']:raise ValueError('raw location differs')
            if section=='states' and label in ('P-ret','P-use'):
                if projections.get(line)!=(unit,rec['original_cells']):raise ValueError('P state projection mismatch')
                continue
            if line in lines:raise ValueError('duplicate source line')
            lines.add(line)
            pos={'stage_id':ids[unit],'need_id':None if need in ('','-','—') else need,'candidate_id':obj,'source_line':line}
            if section=='states':
                if label!='STATE' or h not in ('0','1') or s not in ('0','1') or (s=='1' and h=='0'):raise ValueError('state is unknown/invalid')
                if pos['need_id'] is None:raise ValueError('missing state key')
                states.append(dict(pos,h=h=='1',s=s=='1'))
            else:
                if label not in ('P-ret','P-use','E','O','W'):raise ValueError('unrecognized event type')
                e=dict(pos,id=trajectory_id+'@'+str(line),kind=label[0],status='founded')
                if label.startswith('P-'):
                    if obj in ('','-','—') or pos['need_id'] is None:raise ValueError('P needs candidate and original demand')
                    e['phase']=label[2:];projections[line]=(unit,rec['original_cells'])
                events.append(e)
    return events,states

def adapt(trace,mapped,receipt):
    """Supply independently verified facts, verbatim spans, behavior IDs and prices keyed by original_line."""
    if (mapped['key'],trace['query_id'])!=(receipt['trajectory_id'],receipt['query_id']):raise ValueError('identity mismatch')
    for field in ('log_sha256','output_sha256'):
        if not mapped[field] or receipt[field]!=mapped[field]:raise ValueError('source hash mismatch')
    events,states=project(mapped,trace)
    out={key:copy.deepcopy(receipt[key]) for key in ('trajectory_id','query_id','source','needs','facts','stage_verification')}
    if out['source'] not in ('live','replay'):raise ValueError('missing provenance')
    if sorted((r['stage_id'],r['event_review'],r['state_review']) for r in out['stage_verification'])!=[(x['id'],'complete','complete') for x in trace['stages']]:raise ValueError('incomplete stage verification')
    needs={x['id'] for x in out['needs']}
    if not needs or any(x['need_id'] is not None and x['need_id'] not in needs for x in events+states):raise ValueError('unbound need')
    bindings=receipt['binding']
    if set(bindings)!={str(x['source_line']) for x in events}:raise ValueError('missing or unexpected event bindings')
    for e in events:
        extra=bindings[str(e['source_line'])]
        allowed={'behavior_id','quote','fact_ids','damage','independent','inherited_from','opportunity_id','available_stage','later_adopted','budget','protected','unnecessary','call_ids','gen_spans'}
        if set(extra)-allowed or not extra.get('behavior_id'):raise ValueError('unknown field or missing behavior')
        e.update(copy.deepcopy(extra))
        required={'P':['fact_ids'],'E':['independent','damage'],'O':['opportunity_id','available_stage','later_adopted'],'W':['unnecessary','protected']}
        if any(k not in e for k in required[e['kind']]):raise ValueError('unverified cost or scope')
        if e['kind']=='P' and not e['fact_ids']:raise ValueError('unbound P')
    out.update(events=events,states=states)
    return semantic.validate_semantics(trace,out,trace['question'])

def sign_allocate(stages,weights,advantage,correct,cfg):
    # Only the selection predicate changes. Actual outcome remains untouched for M4/M5.
    positive=advantage>0
    result=core.allocate(stages,weights,advantage,positive,cfg)
    result.update(outcome_sign_conflict=bool(advantage and positive!=correct),actual_correct=correct)
    return result

def sign_group(traces,semantics,cfg):
    if cfg.mode!='production':raise ValueError('production validators required')
    f=core.score_group
    # Private function globals, no writes to the installed framework.
    scoped=types.FunctionType(f.__code__,dict(f.__globals__,allocate=sign_allocate),f.__name__,f.__defaults__,f.__closure__)
    x=scoped(traces,semantics,cfg)
    x['sign_conflicts']=sum(r['outcome_sign_conflict'] for r in x['M6'])
    return x

def cli():
    """Inputs must be an original native trace, corresponding MAPPED_OUTPUTS, and an explicit verified binding."""
    import json,sys,os
    from pathlib import Path
    if len(sys.argv)!=5:raise SystemExit('smoke_bridge.py TRACE MAPPED BINDING OUT')
    os.umask(0o077)
    trace,mapped,receipt=(json.loads(Path(f).read_bytes()) for f in sys.argv[1:4])
    semantic_row=adapt(trace,mapped,receipt)
    with Path(sys.argv[4]).open('x') as out:json.dump(semantic_row,out,ensure_ascii=False,allow_nan=False)
if __name__=='__main__':cli()
