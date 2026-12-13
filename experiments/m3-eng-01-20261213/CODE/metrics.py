from pathlib import Path as P
from statistics import median,mean
import heapq,json,re,hashlib
from collections import Counter
def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
base=P('../m3-pilot-10-20261213')
logs=read(base/'LOCATIONS.json')
syscfg=read(base/'CONFIG.json')
rawcost=read(base/'COST.json')
scale=rawcost['arms']['10']['requests']
def loadtime(req,c):
    lanes=[[0]*c for i in range(2)]
    for k in sorted(logs,key=lambda k:-logs[k]['steps']):
        lane=lanes[syscfg['requests'][k]['replica']]
        heapq.heapreplace(lane,lane[0]+req[k]['completion'])
    return max(max(x) for x in lanes)
def calc(g):
    old=g=='Pilot-10'
    d=base if old else P(g)
    cost=rawcost['arms']['10'] if old else read(d/'COST.json')
    cfg=rawcost if old else read(d/'CONFIG.json')
    req=cost['requests']
    st=read(d/'STRUCTURE.json')
    n=3 if old else 10
    assert len(req)==20 and cost['judge_calls']==20
    wall=cost['judge_wall_s']
    starts=[]
    for k,r in req.items():
        raw=read(d/'RAW'/(k+'.json'))
        starts.append(raw['start'])
        r.update(replica=raw['replica'],token_s=r['completion']/r['elapsed_s'])
    ts=[r['token_s'] for r in req.values()]
    slow=max(req,key=lambda k:req[k]['elapsed_s'])
    longest=max(req,key=lambda k:req[k]['completion'])
    top=req[longest]['completion']
    t=st['total']
    data=dict(concurrency=n,mtp=g=='B',wall=wall,ready=cfg['service_start_to_ready_s'],total=t,
              rate=t['completion']/wall,mean=mean(ts),median=median(ts),longest=longest,long_tokens=top,slowest=slow,
              slowest_s=req[slow]['elapsed_s'],long_equivalent=top/median(ts),
              pilot_workload_s=loadtime(scale,n)/median(ts),own_workload_s=loadtime(req,n)/median(ts),
              issues=st['issues'],requests=req,send_span=max(starts)-min(starts))
    if old:
        peaks=[]
        for i in range(2):
            f=d/f'runtime/replica-{i}/server.log'
            values=re.findall(r'GPU KV cache usage: ([\d.]+)%',f.read_text(errors='ignore')) if f.is_file() else []
            peaks.append(max(map(float,values))/100 if values else None)
        data.update(kv_peak=peaks,kv_method='10 s server log',preempt=None,accept=None)
        return data
    idle=read(d/'runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['four_idle'] and idle['exit_code']==0 and idle['model_stopped']
    assert idle['allocation']=='214928'
    m=read(d/'TELEMETRY.json')
    def delta(name):return [int(y.get(name,0)-x.get(name,0)) for x,y in zip(m['before'],m['after'])]
    assert all(i['num_requests_waiting']==i['num_requests_running']==0 for i in m['before']+m['after'])
    assert all('num_preemptions_total' in i for i in m['after'])
    samp=[r['rows'] for r in m['samples'] if 'rows' in r and cost['start']<=r['t']<=cost['end']]
    kv=[[r[i]['kv_cache_usage_perc'] for r in samp] for i in (0,1)]
    a=delta('spec_decode_num_accepted_tokens_total')
    b=delta('spec_decode_num_draft_tokens_total')
    if g=='B':assert 0<sum(b) and 0<=sum(a)<=sum(b)
    else:assert not sum(b)
    data.update(accepted=a,draft=b,accept=sum(a)/sum(b) if sum(b) else None,
                preempt=sum(delta('num_preemptions_total')),preempt_per_replica=delta('num_preemptions_total'),
                kv_peak=list(map(max,kv)),kv_mean=list(map(mean,kv)),samples=len(samp),
                failed_samples=sum('error' in r for r in m['samples']),
                running_peak=[max(r[i]['num_requests_running'] for r in samp) for i in (0,1)],
                waiting_peak=[max(r[i]['num_requests_waiting'] for r in samp) for i in (0,1)],
                gpu_after_mib=[int(r[-1]) for r in idle['hardware']],step=idle['step'])
    save(d/'METRICS.json',data)
    return data

