from prepare import *
import time,requests,subprocess,threading,concurrent.futures as cf,queue,sys,fcntl,shlex,traceback
R=P('/file_storage02/home/ACCOUNT/lanyi/ledger-grpo-pilot/M4-27B-SPEED-20261228/finalist')
os.environ['NO_PROXY']='*'

manifest=read('MANIFEST.json')
cfg=read(R/'runtime/READY_MODELS_M2IND.json')
urls=[d['url'] for d in cfg['replicas']]
assert len(urls)==2 and cfg['tp']==2
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(path,b):
 p=P(path);part=p.with_suffix(p.suffix+'.part')
 with part.open('wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 part.replace(p)
def mark(p,d):save(p,json.dumps(d,ensure_ascii=False,indent=2).encode())
def stat(i):
 r=requests.get(urls[i][:-3]+'/metrics',timeout=10);r.raise_for_status()
 import re
 a={k:float(v) for k,v in re.findall(r'^vllm:(num_requests_running|num_requests_waiting|num_preemptions_total|kv_cache_usage_perc|generation_tokens_total)\{[^}]+\} (\S+)',r.text,re.M)}
 assert len(a)==5
 return a
def idle(i):
 x=stat(i)
 return x['num_requests_running']==0 and x['num_requests_waiting']==0
def verify():
 assert len(manifest)==40 and len({r['alias'] for r in manifest})==40
 wc=read('VERIFY/weights.json')
 services=[]
 for i,u in enumerate(urls):
    meta=requests.get(u+'/models',timeout=10).json()['data'][0]
    args=shlex.split((R/f'runtime/replica-{i}/launch.txt').read_text())
    assert meta['id']=='Qwen3.8-27B' and meta['max_model_len']==131072 and args[args.index('--model')+1]==wc['model']
    assert args[args.index('--tensor-parallel-size')+1]=='2' and args[args.index('--dtype')+1]=='bfloat16'
    assert json.loads(args[args.index('--speculative-config')+1])['num_speculative_tokens']==3
    services.append(dict(id=i,url=u,args=args,version=requests.get(u[:-3]+'/version').json()))
 assert sha((model/'chat_template.jinja').read_bytes())==wc['template']
 def test(r):
    nm=r['alias']
    body=P('A/REQUESTS/'+nm+'.json').read_bytes()
    assert sha(body)==r['request_sha256']
    req=json.loads(body)
    t=P('TRAJECTORIES/'+nm+'.json').read_bytes()
    assert sha(t)==r['sha256']
    raw=json.loads(t);u,ix=render(raw,read('NEEDS/'+nm[:3]+'.json'))
    assert ix==read('LOCATIONS/'+nm+'.json') and u==P('RENDERED/'+nm+'.md').read_text()
    assert req['messages']==[dict(role='system',content=pr),dict(role='user',content=for_a(u))]
    assert req['max_tokens']==98304-r['input'] and 'seed' not in req
    q={k:req[k] for k in ('model','messages','chat_template_kwargs')}
    resp=requests.post(urls[0][:-3]+'/tokenize',json=q,timeout=120)
    resp.raise_for_status();info=resp.json()
    assert info['count']==r['input'] and sha(json.dumps(info['tokens'],separators=(',',':')).encode())==r['prompt_ids_sha'],(nm,info['count'],r['input'])
    return dict(alias=nm,actual=info['count'],hash=r['prompt_ids_sha'],remaining=req['max_tokens'])
 with cf.ThreadPoolExecutor(3) as pool:checks=list(pool.map(test,manifest))
 mark('VERIFY/tokenization.json',checks)
 mark('CONFIG.json',dict(model=wc['model'],weights='VERIFY/weights.json',server=services,step=cfg['job']+'.'+cfg['step'],service_started=(R/'START_UTC').read_text().strip(),service_ready='2026-12-28T13:29:49Z',original_load_s=158,reused=True,service_context=131072,experiment_context=98304,temperature=.6,top_p=.95,n=1,thinking=True,seed=None,mtp=3,replicas=2,tp=2,max_concurrency_per_replica=32,system_sha=sha(pr.encode()),sampling='no seed, original chat template, no separate thinking limit',prompt_budget='98304 - prompt_tokens',verified=utc(),steps=os.environ['SLURM_STEP_ID']))
 print(utc(),'tokenized',len(checks),max(x['actual'] for x in checks),flush=True)
def process(r,i):
 nm=r['alias']
 bodies=P('A/REQUESTS/'+nm+'.json').read_bytes()
 assert sha(bodies)==r['request_sha256']
 raw=P('A/RAW/'+nm+'.json')
 work=P('A/COST/'+nm+'.json')
 start=P('VERIFY/'+nm+'.start')
 if not raw.exists():
    if start.exists():raise RuntimeError(nm+' ambiguous attempt; inspect before any recovery')
    v=dict(id=nm,start=utc(),replica=i,input=r['input'],request_sha=r['request_sha256'],step=os.environ['SLURM_STEP_ID'])
    mark(start,v)
    t=time.monotonic()
    resp=requests.post(urls[i]+'/chat/completions',data=bodies,headers={'Content-Type':'application/json'},timeout=None)
    dt=time.monotonic()-t
    if not resp.ok:
        save('VERIFY/'+nm+'.http-failure',resp.content)
        resp.raise_for_status()
    save(raw,resp.content)
    mark(P('VERIFY/'+nm+'.end'),dict(end=utc(),seconds=dt,raw_sha=sha(resp.content)))
 o=read(raw);ch=o['choices'][0];m=ch['message']
 s=m.get('content') or ''
 save('A/OUTPUTS/'+nm+'.md',s.encode())
 a=read(start);a.update(read('VERIFY/'+nm+'.end'))
 u=o['usage'];assert u['prompt_tokens']==r['input']
 ids=ch.get('token_ids') or []
 a.update(output=u['completion_tokens'],finish=ch['finish_reason'],stop=ch.get('stop_reason'),empty=not bool(s.strip()),usage=u,output_ids=len(ids),end_marker=[i for i,v in enumerate(ids) if v==248069])
 mark(work,a);print(a['end'],nm,i,a['output'],a['finish'],a['empty'],flush=True)
def monitor(event):
 with open('A/COST/resources.jsonl','a') as f:
    while not event.is_set():
        try:
            v=subprocess.check_output(['nvidia-smi','-i','1,2,3,4','--query-gpu=index,name,memory.used,memory.total,utilization.gpu','--format=csv,noheader,nounits'],text=True,timeout=10)
            rec=dict(utc=utc(),hardware=[l.split(', ') for l in v.splitlines()],stats=[stat(i) for i in range(2)])
            print(json.dumps(rec),file=f,flush=True)
        except Exception as e:print('monitor',repr(e),flush=True)
        event.wait(2)
def main():
 lock=open('VERIFY/.lock','a')
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 root=P(os.getenv('P3_ROOT','/file_storage02/home/ACCOUNT/lanyi/ledger-grpo-pilot/Direct-40-P3-public/gitdir/experiments/Direct-40-P3'))
 for k in ('weights','template','tokenizer','version'):
    assert read('VERIFY/weights.json')[k]==read(root/'VERIFY/weights.json')[k]
 assert len(read('VERIFY/P3_P5A_INPUT_DIFF.json'))==40
 verify()
 for item in read('CONFIG.json')['server']:
    args=item['args']
    assert item['version']['version']=='0.19.1'
    assert args[args.index('--max-num-seqs')+1]=='32' and '--enable-prefix-caching' in args
    def flags(cmd):
        pos=[i for i,x in enumerate(cmd) if x.startswith('--')]
        return {cmd[a]:cmd[a+1:b] for a,b in zip(pos,pos[1:]+[len(cmd)]) if cmd[a] not in ('--port','--speculative-config','--max-num-seqs','--model')}
    assert flags(args)==flags(read(root/'CONFIG.json')['server'][item['id']]['args'])
 groups=[[],[]]
 totals=[0,0]
 ordered=sorted(manifest,key=lambda r:-r['input'])
 for j in range(0,40,2):
    first=0 if totals[0]<=totals[1] else 1
    for i,r in zip((first,1-first),ordered[j:j+2]):
        groups[i].append(r)
        totals[i]+=r['input']
 mark('VERIFY/dispatch.json',dict(inputs=totals,aliases=[[m['alias'] for m in g] for g in groups]))
 print('dispatch',totals,flush=True)
 for r in ordered:
    nm=r['alias']
    if P('VERIFY/'+nm+'.start').exists() and not P('A/RAW/'+nm+'.json').exists():
        raise RuntimeError('inspect incomplete request '+nm)
 while not all(idle(i) for i in range(2)):time.sleep(3)
 for i in range(2):
    mark('VERIFY/slot'+str(i)+'.json',dict(utc=utc(),before=stat(i)))
 event=threading.Event()
 th=threading.Thread(target=monitor,args=(event,),daemon=True);th.start()
 with cf.ThreadPoolExecutor(40) as pool:
    pending={pool.submit(process,r,i):r['alias'] for i,g in enumerate(groups) for r in g if not P('A/COST/'+r['alias']+'.json').exists()}
    for w in cf.as_completed(pending):
        try:w.result()
        except Exception:
            save('VERIFY/'+pending[w]+'.failure',traceback.format_exc().encode())
            print('ERROR',pending[w],flush=True)
 event.set();th.join(12)
 assert len(list(P('A/COST').glob('B*.json')))==40
 mark('VERIFY/INFERENCE_DONE.json',dict(ended=utc(),n=40,after=[stat(i) for i in range(2)]))
if __name__=='__main__':main()
