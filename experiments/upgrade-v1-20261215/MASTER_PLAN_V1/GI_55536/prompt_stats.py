"""Inspect the two real updates in the 55,536-token run, excluding duplicated training rows from prompt quantiles."""
import os,json,hashlib,yaml
from pathlib import Path
from collections import Counter
import numpy as np
p=Path(os.environ['OUT'])
case=sorted(Path(os.environ['RUN']).glob("attempt-*"))[-1]
def read(q):return json.loads(q.read_bytes())
def save(name,item):
    (p/name).write_text(json.dumps(item,allow_nan=False,indent=2,ensure_ascii=False)+'\n')
def lines(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.is_file() else []
def stats(l):
    return dict(n=len(l),median=float(np.median(l)),p95=float(np.percentile(l,95)),max=max(l),
                over4096=sum(x>4096 for x in l),over55536=sum(x>55536 for x in l))
def flat(d,prefix=''):
    for k,v in d.items():
        if isinstance(v,dict):yield from flat(v,prefix+k+'.')
        else:yield (prefix+k,v)
def cfg(folder):
    return dict(flat(yaml.safe_load((folder/'RESOLVED_CONFIG.yaml').read_bytes())))
a=cfg(Path(os.environ['OLD']))
b=cfg(case)
keys='data.max_prompt_length data.truncation actor_rollout_ref.rollout.prompt_length'.split()
diff={k:[a.get(k),b.get(k)] for k in keys}
other=sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k) and k not in keys)
assert all(k.startswith('ray_kwargs.ray_init.') or k=='trainer.default_local_dir' for k in other)
keep='data.train_batch_size data.max_response_length env.max_steps env.history_length env.search.topk env.rollout.n actor_rollout_ref.rollout.response_length actor_rollout_ref.rollout.max_model_len actor_rollout_ref.rollout.gpu_memory_utilization actor_rollout_ref.rollout.mode actor_rollout_ref.actor.ppo_mini_batch_size actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu actor_rollout_ref.actor.loss_agg_mode trainer.total_training_steps trainer.n_gpus_per_node'.split()
assert [b[k] for k in keys]==[55536,'error',55536]
result=dict(job_step=(case/'STEP').read_text().strip(),attempt=case.name,
    hydra_sha256=hashlib.sha256((case/'RESOLVED_CONFIG.yaml').read_bytes()).hexdigest(),
    config_diff=diff,run_label_and_output_paths=other,unchanged={k:b[k] for k in keep},parse=(case/'PARSE.txt').read_text().strip(),
    steps=[],overflow=[])
turns=[r for f in case.glob('turns-*.jsonl') for r in lines(f)]
steps=[]
for r in turns:
    if r['kind']=='prompt_overflow':result['overflow'].append(r)
    if r['kind']!='round':continue
    if not steps or (r['turn']==1 and steps[-1][-1]['turn']>1):steps.append([])
    steps[-1].append(r)
for i,rows in enumerate(steps,1):
    lengths=[r['prompt'] for r in rows]
    uids={r['uid'] for r in rows}
    n=Counter(r['turn'] for r in rows)
    assert n[1]==len(uids) and len(set((r['turn'],r['uid']) for r in rows))==len(rows)
    step=dict(step=i,prompts=stats(lengths),turn_counts=dict(n),lengths=lengths,
        trajectories_over4096=len({r['uid'] for r in rows if r['prompt']>4096}),trajectories=len(uids),
        gen_tokens_before_copy=sum(r['tokens'] for r in rows),at_cap=sum(r['tokens']==10000 for r in rows))
    result['steps'].append(step)
    print(i,step['prompts'],step['turn_counts'],step['trajectories_over4096'])
if (p/'GiGPO.json').is_file():
    detail=read(p/'GiGPO.json')
    for st,full in zip(result['steps'],detail['steps']):
        shape=full['shape']
        assert st['prompts']['n']==shape['real'] and st['trajectories']==128
        assert shape['added']==(-shape['real'])%4 and shape['padded']==full['receipt']['position']['rows']
        if 'metrics' not in full:continue
        assert len(full['accumulation'])==4
        for x in full['accumulation']:
            assert x['rows']==shape['per_rank']==sum(x['group_sizes']) and x['denominator']==len(x['group_sizes'])
        st['complete']=True
        print('complete',st['step'],shape['real'],shape['added'],[x['actual_scale'] for x in full['accumulation']])
save('PROMPTS.json',result)
