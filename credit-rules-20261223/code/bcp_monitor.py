"""BCP reporting only. No access to policy weights, rewards, or optimizer state."""
import collections
import csv
import json
import os
import re
import statistics
import subprocess
from pathlib import Path

PLOT_PYTHON = '/file_storage01/home/weiyu/lanyi/envs/waimai/bin/python'
REASONS = ('answer','round_limit','context','format','generation_limit','other')
COSTS = ('gen','think','search_calls','rounds','queries')

def stop(submitted, context, last_tokens, malformed, rounds, limit, valid_call, cap=10000):
    if submitted: return 'answer'
    if last_tokens == cap: return 'generation_limit'
    if context: return 'context'
    if rounds >= limit and valid_call: return 'round_limit'
    return 'format' if malformed else 'other'

_offsets={}
def terminals(folder):
    latest={}
    for p in folder.glob('turns-*.jsonl'):
        with p.open('rb') as f:
            f.seek(_offsets.get(p,0))
            for line in iter(f.readline,b''):
                if not line.endswith(b'\n'):break
                event=json.loads(line)
                if event['kind']=='round':
                    latest[(event['uid'],event['turn'])]=event.get('terminal')
                _offsets[p]=f.tell()
    return latest

def categorize(row, messages, last_text, last_ids, limit, cap, model_limit, eos, terminal=None):
    # Only count search calls with a tool response. The final proposed call may never run.
    executed=0
    for i,msg in enumerate(messages):
        if msg['role']!='assistant': continue
        for j,c in enumerate(msg.get('tool_calls') or []):
            if (c.get('function',{}).get('name')=='search' and i+j+1<len(messages)
                    and messages[i+j+1]['role']=='tool'):
                executed+=1
    last=next((x for x in reversed(messages) if x['role']=='assistant'),{})
    valid=bool(last.get('tool_calls'))
    malformed=bool(re.search(r'</?(?:tool_call|tool_code|function|parameter|search|answer)\b',last_text)) and not valid
    n=row['turn_tokens'][-1]
    context=((terminal=='length' and n<cap) or row['tokens']>=model_limit or
             (row['tokens']>=model_limit-2 and ((messages[-1]['role']=='tool' and row['tokens']>=model_limit-1) or
              (last_ids and last_ids[-1] not in eos and n<cap))))
    row.update(search_calls=executed,turn_limit=row['rounds']>=limit,
               context_limit=bool(context),turn_cap=limit,
               stop=stop(row['submitted'],context,n,malformed,row['rounds'],limit,valid,cap))
    if row['submitted']:
        row['outcome']='correct' if row['hit'] else 'wrong'
    else:
        row['outcome']='missing'

def summary(rows):
    n=len(rows)
    groups=collections.defaultdict(list)
    for x in rows:groups[str(x['qid'])].append(x)
    hits={q:sum(bool(x['hit']) for x in v) for q,v in groups.items()}
    correct=sum(hits.values())
    submitted=sum(bool(x['submitted']) for x in rows)
    costs={key:sum(x[key] for x in rows) for key in COSTS}
    counts=collections.Counter(x['stop'] for x in rows)
    return dict(questions=len(groups),trajectories=n,submitted=submitted,submission_rate=submitted/n,
        correct=correct,wrong=submitted-correct,missing=n-submitted,
        accuracy=correct/n,correct_if_submitted=correct/submitted if submitted else None,
        candidate_rejected=sum(x['decision'] in ('alternatives','candidate_separator') for x in rows),
        judge_only_correct=sum(x['decision']=='judged' and x['hit'] and not x['em'] for x in rows),
        stop_count={k:counts[k] for k in REASONS},stop_rate={k:counts[k]/n for k in REASONS},
        cost_per_question={k:v/len(groups) for k,v in costs.items()},
        cost_per_trajectory={k:v/n for k,v in costs.items()},correct_by_qid=hits,
        reached_10=sum(x["rounds"]>=10 for x in rows)/n,reached_20=sum(x["rounds"]>=20 for x in rows)/n,
        reward=statistics.mean(x['reward'] for x in rows),
        **({'pass4':sum(h>0 for h in hits.values())/len(groups)} if rows[0]['validation'] else {}))

def ma10(history,step):
    if step<10 or not all(i in history for i in range(step-9,step+1)):return None
    return statistics.mean(history[i] for i in range(step-9,step+1))

def append(path,obj):
    with path.open('a') as f:f.write(json.dumps(obj,allow_nan=False)+'\n')

def indexed(path):
    if not path.exists():return {}
    with path.open() as f:return {x['step']:x for x in map(json.loads,f)}

def atomic(path,rows):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',newline='') as f:
        csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows)
    tmp.replace(path)

def record(run,rows):
    step=int(rows[0]['step'])
    val=bool(rows[0]['validation'])
    kind='validation' if val else 'train'
    snap=summary(rows)
    dest=run/(kind+'_observations.jsonl')
    append(dest,dict(step=step,**snap))
    if val:
        snapshots=indexed(dest)
        steps=sorted(i for i in snapshots if i<=step)
        table=[['qid',*steps]]
        for q in sorted(snap['correct_by_qid']):
            table.append([q,*[snapshots[i]['correct_by_qid'][q] for i in steps]])
        atomic(run/f'validation_{step:03d}.tsv',table)
        if step==0:
            append(run/'monitor.jsonl',dict(step=0,train=None,validation=snap,reward_ma10=None))

def stages(t):
    # baseline_validation is nested in reward in ray_trainer. Keep top-level timers disjoint.
    z={k:float(t.get(k,0)) for k in ('gen','reward','old_log_prob','ref','adv','update_actor','save_checkpoint')}
    z['reward']-=float(t.get('baseline_validation',0))
    z['validation']=float(t.get('baseline_validation',0))+float(t.get('testing',0))
    z['retrieval_move']=float(t.get('retrieval_index_load',0))+float(t.get('retrieval_index_release',0))
    z['other']=float(t['step'])-sum(z.values())
    return z

def finish(run,step,metrics,timing):
    history=indexed(run/'train_observations.jsonl')
    val=indexed(run/'validation_observations.jsonl').get(step)
    item=indexed(run/'metrics.jsonl')[step]
    opt={name:metrics.get('actor/'+name) for name in ['entropy','ppo_kl','kl_loss','pg_clipfrac','grad_norm']}
    append(run/'monitor.jsonl',dict(step=step,train=history[step],validation=val,
        reward_ma10=ma10({i:t['reward'] for i,t in history.items()},step),
        delta_logp=item['logprob'],optimization=opt,stage_s=stages(timing),step_s=float(timing['step'])))
    if step>0 and step%10==0:
        render(run,step)

def render(run,step):
    env=dict(os.environ,CUDA_VISIBLE_DEVICES='',MPLBACKEND='Agg',
             MPLCONFIGDIR=str(Path(__file__).resolve().parent/'cache/mpl'),
             OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    subprocess.run([PLOT_PYTHON,'-I',str(Path(__file__).with_name('bcp_panel.py')),
                    str(run.resolve()),str(step)],env=env,timeout=300,check=True)

def report_error(run,step,source,exc):
    # Monitoring problems must not affect the optimizer or retry a rollout.
    print('BCP_MONITOR_ERROR',step,source,repr(exc),flush=True)
    append(run/'monitor_errors.jsonl',dict(step=int(step),source=source,error=repr(exc)))
