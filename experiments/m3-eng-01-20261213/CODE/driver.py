import threading,statistics,collections
from pathlib import Path
import time,sys,os,json,hashlib,re
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import service_backend_m2ind as b
from service_backend_m2ind import read,write,digest
R=Path(__file__).resolve().parent

g=R.name
assert g in ('B','A')
P=R.parent.parent/'m3-pilot-10-20261213'
inputs=read(P/'LOCATIONS.json')
assert len(inputs)==20 and not (R/'RAW').exists()
assert version('vllm')=='0.19.1'
cfg=read(P/'CONFIG.json')
assert digest(P/'SHA256SUMS')=='7c6164f68f93d75640d1873b71476d6ebd31be8ba061f06c9c7fb1768a4ec777'
for name in ('service_backend_m2ind.py','mapping.py','split.py','serve_sep.sh','smoke_m2ind.py'):
    assert digest(R/name)==digest(P/name)
for name in ('mapping','split'):assert digest(R/(name+'.py'))==cfg[name+'_sha256']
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

def fingerprint(q):return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def audit(k,rep,q):
    ref=read(P/'RAW'/(k+'.json'))
    old=ref['request']
    assert fingerprint(old)==read(P/'REQUEST_SEAL.json')['sha256']['10'][k]
    assert ref['replica']==rep and q==dict(old,cache_salt='m3-eng-01-'+g+'-'+old['cache_salt'])
    assert q['temperature']==.6 and q['top_p']==.95 and 'seed' not in q and 'thinking_token_budget' not in q
    assert q['chat_template_kwargs']=={'enable_thinking':True}
    assert q['model']=='Qwen3.8-27B' and q['max_tokens']==98304-ref['raw_response']['usage']['prompt_tokens']
    sh=[hashlib.sha256(m['content'].encode()).hexdigest() for m in q['messages']]
    assert sh==[digest(P/'PROMPT_M3.md'),digest(P/'INPUTS'/(k+'.md'))]
    return dict(replica=rep,system=sh[0],user=sh[1],messages=fingerprint(q['messages']),pilot10_messages=fingerprint(old['messages']),payload=fingerprint(q))
jobs=[];checks={}
for k in sorted(inputs,key=lambda k:-inputs[k]['steps']):
    ref=read(P/'RAW'/(k+'.json'))
    rep=ref['replica']
    q=dict(ref['request'],cache_salt='m3-eng-01-'+g+'-'+ref['request']['cache_salt'])
    checks[k]=audit(k,rep,q)
    t=tokenize(b.ENDPOINTS[rep],messages=q['messages'],chat_template_kwargs=q['chat_template_kwargs'],add_generation_prompt=True)
    assert t['tokens'][-2:]==[248068,198] and q['max_tokens']==98304-t['count']
    jobs.append((rep,k,q))
assert collections.Counter(i for i,k,q in jobs)=={0:10,1:10}
write(R/'BEFORE.json',checks)
write(R/'CONFIG.json',dict(group=g,launch=launch,concurrency_per_replica=10,model=q['model'],vllm=version('vllm'),step=svc['step'],allocation=svc['job'],mtp=g=='B',tp=[2,2],budget_field_omitted=True,seed_omitted=True,temperature=.6,top_p=.95,enable_thinking=True,max_tokens='98304 - template prompt tokens',service_start_to_ready_s=ready-float(os.environ['START_TS']),driver=digest(R/'driver.py'),pilot10='2521805a1330ac34152704bf01dec411a9f6ff0a'))
gate=threading.Barrier(21)
b.METRICS+=('num_preemptions_total',)
def idle(s):return all(x['num_requests_running']==x['num_requests_waiting']==0 for x in s)
snap=b.metrics(relay)
assert idle(snap)
print('READY',g,snap)
stop=threading.Event()
samples=[]
def monitor():
    tick=time.monotonic()
    while not stop.wait(max(0,tick+2-time.monotonic())):
        tick+=2
        try:samples.append(dict(t=time.time(),rows=b.metrics(relay)))
        except Exception as ex:samples.append(dict(t=time.time(),error=type(ex).__name__))
        if len(samples)%10==0:write(R/'PROGRESS.json',samples)
def expire():
    write(R/'TIMEOUT.json',dict(t=time.time(),seconds=1500))
    os._exit(124)
for p in ['RAW','OUTPUTS']:(R/p).mkdir()
def one(job):
    rep,k,q=job
    u=b.ENDPOINTS[rep]
    gate.wait()
    now=time.time()
    try:
        raw=relay.request(u+'/v1/chat/completions',q,timeout=None)
    except Exception as ex:
        write(R/'RAW'/(k+'.json'),dict(request=q,exception=type(ex).__name__,start=now,end=time.time()))
        raise
    end=time.time()
    rec=dict(request=q,raw_response=raw,start=now,end=end,elapsed_s=end-now,replica=rep)
    write(R/'RAW'/(k+'.json'),rec)
    m=raw['choices'][0]['message']
    (R/'OUTPUTS'/(k+'.md')).write_text(m.get('content') or '')
    print('finished',g,k,end-now,flush=True)
    return rec

with ThreadPoolExecutor(20) as pool:
    fut=[pool.submit(one,j) for j in jobs]
    sampler=threading.Thread(target=monitor,daemon=True)
    sampler.start()
    alarm=threading.Timer(1500,expire)
    alarm.daemon=True
    alarm.start()
    gate.wait()
    print('start',g,flush=True)
    result=[f.result() for f in fut]
    alarm.cancel()
stop.set();sampler.join()
for i in range(20):
    after=b.metrics(relay)
    if idle(after) and all(y.get('request_success_total',0)-x.get('request_success_total',0)==10 for x,y in zip(snap,after)):break
    time.sleep(1)
write(R/'TELEMETRY.json',dict(before=snap,samples=samples,after=after))
assert idle(after)
post={k:audit(k,rep,read(R/'RAW'/(k+'.json'))['request']) for rep,k,q in jobs}
assert post==checks
write(R/'REQUEST_AUDIT.json',dict(before=checks,after=post))
cost={'arms':{}}
for _ in [0]:
    stats={}
    for (rep,k,q),a in zip(jobs,result):
        o=a['raw_response'];ch=o['choices'][0]
        m=ch['message'];body=m.get('content') or '';thought=m.get('reasoning') or m.get('reasoning_content') or ''
        ids=ch['token_ids']
        pos=[j for j,x in enumerate(ids) if x==248069]
        def n(t):return tokenize(b.ENDPOINTS[rep],prompt=t,add_special_tokens=False)['count'] if t else 0
        assert o['usage']['prompt_tokens']==98304-q['max_tokens']
        stats[k]=dict(input=o['usage']['prompt_tokens'],reasoning=n(thought),content=n(body),completion=o['usage']['completion_tokens'],elapsed_s=a['elapsed_s'],finish=ch['finish_reason'],truncated=ch['finish_reason']=='length',empty=not body.strip(),markers=pos,end_marker_offset=pos[0] if pos else None, autonomous_end=bool(len(pos)==1 and not re.search('</?think>',body)), stop_reason=ch.get('stop_reason'),context_limit=(o['usage']['prompt_tokens']+o['usage']['completion_tokens']>=98304), body_truncated=(ch['finish_reason']=='length' and bool(body.strip())),body_missing=not body.strip(), marker_anomaly=len(pos)!=1 or bool(re.search('</?think>',body)),reasoning_chars=len(thought))
    start=min(a['start'] for a in result)
    end=max(a['end'] for a in result)
    cost['arms'][g]=dict(requests=stats,judge_wall_s=end-start,start=start,end=end,judge_calls=len(stats))
    write(R/'RUNNING_COST.json',cost)
    print('finished arm',g,end-start,flush=True)

write(R/'COST.json',cost['arms'][g])
print('DONE',g,end-start)

