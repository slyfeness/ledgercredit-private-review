import threading,os,time,json,sys,re,shlex,statistics
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
import service_backend_m2ind as b
from service_backend_m2ind import read,write,digest
from build import temps,BASE,COMMIT,sig,logs,verified,groups,prompt,audit,payload,pat
R=Path.cwd()
assert R==Path(__file__).resolve().parent
assert version('vllm')=='0.19.1'
from build import recheck, primary, extra
assert recheck()==read(R/'SPLIT_AUDIT.json')
cfg=json.loads(verified('CONFIG.json'))
g=sys.argv[1]
seal=read(R/'MESSAGE_SEAL.json')
assert seal=={k:audit(k) for k in logs}
svc=b.wait_ready()
ready=time.time()
assert svc['job']=='214928' and svc['tp']==2
import shlex
launch=[]
for i in range(2):
    a=shlex.split((R/f'runtime/replica-{i}/launch.txt').read_text())
    a=a[a.index('--tensor-parallel-size'):]
    launch.append(a)
    assert g=='B' and a==cfg['launcher'][i]
    assert json.loads(a[-1])==dict(method='qwen3_5_mtp',num_speculative_tokens=2)
relay=b.Relay()
for i,url in enumerate(b.ENDPOINTS):
    folder=R/f'runtime/replica-{i}'
    assert 'ReasoningConfig(' in (folder/'server.log').read_text(errors='ignore')

    assert relay.request(url+'/tokenize',dict(model='Qwen3.8-27B',prompt='</think>\n\n',add_special_tokens=False))['tokens']==[248069,271]
def tokenize(url,**kw):
    return relay.request(url+'/tokenize',dict(model='Qwen3.8-27B',**kw),timeout=120)


b.METRICS+=('num_preemptions_total',)
def idle(s):return all(x['num_requests_running']==x['num_requests_waiting']==0 for x in s)
def barrier(previous=None,count=0):
    for i in range(60):
        val=b.metrics(relay)
        if idle(val) and (previous is None or sum(y['request_success_total']-x['request_success_total'] for x,y in zip(previous,val))==count):return val
        time.sleep(1)
    raise RuntimeError('idle guard')
svc_cfg=dict(allocation=svc['job'],step=svc['step'],launcher=launch,model='Qwen3.8-27B',vllm=version('vllm'),tp=[2,2],mtp=g=='B',max_tokens='98304 - actual template prompt tokens',concurrency_per_replica=34,order='train 68 together (34+34), then authorized 12 (6+6); four salts',group_order=list(groups),temperature=temps,top_p=.95,seed_omitted=True,thinking_token_budget_omitted=True,enable_thinking=True,read_timeout=None,group_deadline_seconds=3600,request_deadline_seconds=2700,seconds_to_ready=ready-float(os.environ['START_TS']),source=COMMIT,message_seal=digest(R/'MESSAGE_SEAL.json'),driver=digest(R/'driver.py'))
mode='mtp' if g=='B' else 'base'
write(R/f'SERVICE_{mode}.json',svc_cfg)

def prep(pair):
    label,k=pair
    rep=seal[k]['replica'][label]
    t=tokenize(b.ENDPOINTS[rep],messages=prompt(k,label),chat_template_kwargs=dict(enable_thinking=True),add_generation_prompt=True)
    assert t['tokens'][-2:]==[248068,198] and t['count']==len(t['tokens'])
    return (pair,t['count'])
with ThreadPoolExecutor(8) as pool: counts=dict(pool.map(prep,[(u,k) for u in groups for k in seal]))
def check(q,k,label):
    assert q==payload(k,label,counts[label,k]) and seal[k]['messages'][label]==sig(q['messages'])
    assert not pat.search(json.dumps(q,ensure_ascii=False).encode())
    return dict(request=sig(q),messages=sig(q['messages']),tokens=counts[label,k],replica=seal[k]['replica'][label])
def plan():
    for label in groups:
        for folder in ['REQUESTS','OUTPUTS','RAW','METRICS']:
            (R/folder/label).mkdir(parents=True,exist_ok=False)
        pre={}
        for k in seal:
            q=payload(k,label,counts[label,k])
            write(R/'REQUESTS'/label/(k+'.json'),q)
            pre[k]=check(read(R/'REQUESTS'/label/(k+'.json')),k,label)
            if label in groups[1::2]:
                a=read(R/'REQUESTS'/groups[groups.index(label)-1]/(k+'.json'))
                assert a['cache_salt']!=q['cache_salt'] and dict(a,temperature=temps[label],cache_salt=q['cache_salt'])==q
        write(R/'METRICS'/label/'PRE.json',pre)
def run(wave,keys):
    dest=R/'METRICS'/wave
    dest.mkdir()
    size=len(keys)*4
    pre={g:{k:v for k,v in read(dest.parent/g/'PRE.json').items() if k in keys} for g in groups}
    stop=threading.Event()
    samples=[]
    def monitor():
        tick=time.monotonic()
        while not stop.wait(max(0,tick+2-time.monotonic())):
            tick+=2
            try:samples.append(dict(t=time.time(),rows=b.metrics(relay)))
            except Exception as ex:samples.append(dict(t=time.time(),error=type(ex).__name__))
    def expire(k=None,idx=None):
        write(R/'TIMEOUT.json',dict(group=groups,t=time.time(),key=k,attempt=idx,seconds=2700 if k else 3600))
        os._exit(124)
    jobs={(g,k):read(R/'REQUESTS'/g/(k+'.json')) for k in keys for g in groups}
    assert len(jobs)==size and all(pre[g][k]==check(q,k,g) for (g,k),q in jobs.items())
    sync=threading.Barrier(size)
    def call(pair):
        label,k=pair
        rep=seal[k]['replica'][label]
        q=jobs[pair]
        destpath=R/'RAW'/label/(k+'.json')
        attempts=[]
        sync.wait()
        for idx in (1,2):
            timer=threading.Timer(2700,expire,args=(pair,idx));timer.daemon=True;timer.start()
            now=time.time()
            try:o=relay.request(b.ENDPOINTS[rep]+'/v1/chat/completions',q,timeout=None)
            except Exception as exc:
                write(destpath,dict(request=q,exception=type(exc).__name__,start=now,end=time.time()))
                raise
            end=time.time();timer.cancel()
            ch=o['choices'][0];m=ch['message'];ids=ch['token_ids']
            body=m.get('content') or ''
            pos=[i for i,x in enumerate(ids) if x==248069]
            why=[]
            if not body.strip():why.append('empty')
            if len(pos)!=1 or re.search('</?think>',body):why.append('marker_anomaly')
            rec=dict(request=q,raw_response=o,replica=rep,start=now,end=end,elapsed_s=end-now,attempt=idx,issues=why,markers=pos)
            if why and idx==1 and not (ch['finish_reason']=='length' or len(ids)>=q['max_tokens']):
                p=R/'RAW'/'RETRIED'/label/(k+'.json')
                p.parent.mkdir(parents=True,exist_ok=True)
            else:
                p=destpath
                (R/'OUTPUTS'/label/(k+'.md')).write_bytes(body.encode())
            write(p,rec)
            if pat.search(p.read_bytes()):
                print('STOP secret scan',label,k,flush=True);os._exit(77)
            assert check(read(p)['request'],k,label)==pre[label][k]
            print('saved',label,k,idx,round(end-now,3),len(ids),why,flush=True)
            attempts.append((label,k,rec))
            if p==destpath:break
        return attempts
    before=barrier()
    sampler=threading.Thread(target=monitor,daemon=True);sampler.start()
    watch=threading.Timer(max(0,3600-(time.time()-float(os.environ["START_TS"]))),expire);watch.daemon=True;watch.start()
    print('START',groups,mode,time.time(),flush=True)
    with ThreadPoolExecutor(size) as pool:records=[z for a in pool.map(call,jobs) for z in a]
    watch.cancel();stop.set();sampler.join()
    after=barrier(before,len(records))
    write(dest/'TELEMETRY.json',dict(before=before,after=after,samples=samples))
    for label in groups:
        post={k:check(read(R/'RAW'/label/(k+'.json'))['request'],k,label) for k in keys}
        assert post==pre[label]
        (dest/label).mkdir()
        write(dest/label/'POST.json',post)
    def cost(pair):
        label,k,r=pair
        o=r['raw_response'];ch=o['choices'][0];rep=r['replica'];q=r['request']
        m=ch['message'];body=m.get('content') or '';thought=m.get('reasoning') or m.get('reasoning_content') or ''
        ids=ch['token_ids']
        def n(t):return tokenize(b.ENDPOINTS[rep],prompt=t,add_special_tokens=False)['count'] if t else 0
        assert o['usage']['prompt_tokens']==98304-q['max_tokens'] and o['usage']['completion_tokens']==len(ids)
        return dict(group=label,key=k,attempt=r['attempt'],input=o['usage']['prompt_tokens'],reasoning=n(thought),content=n(body),completion=len(ids),elapsed_s=r['elapsed_s'],finish=ch['finish_reason'],truncated=ch['finish_reason']=='length',empty=not body.strip(),markers=r['markers'],marker_anomaly='marker_anomaly' in r['issues'],context_limit=len(ids)>=q['max_tokens'],replica=rep,issues=r['issues'],response_id=o['id'])
    with ThreadPoolExecutor(8) as pool:stats=list(pool.map(cost,records))
    start=min(r['start'] for label,k,r in records);end=max(r['end'] for label,k,r in records)
    summary=dict(attempts=stats,judge_wall_s=end-start,start=start,end=end,judge_calls=len(stats),mode=mode)
    write(dest/'COST.json',summary)
    print('DONE',groups,end-start,'calls',len(stats),flush=True)
plan()
run('train17',primary)
run('extra3',extra)
