from pipeline import *
import service_backend_m2ind as b
from request_m2ind import Telemetry,generate,tokenize
from concurrent.futures import ThreadPoolExecutor
import time,threading,os,statistics,shlex
from importlib.metadata import version
def expire(root,key):
    save(root/'timeout.json',dict(key=key,time=time.time()))
    os._exit(124)
def alarm(root,seconds,key):
    t=threading.Timer(seconds,expire,args=(root,key));t.daemon=True;t.start()
    return t
def ready(root,service,mtp,cfg):
    b.root=service/'runtime'
    b.METRICS+=('num_preemptions_total',)
    svc=b.wait_ready()
    assert svc['job']==cfg['allocation']==os.environ['SLURM_JOB_ID']
    assert version('vllm')=='0.19.1' and svc['tp']==2
    relay=b.Relay()
    launch=[]
    for i,url in enumerate(b.ENDPOINTS):
        p=b.root/('replica-'+str(i))
        args=shlex.split((p/'launch.txt').read_text())
        assert ('--speculative-config' in args)==mtp
        def flag(name):return args[args.index('--'+name)+1]
        if mtp:assert json.loads(flag('speculative-config'))==dict(method='qwen3_5_mtp',num_speculative_tokens=2)
        assert flag('tensor-parallel-size')=='2' and flag('max-model-len')=='98304' and flag('max-cudagraph-capture-size')=='512'
        assert json.loads(flag('reasoning-config'))['reasoning_end_str']=='</think>\n\n' and '--enable-prefix-caching' in args
        assert 'ReasoningConfig(' in (p/'server.log').read_text(errors='ignore')
        assert relay.request(url+'/tokenize',dict(model=cfg['model'],prompt='</think>\n\n',add_special_tokens=False))['tokens']==[248069,271]
        launch.append(args[args.index('--model'):])
    save(root/'COST'/('service-'+service.name+'.json'),dict(job=svc['job'],step=svc['step'],launch=launch))
    return relay
def salt(path):
    if not path.exists():save(path,dict(value=uuid.uuid4().hex))
    return read(path)['value']
def idle(r):
    for _ in range(60):
        ms=b.metrics(r)
        if all(x['num_requests_running']==x['num_requests_waiting']==0 for x in ms):return ms
        time.sleep(1)
    raise RuntimeError('service busy')
def measure(r,t,count):
    for _ in range(15):
        t.after=idle(r)
        if sum(y['request_success_total']-x['request_success_total'] for x,y in zip(t.before,t.after))>=count:break
        time.sleep(1)
    info=t.summary()
    info['preemptions']=sum(y['num_preemptions_total']-x['num_preemptions_total'] for x,y in zip(t.before,t.after))
    return info
class FrozenJob(Job):
    def payload(self,n):return payload(self.spec,n)
def m2(root,cfg,service):
    r=ready(root,service,False,cfg)
    out=root/'run'
    ss=salt(out/'salt.json')
    jobs,lookup,tr=specs(root,'pass1',ss)
    def prep(k):
        s=jobs[k]
        return k,tokenize(r,0,s['messages'],s['think'])
    with ThreadPoolExecutor(10) as workers:lens=dict(workers.map(prep,jobs))
    todo=order(jobs,lens)
    data={k:dict(messages_sha256=m.messages_sha(jobs[k]['messages']),request=payload(jobs[k],lens[k]),input_tokens=lens[k]) for k in todo}
    if (root/'expected.json').exists():
        for k,val in read(root/'expected.json').items():
            req=data[k]['request']
            assert data[k]['messages_sha256']==val['messages_sha256']
            assert sha(json.dumps({n:v for n,v in req.items() if n!='cache_salt'},sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())==val['payload_except_salt']
    save(out/'ORDER.json',todo)
    print('ready',len(todo),flush=True)
    def send(i,k):
        j=FrozenJob(jobs[k],lens[k])
        p=out/'RAW_M2IND'/(j.id+'.json')
        if not p.exists():
            t=alarm(root,cfg['timeout_s'],k)
            generate(r,i%2,j,out)
            t.cancel()
        x=read(p)
        assert x['request']==data[k]['request'] and x['replica']==i%2
        return {f:x[f] for f in ['job_id','valid','usage','sent_at','completed_at','elapsed','finish_reason','retries','messages_sha256']}
    idle(r)
    timer=alarm(root,cfg['group_timeout_s'],'m2')
    with Telemetry(r) as tel:
        with ThreadPoolExecutor(cfg['m2_concurrency']) as a,ThreadPoolExecutor(cfg['m2_concurrency']) as bpool:
            futures=[(a,bpool)[i%2].submit(send,i,k) for i,k in enumerate(todo)]
            rows=[f.result() for f in futures]
    timer.cancel()
    met=measure(r,tel,len(rows))
    summary=dict(calls=len(rows),valid=sum(x['valid'] for x in rows),metrics=met,wall=max(x['completed_at'] for x in rows)-min(x['sent_at'] for x in rows),requests=rows)
    save(root/'COST/m2.json',summary)
    print('returned',summary['valid'],summary['wall'])
    checks=rules.structure_all(root,tr,data,'run')
    save(root/'STRUCTURE.json',checks)
    if summary['valid']!=len(rows):raise RuntimeError('invalid M2 records retained')
    assemble(root,cfg,lookup,tr,'run')
    record(root,'m2',[root/'inputs',root/'NEEDS_REF',HOME/'CONFIG_M2_V1.json',HOME/'PROMPTS'],[root/x for x in ['CHAINS','LEDGERS','COST/m2.json','STRUCTURE.json','run']])

def parse_needs(text,question):
    try:
        clean=text.strip()
        if clean.startswith('```') and clean.endswith('```'):
            clean=re.sub(r'^```(?:json)?\s*','',clean[:-3],flags=re.I)
        return validate(json.loads(clean),question),None
    except ValueError as exc:return None,str(exc)
def joint(root,cfg,service,mode):
    relay=ready(root,service,True,cfg)
    groups=(cfg['judge'] if mode!='needs' else [])+(cfg['auto'] if mode!='m3' else [])
    logs=read(root/'LOCATIONS.json')
    costs=root/'COST'
    salts={g:salt(costs/(g+'-salt.json')) for g in groups}
    assert len(set(salts.values()))==len(groups)
    sources=[root/'LOCATIONS.json',root/'config.json']
    if mode!='m3':sources.extend([root/cfg['needs_prompt'],root/'inputs'])
    if mode!='needs':sources.extend([root/cfg['prompt'],root/'RENDERED'])
    def prepare(pair):
        g,k=pair
        j=g in cfg['judge']
        sp=(root/cfg['prompt' if j else 'needs_prompt']).read_bytes().decode()
        user=(root/'RENDERED'/(k+'.md')).read_bytes().decode() if j else m.load_traj(root/'inputs',k)['question']
        # Preserve the entire supplied system message, including the closing LF.
        messages=[dict(role='system',content=sp),dict(role='user',content=user)]
        thinking=j or cfg.get('needs_thinking',True)
        n=tokenize(relay,0,messages,thinking)
        if n>=cfg['context']:
            save(costs/'CONTEXT.json',dict(group=g,key=k,prompt_tokens=n))
            raise ValueError('context exhausted before generation')
        q=Job(dict(messages=messages,salt=salts[g],think=thinking),n).payload(n)
        assert 'seed' not in q and 'thinking_token_budget' not in q
        p=root/'REQUESTS'/g/(k+'.json')
        if p.exists():assert read(p)==q
        else:save(p,q)
        return pair,(q,n)
    pairs=[(g,k) for k in logs for g in groups]
    with ThreadPoolExecutor(10) as pool:jobs=dict(pool.map(prepare,pairs))
    for arms in [cfg['judge'],cfg['auto']]:
        if arms[0] in groups:
            for k in logs:
                base=jobs[arms[0],k][0]
                assert all(dict(base,cache_salt=salts[g])==jobs[g,k][0] for g in arms)
    plan={}
    for g in groups:
        for i,k in enumerate(logs):
            q,n=jobs[g,k]
            plan[g,k]=dict(replica=i%2,tokens=n,messages=m.messages_sha(q['messages']))
    save(costs/(mode+'-plan.json'),{g:{k:plan[g,k] for k in logs} for g in groups})
    def run(pair):
        g,k=pair
        q,n=jobs[pair];rep=plan[pair]['replica']
        dest=root/'RAW'/g/(k+'.json')
        retry=root/'RAW'/'RETRIED'/g/(k+'.json')
        for attempt in (1,2):
            if dest.exists() or attempt==1 and retry.exists():continue
            timer=alarm(root,cfg['timeout_s'],pair)
            t=time.time()
            o=relay.request(b.ENDPOINTS[rep]+'/v1/chat/completions',q,timeout=None)
            end=time.time();timer.cancel()
            ch=o['choices'][0];ids=ch['token_ids']
            msg=ch['message'];body=msg.get('content') or ''
            marker=ids.count(248069)!=1 or bool(re.search(r'</?think>',body))
            long=ch['finish_reason']=='length' or len(ids)>=q['max_tokens']
            if not q['chat_template_kwargs']['enable_thinking']:
                marker=248069 in ids or bool(msg.get('reasoning') or msg.get('reasoning_content') or re.search(r'</?think>',body))
            again=(g in cfg['judge'] or cfg.get('needs_retry',True)) and attempt==1 and (not body.strip() or marker) and not long
            save(retry if again else dest,dict(request=q,raw_response=o,replica=rep,start=t,end=end,elapsed=end-t,attempt=attempt,marker=marker,long=long,empty=not body.strip()))
            print('returned',g,k,attempt,round(end-t,1),len(ids),ch['finish_reason'],flush=True)
        rec=read(dest)
        assert rec['request']==q
        body=rec['raw_response']['choices'][0]['message'].get('content') or ''
        save(root/'OUTPUTS'/g/(k+'.md'),body)
        return [p for p in (retry,dest) if p.exists()]
    idle(relay)
    print('joint dispatch',len(pairs),cfg['per_replica_limit'],'per replica',flush=True)
    timer=alarm(root,cfg['group_timeout_s'],mode)
    pending=sum(not (root/'RAW'/g/(k+'.json')).exists() for g,k in pairs)
    with Telemetry(relay) as tel:
        with ThreadPoolExecutor(cfg['per_replica_limit']) as a,ThreadPoolExecutor(cfg['per_replica_limit']) as z:
            future=[(a,z)[plan[p]['replica']].submit(run,p) for p in pairs]
            processed=[p for f in future for p in f.result()]
    timer.cancel()
    met=measure(relay,tel,pending+len(processed)-len(pairs))
    def cost(p):
        rec=read(p);q=rec['request'];o=rec['raw_response'];ch=o['choices'][0];msg=ch['message'];rep=rec['replica']
        g,k=p.parent.name,p.stem
        assert q==jobs[g,k][0] and q==read(root/'REQUESTS'/g/(k+'.json'))
        assert o['usage']['prompt_tokens']==jobs[g,k][1] and len(ch['token_ids'])==o['usage']['completion_tokens']
        def tokens(s):
            if not s:return 0
            return relay.request(b.ENDPOINTS[rep]+'/tokenize',dict(model=cfg['model'],prompt=s,add_special_tokens=False),timeout=180)['count']
        return dict(group=g,key=k,input=o['usage']['prompt_tokens'],reasoning=tokens(msg.get('reasoning') or msg.get('reasoning_content')),content=tokens(msg.get('content')),completion=o['usage']['completion_tokens'],finish=ch['finish_reason'],**{f:rec[f] for f in ('replica','start','end','elapsed','attempt','marker','long','empty')})
    with ThreadPoolExecutor(8) as pool:attempts=list(pool.map(cost,processed))
    batch=costs/(mode+'.json')
    save(batch,dict(metrics=met,attempts=attempts,wall=max(x['end'] for x in attempts)-min(x['start'] for x in attempts)))
    destinations=[batch,costs/(mode+'-plan.json')]
    if mode!='m3':
        parsed={}
        for g in cfg['auto']:
            parsed[g]={}
            for k in logs:
                body=(root/'OUTPUTS'/g/(k+'.md')).read_bytes().decode()
                x,error=parse_needs(body,m.load_traj(root/'inputs',k)['question'])
                save(root/'AUTO'/g/(k+'.json'),x or {'error':error})
                parsed[g][k]=dict(ok=x is not None,count=len(x['needs']) if x else None,error=error)
        save(root/'AUTO'/'status.json',parsed)
        destinations.append(root/'AUTO')
    for g in groups:
        destinations.extend(root/f/g for f in ['REQUESTS','OUTPUTS','RAW'])
        if (root/'RAW/RETRIED'/g).exists():destinations.append(root/'RAW/RETRIED'/g)
    record(root,mode,sources,destinations)
    print(mode,'done',len(attempts))

