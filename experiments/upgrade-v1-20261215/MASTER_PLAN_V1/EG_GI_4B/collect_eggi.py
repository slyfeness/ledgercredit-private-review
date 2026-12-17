from pathlib import Path
from collections import Counter,defaultdict
import json,os,sys,datetime,hashlib,yaml
root=Path.cwd()
out=Path(os.environ['OUT'])
def lines(path):
    return [json.loads(v) for v in path.read_text().splitlines() if v.strip()] if path.exists() else []
def obj(path):
    return json.loads(path.read_text()) if path.is_file() else {}
def trace(case,m):
    end=m["epoch"];start=end-m['timings']['step']
    hw={}
    for line in (case/'gpu.csv').read_text().splitlines():
        if line.count(',')!=2:continue
        stamp,gpu,mib=map(str.strip,line.split(','))
        if not mib.isdigit():continue
        z=datetime.datetime.strptime(stamp,'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=datetime.timezone.utc).timestamp()
        if start<=z<=end:hw[gpu]=max(hw.get(gpu,0),int(mib))
    phases=defaultdict(lambda:defaultdict(float));parts=[]
    for f in sorted(case.glob('cw-worker-transfers-*.jsonl')):
        for t in lines(f):
            if start<=t['epoch']<=end:
                parts.append(t)
                phases[t['phase']][t['rank']]+=t['to_cpu_wall_s']
    return dict(peak_mib=hw,transfer_rows=parts,transfer_critical_s={name:max(v.values()) for name,v in phases.items()})
def collect(label,tag):
    parent=root/'cases/fast/master-v1/bench'/tag/(label+'-4B')
    cases=sorted(parent.glob('attempt-*'))
    if not cases:return
    case=cases[-1]
    data=dict(method=label,attempts=[obj(p/'STATUS.json') for p in cases],steps=[])
    cfgfile=case/'RESOLVED_CONFIG.yaml'
    if cfgfile.exists():
        cfg=yaml.safe_load(cfgfile.read_text())
        a=cfg['actor_rollout_ref']['actor'];r=cfg['actor_rollout_ref']['rollout']
        data['sha_config']=hashlib.sha256(cfgfile.read_bytes()).hexdigest()
        data['config']={k:v for k,v in r.items() if k in ('name','mode','temperature','top_k','top_p','n','max_model_len','response_length','gpu_memory_utilization','presence_penalty','tensor_model_parallel_size','free_cache_engine')}
        data['config'].update({k:v for k,v in a.items() if k in ('ppo_mini_batch_size','ppo_micro_batch_size_per_gpu','loss_agg_mode','use_kl_loss','kl_loss_coef','kl_loss_type','use_dynamic_bsz')})
        data['config'].update({k:v for k,v in cfg['data'].items() if k in ('max_prompt_length','truncation','train_batch_size','max_response_length')})
        data['config']['n_per_question']=cfg['env']['rollout']['n'] if label=='GiGPO' else r['n']
        data['config']['gpus']=cfg['trainer']['n_gpus_per_node']
        data['config']['multiturn']=r['multi_turn']['enable']
    metrics=lines(case/'metrics.jsonl')
    statuses=lines(case/'rollout-receipts.jsonl')
    for st in statuses:
        k=st['step'];m=next((x for x in metrics if x['step']==k),None)
        row=dict(step=k,receipt=st)
        if m:
            row.update(metrics=m,**trace(case,m))
        else:
            row['last_phases']=lines(case/'phase-receipts.jsonl')[-1:]
        if label=='EG-GRPO':
            j=obj(case/f'eg-outcome-{k}.json')
            if j:
                err=Counter(e for item in j['rows'] for e in item['errors'])
                row['judge']={q:v for q,v in j.items() if q!='rows'}
                row['judge'].update(error_counts=dict(err),scores=dict(Counter(str(x['outcome']) for x in j['rows'])),evidence_judge={'enabled':False,'calls':0,'parse_errors':0,'seconds':0})
                row['phases']={}
                for name in ['apply_reward','apply_edge']:
                    a=[x['seconds'] for x in lines(case/'eg-phases.jsonl') if x['phase']==name]
                    if k<=len(a):row['phases'][name]=a[k-1]
            d=obj(case/f'delta-{k}.json')
            if d:
                row['gate']={key:d[key] for key in ('mean','p95','max','accepted','generated','comparison') if key in d}
                row['all']=d.get('eg_comparison',{}).get('all',{})
        else:
            row['shape']=lines(case/'gi-shape.jsonl')[k-1]
            row['accumulation']=[lines(f)[k-1] for f in sorted(case.glob('gi-accumulation-*.jsonl')) if len(lines(f))>=k]
            row['gate']=next((x for x in lines(case/'delta-pre-update.jsonl') if x['step']==k),{})
        if m:
            assert m['total_ids']==m['matched_ids']==st['native_ids']==st['matched_ids']
            assert st['position']['misaligned_tokens']==0 and m['trajectories']==128
            assert row['gate']['mean']<=.03 and row['gate']['p95']<=.15
        data['steps'].append(row)
    print(label,len(metrics),len(statuses),[r['gate'].get('mean') for r in data['steps'] if 'gate' in r])
    (out/(label+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
for label,tag in [('EG-GRPO','eg-d'),('GiGPO','gi-effect')]:
    collect(label,tag)
