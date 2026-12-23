import os,json,sys,time,urllib.request,urllib.error,pathlib
port=os.getenv('PORT','8000')
base=f'http://127.0.0.1:{port}'
http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(route,body=None):
 req=urllib.request.Request(base+'/'+route,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
 with http.open(req,timeout=120) as h:return json.load(h)
t0=float(sys.argv[1])
pid=int(sys.argv[2])
while True:
 os.kill(pid,0)
 if time.time()-t0>480:raise TimeoutError('service did not start')
 try:status=get('health');break
 except urllib.error.URLError:time.sleep(.1)
assert status['resident'] and status['rows']==14177212
dt=time.time()-t0
print('HTTP ready',dt,flush=True)
qs=['Which city is the capital of Japan?','Where is Mount Kilimanjaro?','Who wrote Pride and Prejudice?','Who painted the Mona Lisa?','What is the chemical symbol for gold?']
def probe():
 t=time.perf_counter()
 rows=[]
 for q in qs:
  response=get('retrieve',dict(query=q))['result'][0]
  assert len(response)==status['topk']
  assert all(x.get('id') and x.get('contents') for x in response)
  rows.append(response)
 return rows,time.perf_counter()-t
rows,first=probe()
warm,hot=probe()
assert warm==rows
start=time.perf_counter()
batch=get('retrieve',dict(queries=qs,topk=5,return_scores=True))['result']
batched=time.perf_counter()-start
assert len(batch)==5 and all(len(r)==5 and all(isinstance(x['score'],float) and x['document']['contents'] for x in r) for r in batch)
rec=dict(health=status,seconds=dt,cold_qps=len(qs)/first,warm_qps=len(qs)/hot,batch5_qps=len(qs)/batched,queries=qs,first_titles=[r[0]['contents'].split('\n')[0] for r in rows],ids=[[x['id'] for x in r] for r in rows])
if sys.argv[3]=='test':
 res='go2/retrieval-residency'
 off=get(res,dict(resident=False))
 assert off['changed'] and not off['resident']
 assert not get('health')['resident']
 on=get(res,dict(resident=True))
 assert on['changed'] and on['resident']
 back,dt=probe()
 assert rows==back
 rec.update(released=off,restored=on,identical=True)
f=pathlib.Path('logs')/('probe.'+os.environ['SLURM_JOB_ID']+'.'+os.environ['SLURM_STEP_ID']+'.json')
f.write_text(json.dumps(rec,indent=2,ensure_ascii=False))
print(json.dumps(rec),flush=True)
