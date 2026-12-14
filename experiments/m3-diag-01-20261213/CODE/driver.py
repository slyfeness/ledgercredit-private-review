import threading,os,time,json,sys,re,shlex,statistics
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
import service_backend_m2ind as b
from service_backend_m2ind import read,write,digest
from build import BASE,COMMIT,sig,logs,verified,groups,prompt,audit,name
R=Path.cwd()
assert R==Path(__file__).resolve().parent
assert version('vllm')=='0.19.1'
cfg=json.loads(verified('CONFIG.json'))
g=sys.argv[1]
seal=read(R/'MESSAGE_SEAL.json')
assert seal['A1']==seal['A2'] and read(R/'B_PREFIX_AUDIT.json')['passed']
svc=b.wait_ready()
ready=time.time()
assert svc['job']=='214928' and svc['tp']==2
import shlex
launch=[]
for i in range(2):
    a=shlex.split((R/f'runtime/replica-{i}/launch.txt').read_text())
    a=a[a.index('--tensor-parallel-size'):]
    launch.append(a)
    base=cfg['launch'][i]
    assert a[:len(base)]==base
    if g=='B':
        assert a[len(base):-1]==['--speculative-config'] and json.loads(a[-1])==dict(method='qwen3_5_mtp',num_speculative_tokens=2)
    else:assert a==base
relay=b.Relay()
for i,url in enumerate(b.ENDPOINTS):
    folder=R/f'runtime/replica-{i}'
    assert 'ReasoningConfig(' in (folder/'server.log').read_text(errors='ignore')

    assert relay.request(url+'/tokenize',dict(model='Qwen3.8-27B',prompt='</think>\n\n',add_special_tokens=False))['tokens']==[248069,271]
def tokenize(url,**kw):
    return relay.request(url+'/tokenize',dict(model='Qwen3.8-27B',**kw),timeout=120)


b.METRICS+=('num_preemptions_total',)
def idle(s):return all(x['num_requests_running']==x['num_requests_waiting']==0 for x in s)
def barrier(previous=None):
    for i in range(60):
        val=b.metrics(relay)
        if idle(val) and (previous is None or sum(y['request_success_total']-x['request_success_total'] for x,y in zip(previous,val))==173):return val
        time.sleep(1)
    raise RuntimeError('idle guard')
svc_cfg=dict(allocation=svc['job'],step=svc['step'],launcher=launch,model='Qwen3.8-27B',vllm=version('vllm'),tp=[2,2],mtp=g=='B',max_tokens='98304 - actual template prompt tokens',concurrency_per_replica=48,order='prompt tokens descending, round robin by rank, stable ties trajectory then stage',group_order=list(groups),temperature=.6,top_p=.95,seed_omitted=True,thinking_token_budget_omitted=True,enable_thinking=True,read_timeout=None,group_deadline_seconds=2400,seconds_to_ready=ready-float(os.environ['START_TS']),source=COMMIT,message_seal=digest(R/'MESSAGE_SEAL.json'),driver=digest(R/'driver.py'))
mode='mtp' if g=='B' else 'base'
write(R/f'SERVICE_{mode}.json',svc_cfg)
def prep(item):
    label,k,x=item
    rec=seal[label][k]
    msg=prompt(rec['trajectory'],rec['stage'],label)
    assert audit(rec['trajectory'],rec['stage'],label,msg)==rec
    p=dict(model='Qwen3.8-27B',messages=msg,chat_template_kwargs=dict(enable_thinking=True),temperature=.6,top_p=.95,return_token_ids=True,cache_salt='m3diag01-20261213-'+label)
    t=tokenize(b.ENDPOINTS[x%2],messages=msg,chat_template_kwargs=p['chat_template_kwargs'],add_generation_prompt=True)
    assert t['tokens'][-2:]==[248068,198] and 0<t['count']<98304
    p.update(max_tokens=98304-t['count'])
    write(R/'REQUESTS'/label/(k+'.json'),p)
    return (k,t['count'],sig(p))
def assemble():
    alljobs={}
    for label in groups:
        (R/'REQUESTS'/label).mkdir(parents=True,exist_ok=True)
        with ThreadPoolExecutor(8) as pool:
            planned=list(pool.map(prep,[(label,k,i) for i,k in enumerate(seal[label])]))
        planned.sort(key=lambda v:-v[1])
        alljobs[label]=[dict(key=k,tokens=n,replica=i%2,request=h) for i,(k,n,h) in enumerate(planned)]
    for j,l in zip(alljobs['A1'],alljobs['A2']):
        assert (j['key'],j['tokens'],j['replica'])==(l['key'],l['tokens'],l['replica'])
        p,q=[read(R/'REQUESTS'/lab/(j['key']+'.json')) for lab in groups[:2]]
        assert p.pop('cache_salt')!=q.pop('cache_salt') and p==q
    write(R/'ORDER.json',alljobs)
    return alljobs
def run(label,plan):
    assert len(plan)==173
    for folder in ['RAW','OUTPUTS']:(R/folder/label).mkdir(parents=True,exist_ok=False)
    prefix=R/'METRICS'/label
    prefix.mkdir(parents=True,exist_ok=False)
    stop=threading.Event(); samples=[]
    def monitor():
        tick=time.monotonic()
        while not stop.wait(max(0,tick+2-time.monotonic())):
            tick+=2
            try:samples.append(dict(t=time.time(),rows=b.metrics(relay)))
            except Exception as ex:samples.append(dict(t=time.time(),error=type(ex).__name__))
            if len(samples)%10==0:write(R/'PROGRESS.json',dict(group=label,sample=samples[-1],count=len(samples)))
    def expire():
        write(R/'TIMEOUT.json',dict(group=label,t=time.time(),seconds=2400))
        os._exit(124)
    def check(job,q):
        k=job['key']; rec=seal[label][k]
        assert sig(q)==job['request'] and q['max_tokens']==98304-job['tokens']
        assert audit(rec['trajectory'],rec['stage'],label,q['messages'])==rec
        assert q['cache_salt']=='m3diag01-20261213-'+label
        assert 'seed' not in q and 'thinking_token_budget' not in q
        return sig(q['messages'])
    items=[(j,read(R/'REQUESTS'/label/(j['key']+'.json'))) for j in plan]
    pre={j['key']:check(j,q) for j,q in items}
    write(prefix/'PRE.json',pre)
    def call(job,q):
        k=job['key'];rep=job['replica']
        assert sig(q['messages'])==pre[k]
        now=time.time()
        try:obj=relay.request(b.ENDPOINTS[rep]+'/v1/chat/completions',q,timeout=None)
        except Exception as err:
            write(R/'RAW'/label/(k+'.json'),dict(request=q,exception=type(err).__name__,start=now,end=time.time()))
            raise
        end=time.time()
        rec=dict(request=q,raw_response=obj,start=now,end=end,elapsed_s=end-now,replica=rep)
        path=R/'RAW'/label/(k+'.json')
        write(path,rec)
        ch=obj['choices'][0];m=ch['message'];body=m.get('content') or ''
        (R/'OUTPUTS'/label/(k+'.md')).write_bytes(body.encode())
        post=check(job,read(path)['request'])
        assert pre[k]==post
        print('saved',label,k,round(end-now,2),obj['usage']['completion_tokens'],flush=True)
        return k,post,rec
    before=barrier()
    sampler=threading.Thread(target=monitor,daemon=True); sampler.start()
    print('START',label,mode,time.time(),flush=True)
    watchdog=threading.Timer(2400,expire);watchdog.daemon=True;watchdog.start()
    with ThreadPoolExecutor(48) as left, ThreadPoolExecutor(48) as right:
        fs=[(left,right)[job['replica']].submit(call,job,q) for job,q in items]
        records=[f.result() for f in fs]
    watchdog.cancel()
    stop.set();sampler.join()
    after=barrier(before)
    write(prefix/'TELEMETRY.json',dict(before=before,after=after,samples=samples))
    post={k:h for k,h,r in records}
    assert post==pre
    write(prefix/'POST.json',post)
    def cost(v):
        k,h,r=v
        o=r['raw_response'];ch=o['choices'][0];rep=r['replica'];q=r['request']
        m=ch['message'];body=m.get('content') or '';thought=m.get('reasoning') or m.get('reasoning_content') or ''
        ids=ch['token_ids'];pos=[j for j,x in enumerate(ids) if x==248069]
        def n(t):return tokenize(b.ENDPOINTS[rep],prompt=t,add_special_tokens=False)['count'] if t else 0
        assert o['usage']['prompt_tokens']==98304-q['max_tokens'] and o['usage']['completion_tokens']==len(ids)
        return k,dict(input=o['usage']['prompt_tokens'],reasoning=n(thought),content=n(body),completion=len(ids),elapsed_s=r['elapsed_s'],finish=ch['finish_reason'],truncated=ch['finish_reason']=='length',empty=not body.strip(),markers=pos,marker_anomaly=len(pos)!=1 or bool(re.search('</?think>',body)),context_limit=len(ids)>=q['max_tokens'],replica=rep)
    with ThreadPoolExecutor(8) as pool:stats=dict(pool.map(cost,records))
    start=min(r['start'] for k,h,r in records);end=max(r['end'] for k,h,r in records)
    summary=dict(requests=stats,judge_wall_s=end-start,start=start,end=end,judge_calls=len(stats),mode=mode,marker_anomalies=sum(v['marker_anomaly'] for v in stats.values()))
    write(prefix/'COST.json',summary)
    print('DONE',label,end-start,'marker',summary['marker_anomalies'],flush=True)
    return summary
todo=[x for x in groups if not (R/'METRICS'/x/'COST.json').exists()]
assert todo and todo==list(groups)[-len(todo):]
plan=assemble() if not (R/'ORDER.json').exists() else read(R/'ORDER.json')
for label in todo:
    z=run(label,plan[label])
    if z['marker_anomalies'] and mode=='mtp':
        write(R/'FALLBACK.json',dict(reason='marker anomaly',group=label,next_groups=list(groups)[groups.index(label)+1:]))
        if label!=groups[-1]:sys.exit(42)

