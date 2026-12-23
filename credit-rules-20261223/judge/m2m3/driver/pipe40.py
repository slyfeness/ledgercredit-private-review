from pathlib import Path
import json,os,sys,shlex,threading,queue,inspect,textwrap,time,traceback,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor as Pool,as_completed
from importlib.metadata import version
root=Path.cwd()
sys.path[:0]=[str(root/'ledgercredit'),str(root/'U6_SOURCE')]
from pipeline import *
import live,quick_u6 as u,service_backend_m2ind as b
from live import alarm,FrozenJob,tokenize,generate,Telemetry
from tempfile import TemporaryDirectory
cfg=read(root/'config.json')
g=cfg['judge'][0];ua='U6T-1'
auto=read(root/'AUTO_LOCATIONS.json');fixed=read(root/'FIXED_LOCATIONS.json')
logs={**auto,**fixed}
costs=root/'COST'
system=(root/'U6_SOURCE/PROMPT_NEEDS_U6.md').read_bytes().decode()
us=live.salt(costs/'U6T-salt.json');s2=live.salt(root/'run/salt.json');s3=live.salt(costs/(g+'-salt.json'))
salts={us,s2,s3}
prev=Path(os.environ['e'])/'data'
assert len(salts)==3 and not salts.intersection([read(prev/'run/salt.json')['value'],read(prev/'COST/U6T-E2E-01-salt.json')['value']])
service=Path(sys.argv[1]);b.root=service/'runtime'
if 'num_preemptions_total' not in b.METRICS:b.METRICS+=('num_preemptions_total',)
relay=b.Relay()
jobs={};plan={};tasks=queue.Queue();sent=[];timeline=dict()
m2jobs={};m2data={};m2lk={};m2tr={};m2res={};urows={};processed=[]
locker=threading.Lock()
livecode=inspect.getsource(live.joint)
exec(textwrap.dedent(livecode[livecode.index('    def run(pair)'):livecode.index('    idle(relay)')]))
exec(textwrap.dedent(livecode[livecode.index('    def cost(p)'):livecode.index('    with ThreadPoolExecutor(8)')]))
def boot(rep,mtp,folder):
 p=b.root/folder
 args=shlex.split((p/'launch.txt').read_text())
 def flag(name):return args[args.index('--'+name)+1]
 assert flag('model')==read(root/'CONFIG_M2_V1.json')['model_path']
 assert flag('max-model-len')=='98304' and flag('tensor-parallel-size')=='2' and flag('max-cudagraph-capture-size')=='512'
 assert '--enable-prefix-caching' in args and ('--speculative-config' in args)==mtp
 if mtp:assert json.loads(flag('speculative-config'))==dict(method='qwen3_5_mtp',num_speculative_tokens=2)
 assert json.loads(flag('reasoning-config'))['reasoning_end_str']=='</think>\n\n' and 'ReasoningConfig(' in (p/'server.log').read_text(errors='ignore')
 assert relay.request(b.ENDPOINTS[rep]+'/tokenize',dict(model=cfg['model'],prompt='</think>\n\n',add_special_tokens=False))['tokens']==[248069,271]
 save(costs/('launch-'+folder+'.json'),args)
def need(k):
 d=root/'U6T';n=k+'.json';key=d/'RAW'/ua/n
 question=read(root/'QUESTIONS'/n)['question']
 assert question==read(root/'inputs'/n)['question']
 if not key.is_file():
  msg=u.payload(system,question,1,us,True,None)['messages']
  nt=tokenize(relay,1,msg,True)
  q=u.payload(system,question,nt,us,True,None)
  if k.startswith('new'):assert dict(read(Path(os.environ['u'])/'REQUESTS'/ua/n),cache_salt=us)==q
  save(d/'REQUESTS'/ua/n,q)
  t=time.time()
  raw=relay.request(b.ENDPOINTS[1]+'/v1/chat/completions',q,timeout=None)
  end=time.time()
  save(key,dict(request=q,raw_response=raw,replica=1,elapsed=end-t,start=t,end=end))
 r=read(key);body,info=u.response(r['raw_response'],r['request'])
 par=u.parse('needs',body,dict(user=question))
 save(d/'PARSED'/ua/n,par);save(d/'OUTPUTS'/ua/(k+'.md'),body)
 msg=r['raw_response']['choices'][0]['message'];save(d/'THINK'/ua/(k+'.txt'),msg.get('reasoning') or msg.get('reasoning_content') or '')
 obj=dict(question=question,needs=[x['raw'] for x in par['data']['items']])
 save(d/'GIVEN'/n,obj);validate(obj,question);save(root/'NEEDS_REF'/n,(d/'GIVEN'/n).read_bytes())
 urows[k]=dict(group=ua,key=k,parsed=par['ok'],items=len(obj['needs']),**{x:r[x] for x in ['start','end','elapsed']},**info)
 print('NEEDS',k,len(obj['needs']),par['ok'],info['flags'],flush=True)
 return k
def frozen_m2(key):
 spec=m2jobs[key]
 j=FrozenJob(spec,m2data[key]['input_tokens'])
 p=root/'run/RAW_M2IND'/(j.id+'.json')
 if not p.exists():
  sent.append(key)
  timer=alarm(root,cfg['timeout_s'],key)
  generate(relay,0,j,root/'run')
  timer.cancel()
 else:sent.append(key)
 x=read(p)
 assert x['request']==m2data[key]['request'] and x['replica']==0 and x['valid'],key
 m2res[key]={f:x[f] for f in ['job_id','valid','usage','sent_at','completed_at','elapsed','finish_reason','retries','messages_sha256']}
 return key
def per_question(k):
 with TemporaryDirectory(dir=root.parent) as d:
  tr=Path(d)
  for f in ['inputs','NEEDS_REF','run']:(tr/f).symlink_to(root/f,target_is_directory=True)
  save(tr/'LOCATIONS.json',{k:auto[k]})
  specs0,lookup,ts=specs(tr,'pass1',s2)
  m2tr.update(ts);m2lk.update(lookup);m2jobs.update(specs0)
  def length(key):return key,tokenize(relay,0,specs0[key]['messages'],specs0[key]['think'])
  lens=dict(prep.map(length,specs0))
  todo=order(specs0,lens)
  for key in todo:
   x=specs0[key]
   m2data[key]=dict(messages_sha256=m.messages_sha(x['messages']),request=payload(x,lens[key]),input_tokens=lens[key])
  with locker:fs=[workers.submit(frozen_m2,key) for key in todo]
  for r in as_completed(fs):r.result()
  done=max(m2res[key]['completed_at'] for key in todo)
  assemble(tr,cfg,lookup,ts,'run')
  render(tr)
  for f in ['CHAINS/'+k+'.md','LEDGERS/'+k+'.json','RENDERED/'+k+'.md']:save(root/f,(tr/f).read_bytes())
  save(root/'PER_TRAJECTORY'/(k+'.json'),dict(log=read(tr/'LOCATIONS.json')[k],coverage=read(tr/'COVERAGE.json')[k]))
  timeline[k]=dict(m2_end=done,queued=time.time())
  tasks.put(k);print('CHAIN',k,len(todo),flush=True)
def m3worker(i):
 while True:
  k=tasks.get()
  if k is None:return
  p=root/'REQUESTS'/g/(k+'.json')
  msg=[dict(role='system',content=(root/cfg['prompt']).read_bytes().decode()),dict(role='user',content=(root/'RENDERED'/(k+'.md')).read_bytes().decode())]
  nt=tokenize(relay,i,msg,True)
  q=Job(dict(messages=msg,salt=s3,think=True),nt).payload(nt)
  if p.exists():assert read(p)==q
  else:save(p,q)
  jobs[g,k]=q,nt
  plan[g,k]=dict(replica=i,tokens=nt,messages=m.messages_sha(q['messages']))
  items=run((g,k))
  processed.extend(items)
  timeline[k].update(replica=i,m3_start=read(items[0])['start'],m3_end=read(items[-1])['end'])
  save(root/'TIMES'/(k+'.json'),timeline[k])
def gpu_watch():
 while not stop_event.is_set():
  cpu=subprocess.run(['nvidia-smi','--id='+os.environ['CUDA_VISIBLE_DEVICES'],'--query-gpu=index,memory.used,utilization.gpu','--format=csv,noheader,nounits'],capture_output=True,text=True)
  with open('COST/hardware.jsonl','a') as f:print(json.dumps(dict(t=time.time(),readings=cpu.stdout)),file=f)
  stop_event.wait(5)
def perf(rows):return max(a['end'] for a in rows)-min(a['start'] for a in rows)
def window(tel,lo,hi):
 s=[a for a in tel.snapshots if lo-2<=a['at']<=hi+2]
 peak=[];pre=0
 for i in [0,1]:
  rr=[a['replicas'][i] for a in s]
  peak.append(max([r.get('kv_cache_usage_perc',0) for r in rr] or [0]))
  pre+=sum(max(v['num_preemptions_total']-w['num_preemptions_total'],0) for v,w in zip(rr[1:],rr))
 return dict(peak_kv_fraction=peak,preemptions=pre,telemetry_failures=tel.failures,samples=len(s))
if sys.argv[1]=='check':
 print('ready',len(logs),len(auto),len(fixed),run.__name__,cost.__name__);quit()
svc=b.wait_ready()
assert cfg['allocation']==os.environ['SLURM_JOB_ID']==svc['job'] and svc['tp']==2 and version('vllm')=='0.19.1'
boot(0,False,'replica-0');boot(1,True,'replica-1');live.idle(relay)
save(root/'LOCATIONS.json',logs)
save(root/'U6T/CONFIG.json',dict(enabled=True,budget=None,salt=us,model=cfg['model'],replica=1,source=digest(root/'U6_SOURCE/quick_u6.py')))
save(root/'U6T/SYSTEM.md',system)
stop_event=threading.Event()
threading.Thread(target=gpu_watch,daemon=True).start()
with Telemetry(relay) as tel,Pool(20) as judge,Pool(48) as workers,Pool(12) as prep,Pool(37) as start,Pool(37) as tracks:
 for k in fixed:
  save(root/'RENDERED'/(k+'.md'),(root/'FIXED'/(k+'.md')).read_bytes());timeline[k]=dict(queued=time.time());tasks.put(k)
 js=[judge.submit(m3worker,1) for _ in range(10)]
 tt=[]
 try:
  for v in as_completed([start.submit(need,k) for k in auto]):tt.append(tracks.submit(per_question,v.result()))
 except BaseException:
  for v in js:tasks.put(None)
  raise
 ur=list(urows.values())
 save(root/'U6T/STATS.json',dict(requests=ur,wall_seconds=perf(ur),metrics=window(tel,min(y['start'] for y in ur),max(y['end'] for y in ur))))
 print('NEEDS FINISHED',len(ur),flush=True)
 try:
  for v in as_completed(tt):v.result()
 except BaseException:
  for v in js:tasks.put(None)
  raise
 print('All M2 finished. Switching drained base replica to MTP.',len(m2res),flush=True)
 save(root/'run/ORDER.json',sent)
 save(root/'PLAN_M2.json',dict(count=len(m2res),columns=Counter(a['column'] for a in m2jobs.values()),skips={k:v['note'] for k,v in m2lk.items() if v['skip']}))
 rr=[m2res[k] for k in sent]
 lo=min(r['sent_at'] for r in rr); hi=max(r['completed_at'] for r in rr)
 save(costs/'m2.json',dict(calls=len(rr),valid=sum(x['valid'] for x in rr),wall=hi-lo,requests=rr,metrics=window(tel,lo,hi)))
 save(root/'COVERAGE.json',{k:read(root/'PER_TRAJECTORY'/(k+'.json'))['coverage'] for k in auto})
 assert relay.request(b.ENDPOINTS[0]+'/metrics')['num_requests_running']==0
 if tasks.qsize():
  (service/'DRAINED_0').touch()
  for l1 in range(900):
   if (service/'MTP_0').exists():break
   time.sleep(2)
  assert (service/'MTP_0').exists()
  boot(0,True,'mtp-0')
  js.extend(judge.submit(m3worker,0) for _ in range(10))
 for v in js:tasks.put(None)
 for v in as_completed(js):v.result()
 assert len(plan)==40
 save(costs/'m3-plan.json',{g:{k:plan[g,k] for k in logs}})
 with Pool(8) as cp:attempts=list(cp.map(cost,processed))
 live.idle(relay)
stop_event.set()
save(costs/'performance.json',tel.snapshots)
save(costs/'m3.json',dict(attempts=attempts,wall=perf(attempts),metrics=window(tel,min(y['start'] for y in attempts),max(y['end'] for y in attempts))))
save(root/'STRUCTURE.json',rules.structure_all(root,m2tr,m2data,'run'))
mapping(root,cfg)
print('MAPPED',len(plan))
