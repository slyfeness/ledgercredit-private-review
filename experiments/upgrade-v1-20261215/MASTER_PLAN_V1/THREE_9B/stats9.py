"""Summarize Slurm evidence. Private training examples never go in the Git payload."""
import os,json,hashlib,datetime as dt
from collections import Counter,defaultdict
from pathlib import Path
root=Path(os.environ['OUT'])
d=Path(os.environ['DATA'])
p=root.parent
def read(f):return json.loads(f.read_text())
def lines(f):return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
def save(f,x):f.write_text(json.dumps(x,ensure_ascii=False,allow_nan=False,indent=1)+'\n')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def peak(case,m):
    t=m['epoch']
    lo=t-m['timings']['step']
    result=Counter()
    for line in (case/'gpu.csv').read_text().splitlines():
        if line.count(',')!=2:continue
        ts,gpu,amount=map(str.strip,line.split(','))
        utc=dt.datetime.strptime(ts,'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=dt.timezone.utc)
        if lo<=utc.timestamp()<=t:result[gpu]=max(result[gpu],int(amount))
    assert len(result)==4,(case,lo,t,result)
    return dict(sorted(result.items()))
def cw(case,i):
    logs=[x for x in lines(case/'judge-events.jsonl') if x['step']==i]
    attempts=[a for x in logs for a in x['attempts']]
    states=Counter(a.get('D',{}).get('status','missing') for a in attempts)
    starts=[a['start'] for a in attempts]
    ends=[a['start']+a['seconds'] for a in attempts]
    phases=[x for x in lines(case/'cw-adv-phases.jsonl') if x['step']==i]
    return dict(tasks=len(logs),responses=len(attempts),statuses=states,
        empty_final=sum(a['final_parsed'] is None for a in logs),
        fallback=sum(x['fallback_zero'] for x in logs),
        retries=sum(max(0,len(x['attempts'])-1) for x in logs),
        parse_failure=sum(not v for x in logs for v in x['parse_success']),
        judge_span_s=max(ends)-min(starts) if starts else None,
        adv_phases=phases)
import numpy as np,json
from collections import Counter
def summarize(d):
 out=Counter()
 for p in d.glob('tokens-*.npz'):
    with np.load(p) as z:
        reward=z['token_level_rewards']
        ids=z['responses'];att=z['attention_mask'][:,-ids.shape[1]:];mask=z['response_mask']
        for i,j in zip(*np.nonzero(reward)):
            ends=np.flatnonzero(mask[i])
            out[(int(ids[i,j]),int(j-att[i].sum()+1),int(j-ends[-1]) if len(ends) else None,int(ids[i,ends[-1]]) if len(ends) else None)]+=1
 return [dict(reward_token=t,offset_from_last_attended=o,offset_from_last_generated=g,final_generated=e,n=n) for (t,o,g,e),n in out.items()]
def processes(case,start=None,end=None):
    # Classify by the process that owns the paged index on all four devices
    # and by reserved device set. No process identifiers in public results.
    device={u.strip():i.strip() for i,u in (r.split(',') for r in (case/'gpu-index.csv').read_text().splitlines())}
    pids=defaultdict(set)
    samples=defaultdict(Counter)
    for row in (case/'gpu-process.csv').read_text().splitlines():
        if row.count(',')!=3: continue
        ts,g,pid,amount=map(str.strip,row.split(','))
        epoch=dt.datetime.strptime(ts,'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=dt.timezone.utc).timestamp()
        gpu=device[g]
        pids[pid].add(gpu)
        if start is not None and not start<=epoch<=end:continue
        samples[(ts,gpu)][pid]=int(amount)
    retrieval=[p for p,dev in pids.items() if len(dev)==4]
    assert len(retrieval)==1
    bydev=defaultdict(dict)
    for (ts,g),nums in samples.items():
        v=bydev[g];k='train' if g in ('1','2') else 'judge'
        idx=nums[retrieval[0]]; val=sum(nums.values())-idx
        if v.get(k,-1)<val:v.update({k:val,'retrieval_at_peak':idx,'peak_utc':ts})
        v['retrieval_max']=max(v.get('retrieval_max',0),idx)
    return bydev
def stats(case,method):
    y=read(case/'LAUNCH.json')
    conf=y['overrides']
    conf={k:v for k,v in conf.items() if k.startswith(('actor_rollout_ref.','trainer.n_gpus','trainer.total_training_steps','data.train_batch_size','data.max_','algorithm.')) and '/' not in str(v)}
    assert read(case/'STATUS.json')['status']=='completed'
    metrics=lines(case/'metrics.jsonl')
    rr=lines(case/'rollout-receipts.jsonl')
    assert len(metrics)==len(rr)==2
    results=[]
    transfers=[x for f in case.glob("cw-worker-transfers-*.jsonl") for x in lines(f)]
    for i,(m,r) in enumerate(zip(metrics,rr),1):
        assert r['step']==m['step']==i
        assert r['native_ids']==r['matched_ids']==m['total_ids']==m['matched_ids'] and r['position']['misaligned_tokens']==0
        assert m['logprob']['mean']<=.03 and m['logprob']['p95']<=.15
        z=dict(measured=m,rollout=r,peak_mib=peak(case,m),
            transfer=sorted([x for x in transfers if x['call']==i],key=lambda x:(x['rank'],x['phase'])))
        if method=='GiGPO':
            b=read(p/f'MASK_B/CHECK_B_{i}.json')
            z['check_b']=dict(counts=b['mask_counts'],max_adv=b['advantages']['max'],max_return=b['returns']['max'])
        else:
            b=read(root/f'{method}-{i}-B.json')
            z['reward_placement']=summarize(case/f'before-{i}')
            z['check_b']={k:v for k,v in b.items() if k not in ('sha256','per_row','flags')}
            z['check_b']['snapshot_sha256']=hashlib.sha256(json.dumps(b['sha256'],sort_keys=True).encode()).hexdigest()
        if (case/'gpu-process.csv').exists():
            z['proc_mib']=processes(case,m["epoch"]-m['timings']['step'],m["epoch"])
        if method=='CW-GRPO':z['cw']=cw(case,i)
        if method=='EG-GRPO':
            eg=read(case/f'eg-outcome-{i}.json')
            z['eg']={k:eg[k] for k in ('step','seconds','prompt_sha256','evidence','model','attempts','causes','placeholder_s','devices')}
            z['eg'].update(excluded=len(eg['excluded']),error_count=sum(len(r['errors']) for r in eg['rows']))
        results.append(z)
    import re
    log=(case/'train.raw').read_text(errors='replace')
    kv=list(map(int,re.findall(r'max_total_num_tokens=(\d+), chunked_prefill_size=',log)))
    return dict(kv=kv,query_list_errors=log.count("Error: 'query_list' is missing"),method=method,attempt=case.name,step_id=(case/'STEP').read_text().strip(),config=conf,
        receipts={n:sha(case/n) for n in ['metrics.jsonl','gpu.csv','RESOLVED_CONFIG.yaml','LAUNCH.json','rollout-receipts.jsonl','delta-1.json','delta-2.json','delta-pre-update.jsonl'] if (case/n).is_file()},steps=results)
allstats={}
for method in ('GRPO','CW-GRPO','EG-GRPO','GiGPO'):
    parent=d/('gi-b9' if method=='GiGPO' else 'three9')/(method+'-9B')
    complete=[f for f in sorted(parent.glob('attempt-*')) if (f/'STATUS.json').exists() and read(f/'STATUS.json')['status']=='completed']
    if not complete:continue
    val=stats(complete[-1],method)
    print(method,val['config'].get('trainer.n_gpus_per_node'),[round(z['measured']['timings']['step'],2) for z in val['steps']])
    allstats[method]=val
save(root/'STATS.json',allstats)
