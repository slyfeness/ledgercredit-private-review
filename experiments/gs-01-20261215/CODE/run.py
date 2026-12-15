import concurrent.futures as cf, os, re, time, hashlib, pathlib, json, fcntl, uuid, copy, sys, threading
from pathlib import Path
w=Path(__file__).resolve().parents[1]
base=w.parent
e=base/'ledgercredit-m2m3-v1-20261214/dist'
q=base/'ledgercredit-quick-20261215'
out=w/'deliver'
spec=json.loads((w/'CODE/spec.json').read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def gitsha(x):return hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest()
for path,oid in spec['files'].items():
 assert gitsha((e/path).read_bytes())==oid,path
sys.path[:0]=[str(e/'ledgercredit'),str(q/'ledgercredit'),str(q)]
import pipeline as p, quick as quick, service_backend_m2ind as be
save=p.save
read=be.read
groups=['G1','G2','F1','F2']
keys=['new20c_'+x for x in ('06','15','18','19')]
loc=read(e/'LOCATIONS.json');stops=read(e/'STOPS.json')['stops']
sysmsg=(e/'PROMPT_M3_P20_1.md').read_bytes()
def lists():
 cfg=spec['needs']; res={}; byid={}
 for j,which in enumerate(['COARSE','FINE']):
  d={}
  for k in keys:
   lines=cfg[k[-2:]][j].splitlines()
   assert len(lines)==[(6,10),(5,8),(7,9),(6,12)][keys.index(k)][j]
   d[k]={f'C{n}':s for n,s in enumerate(lines,1)}
   res[which[0] if j else 'G',k]='\n'.join('| '+i+' | '+s+' |' for i,s in d[k].items())
  byid[j]=d
  save(out/('NEEDS_'+which+'.json'),d)
 mapping={}
 m=['# 需求对应表','','同一行列出研究者指定的粗需求及对应细项。编号只在各自题目和清单内有效。','']
 for k in keys:
  g,f=byid[0][k],byid[1][k]
  m+=['## '+k,'','| G | 粗粒度 | F | 细粒度 |','|---|---|---|---|']
  mp={i:['C'+str(h) for h in a] for i,a in zip(g,cfg[k[-2:]][2],strict=True)}
  assert sum(mp.values(),[])==list(f)
  mapping[k]=mp
  for i,inds in mp.items():
   m.append('| '+' | '.join([i,g[i],'<br>'.join(inds),'<br>'.join(f[h] for h in inds)])+' |')
  m+=['']
 save(out/'NEEDS_MAPPING.md','\n'.join(m))
 save(out/'NEEDS_MAPPING.json',mapping)
 return res
def parts(user):
 h='## 原题信息需求\n\n| 编号 | 需求 |\n|---|---|\n'
 a,t=user.split(h)
 b,c=t.split('\n\n## 四列思维链\n')
 assert '## 终局' in c and all(re.fullmatch(r'\| C\d+ \| .+ \|',s) for s in b.splitlines())
 return a+h,b,'\n\n## 四列思维链\n'+c
def main():
 assert not (out/'REQUESTS').exists()
 lock=(q/'quick.lock').open('r')
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 health=quick.health(q/'resident')
 print('health',health,flush=True)
 needs=lists()
 relay=be.Relay()
 jobs=[(g,k,list(loc).index(k)%2) for k in keys for g in groups]
 assert sum(j[2] for j in jobs)==8
 before={k:read(e/'REQUESTS/E2E-1'/(k+'.json')) for k in keys}
 def check(g,k,r):
  ref=before[k]
  assert r['messages'][0]==ref['messages'][0] and r['messages'][0]['content'].encode()==sysmsg
  a,b,c=parts(ref['messages'][1]['content'])
  x,y,z=parts(r['messages'][1]['content'])
  assert x.encode()==a.encode() and c.encode()==z.encode() and y==needs[g[0],k]
  rev=copy.deepcopy(r)
  rev['messages'][1]['content']=x+b+z
  assert dict(rev,max_tokens=ref['max_tokens'],cache_salt=ref['cache_salt'])==ref
  assert r==quick.payload(sysmsg.decode(),r['messages'][1]['content'],98304-r['max_tokens'],r['cache_salt'],True,None)
  assert stops[k]==loc[k]['stop']
  return dict(group=g,key=k,system=sha(sysmsg),prefix=sha(x.encode()),rest=sha(z.encode()),table=sha(y.encode()),user=sha((x+y+z).encode()),only_allowed_differences=True)
 def prep(j):
  g,k,i=j
  r=copy.deepcopy(before[k])
  a,b,c=parts(r['messages'][1]['content'])
  r['messages'][1]['content']=a+needs[g[0],k]+c
  r['cache_salt']=uuid.uuid4().hex
  v=relay.request(be.ENDPOINTS[i]+'/tokenize',dict(model=r['model'],messages=r['messages'],add_generation_prompt=True,chat_template_kwargs=r['chat_template_kwargs']),timeout=180)
  r['max_tokens']=98304-v['count']
  a=check(g,k,r)
  return r,dict(a,replica=i,prompt_tokens=v['count'],max_tokens=r['max_tokens'])
 with cf.ThreadPoolExecutor(16) as pool:
  prepared=list(pool.map(prep,jobs))
 assert len(set(r['cache_salt'] for r,a in prepared))==16
 for (g,k,i),(r,a) in zip(jobs,prepared):
  save(out/'REQUESTS'/g/(k+'.json'),r)
  check(g,k,read(out/'REQUESTS'/g/(k+'.json')))
 for i in range(0,16,2):
  assert dict(prepared[i][0],cache_salt=None)==dict(prepared[i+1][0],cache_salt=None)
 save(out/'PROMPT_M3_P20_1.md',sysmsg)
 save(out/'REQUEST_AUDIT.json',[a for r,a in prepared])
 save(out/'LOCATIONS.json',{k:loc[k] for k in keys})
 save(out/'STOPS.json',{k:stops[k] for k in keys})
 save(out/'CONFIG.json',dict(frozen=spec['commit'],job=os.environ['SLURM_JOB_ID'],client_step=os.environ['SLURM_STEP_ID'],health=health,service=dict(model=quick.MODEL,tp=2,mtp=2,context=98304,prefix_cache=True,cuda_graph=512,vllm='0.19.1'),temperature=.6,top_p=.95,enable_thinking=True,independent_salts=16,simultaneous=16,per_replica=8,quick_sha256=sha(Path(quick.__file__).read_bytes())))
 print('input checks passed',flush=True)
 barrier=threading.Barrier(16)
 def send(pair):
  (g,k,i),(req,a)=pair
  barrier.wait(timeout=30)
  start=time.time()
  raw=relay.request(be.ENDPOINTS[i]+'/v1/chat/completions',req,timeout=None)
  end=time.time()
  save(out/'RAW'/g/(k+'.json'),dict(request=req,raw_response=raw,replica=i,start=start,end=end,elapsed=end-start))
  print('returned',g,k,round(end-start,2),raw['usage']['completion_tokens'],raw['choices'][0]['finish_reason'],flush=True)
 with be.Sampler(relay) as mon,cf.ThreadPoolExecutor(16) as pool:
  assert all(x['num_requests_running']==x['num_requests_waiting']==0 for x in mon.before)
  list(pool.map(send,zip(jobs,prepared)))
 save(out/'TELEMETRY.json',dict(before=mon.before,after=mon.after,peak=mon.peak,samples=mon.samples,failures=mon.failures,post_health=quick.health(q/'resident')))
 for j,(r,a) in zip(jobs,prepared):
  g,k,i=j
  saved=read(out/'RAW'/g/(k+'.json'))
  assert saved['request']==r and saved['raw_response']['usage']['prompt_tokens']==a['prompt_tokens']
  check(g,k,saved['request'])
 print('COMPLETED 16',flush=True)
if __name__=='__main__':main()

