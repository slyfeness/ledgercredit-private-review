from run import *
def process(r,i):
 nm=r['alias']
 bodies=P('B/REQUESTS/'+nm+'.json').read_bytes()
 assert sha(bodies)==r['request_sha256']
 raw=P('B/RAW/'+nm+'.json')
 work=P('B/COST/'+nm+'.json')
 start=P('B/VERIFY/'+nm+'.start')
 if not raw.exists():
    if start.exists():raise RuntimeError(nm+' ambiguous attempt; inspect before any recovery')
    v=dict(id=nm,start=utc(),replica=i,input=r['input'],request_sha=r['request_sha256'],step=os.environ['SLURM_STEP_ID'])
    mark(start,v)
    t=time.monotonic()
    resp=requests.post(urls[i]+'/chat/completions',data=bodies,headers={'Content-Type':'application/json'},timeout=None)
    dt=time.monotonic()-t
    if not resp.ok:
        save('B/VERIFY/'+nm+'.http-failure',resp.content)
        resp.raise_for_status()
    save(raw,resp.content)
    mark(P('B/VERIFY/'+nm+'.end'),dict(end=utc(),seconds=dt,raw_sha=sha(resp.content)))
 o=read(raw);ch=o['choices'][0];m=ch['message']
 s=m.get('content') or ''
 save('B/OUTPUTS/'+nm+'.md',s.encode())
 a=read(start);a.update(read('B/VERIFY/'+nm+'.end'))
 u=o['usage'];assert u['prompt_tokens']==r['input']
 ids=ch.get('token_ids') or []
 a.update(output=u['completion_tokens'],finish=ch['finish_reason'],stop=ch.get('stop_reason'),empty=not bool(s.strip()),usage=u,output_ids=len(ids),end_marker=[i for i,v in enumerate(ids) if v==248069])
 mark(work,a);print(a['end'],nm,i,a['output'],a['finish'],a['empty'],flush=True)
def monitor(event):
 with open('B/COST/resources.jsonl','a') as f:
    while not event.is_set():
        try:
            v=subprocess.check_output(['nvidia-smi','-i','1,2,3,4','--query-gpu=index,name,memory.used,memory.total,utilization.gpu','--format=csv,noheader,nounits'],text=True,timeout=10)
            rec=dict(utc=utc(),hardware=[l.split(', ') for l in v.splitlines()],stats=[stat(i) for i in range(2)])
            print(json.dumps(rec),file=f,flush=True)
        except Exception as e:print('monitor',repr(e),flush=True)
        event.wait(2)
