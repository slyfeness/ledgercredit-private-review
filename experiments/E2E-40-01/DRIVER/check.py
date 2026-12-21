from common import *
from pipeline import render,specs,assemble,Job,locations,given,mapped
from tempfile import TemporaryDirectory
cfg=get('config.json');root=P.cwd()
base=get('USED_LOCATIONS.json')
logs=get('LOCATIONS.json')
assert logs=={**base,**get('FIXED_LOCATIONS.json')}
sig={}
with TemporaryDirectory(dir=root.parent) as td:
 tmp=P(td)
 for fn in ['inputs','run']:(tmp/fn).symlink_to(root/fn,target_is_directory=True)
 write(tmp/'LOCATIONS.json',base)
 given(tmp,root/'U6T/GIVEN')
 jobs,lookup,tr=specs(tmp,'pass1',get('run/salt.json')['value'])
 assert len(jobs)==get('PLAN_M2.json')['count']
 assemble(tmp,cfg,lookup,tr,'run')
 render(tmp)
 for k,loc in logs.items():
  verify={}
  rq=get('REQUESTS/'+m+'/'+k+'.json')
  n=get('COST/m3-plan.json')[m][k]['tokens']
  if k in base:
   for f in ['CHAINS/'+k+'.md','LEDGERS/'+k+'.json','RENDERED/'+k+'.md','NEEDS_REF/'+k+'.json']:
    assert digest(tmp/f)==digest(root/f),f
    verify[f]=digest(tmp/f)
   recon=locations(tr[k],loc['log_sha'],dict(input_sha=loc.get('input_sha'),stop=loc['stop']))
   assert recon==loc
   verify['locations_sha256']=hashlib.sha256(js(recon).encode()).hexdigest()
   usr=text(tmp/'RENDERED'/(k+'.md'))
  else:
   usr=text('FIXED/'+k+'.md')
   assert digest(P('FIXED',k+'.md'))==roster[k]['source_sha']
   assert not P('NEEDS_REF',k+'.json').exists()
   assert not P('TRAJECTORIES',k+'.json').exists()
   assert not P('U6T/REQUESTS',arm,k+'.json').exists()
  msg=[dict(role='system',content=text(cfg['prompt'])),dict(role='user',content=usr)]
  q=Job(dict(messages=msg,salt=rq['cache_salt'],think=True),n).payload(n)
  def seal(x):return hashlib.sha256(json.dumps({key:val for key,val in x.items() if key!='cache_salt'},ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
  assert q==rq and seal(q)==seal(rq)
  verify['payload_sha256_without_salt']=seal(q)
  h=P('MAPPED_OUTPUTS',m,k+'.json')
  write(tmp/h,mapped(text(P('OUTPUTS',m,k+'.md')),k,loc)[0])
  assert digest(tmp/h)==digest(root/h)
  verify['mapping_sha256']=digest(tmp/h)
  sig[k]=verify
write('VERIFY.json',sig)
print('Independent render checks passed',len(base),'requests',len(sig))
