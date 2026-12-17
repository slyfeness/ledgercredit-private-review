"""Aggregate trainer allocator counters and device samples. No training text or Judge text is exported."""
from collections import Counter
import csv,datetime as dt,json,os,hashlib,sys,statistics
from pathlib import Path
y=Path(os.environ["OUT"])
dst=y/'DUAL_9B'
k=Path(os.environ['DATA'])/'cycle-duals9/CW-GRPO-9B'/('attempt-'+sys.argv[1])
ref=k.parents[2]/'cycle-cw9/CW-GRPO-9B/attempt-1'
def read(p):return json.loads(p.read_text())
def rows(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def utc(a):return dt.datetime.strptime(a,'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=dt.timezone.utc).timestamp()
def norm(s):return s.strip().lower().removeprefix('gpu-').replace('-','')
def parse_judge(p,i):
    events=[a for a in rows(p/'judge-events.jsonl') if a['step']==i]
    attempts=[j for a in events for j in a['attempts']]
    vals=[(t['start'],t['start']+t['seconds']) for t in attempts]
    lo=min(a for a,b in vals);hi=max(b for a,b in vals)
    stats=Counter(t.get('D',{}).get('status','error') for t in attempts)
    span=hi-lo
    longest=max(b-a for a,b in vals)
    res=dict(tasks=len(events),attempts=len(attempts),status=dict(stats),fallback=sum(int(t['fallback_zero']) for t in events),span=span,longest=longest,
             retries=len(attempts)-len(events),tokens=sum(len(a['response']['choices'][0]['token_ids']) for a in attempts if 'response' in a))
    if p==k:
        routes=[v for v in rows(p/'routes.jsonl') if lo<=v['ts']<=hi]
        assert len(routes)==len(attempts) and all(v['temperature']==0 for v in routes)
        res.update(temperature=0,routes=dict(Counter(v['replica'] for v in routes)))
    return res
def setup(p):return read(p/'LAUNCH.json')['overrides']
a,b=setup(ref),setup(k)
diff=sorted(n for n in set(a)|set(b) if a.get(n)!=b.get(n))
print('override differences',diff)
cards={norm(r[1]):int(r[0]) for r in csv.reader((k/'gpu-index.csv').open())}
pts=[(utc(r[0]),int(r[1]),int(r[2])) for r in csv.reader((k/'gpu.csv').open()) if len(r)==3]
cycle=rows(k/'cycle.jsonl')
def memory(i):
    sl=next(v for v in cycle if v['step']==i and v['op']=='sleep')
    assert all(v['now'] for v in sl['replicas']) and len(sl['replicas'])==2
    mem=[]
    for rank in range(4):
        left,right=rows(k/f'gpumem-{rank}.jsonl')[2*i-2:2*i]
        assert left['phase']=='before' and right['phase']=='after'
        card=cards[norm(left['uuid'])]
        assert right['uuid']==left['uuid']
        def get(key):return right[key+'_bytes.all.peak']
        peak=max(u for t,h,u in pts if h==card and left['ts']<=t<=right['ts'])
        mem.append(dict(card=card,rank=rank,allocated_bytes=get('allocated'),reserved_bytes=get('reserved'),
            retry_delta=right['num_alloc_retries']-left['num_alloc_retries'],retries_cumulative=right['num_alloc_retries'],
            oom_delta=right['num_ooms']-left['num_ooms'],ooms_cumulative=right['num_ooms'],
            update_peak_mib=peak,total_mib=right['total']/2**20,
            sleep_delta_mib=sl['after'][str(card)]-cycle[0]['before'][str(card)],
            start_free_mib=left['free']/2**20,end_free_mib=right['free']/2**20,update_s=right['ts']-left['ts']))
    return sorted(mem,key=lambda v:v['card'])
def step(i):
    m=rows(k/'metrics.jsonl')[i-1];r=rows(k/'rollout-receipts.jsonl')[i-1]
    assert r['position']['misaligned_tokens']==0 and m['matched_ids']==m['total_ids']==r['native_ids']
    assert m['logprob']['mean']<=.03 and m['logprob']['p95']<=.15
    check=read(dst/f'CW-GRPO-{i}-B.json')
    stats={key:val for key,val in check.items() if key not in ('per_row','sha256')}
    return dict(measured=m,position=r['position'],check_b=stats,judge=parse_judge(k,i),control_judge=parse_judge(ref,i),
                control=rows(ref/'metrics.jsonl')[i-1],memory=memory(i))
out=dict(steps=[step(i) for i in range(1,3)],cycle=cycle,config_diffs=diff,protected=len(read(y/'HASHES.json')))
out['files']={p.name:sha(p) for p in sorted(k.iterdir()) if p.is_file() and p.suffix in ('.csv','.jsonl','.json','.yaml')}
out['baseline']=read(y/'PHASES.json')
(dst/'STATS.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
