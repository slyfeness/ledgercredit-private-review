import sys,json,shutil
from pathlib import Path as P
sys.path.insert(0,str(P('ledgercredit').resolve()))
from pipeline import *
r=P.cwd()
if sys.argv[1]=='m2':
 # MTP phases run in the same Slurm step. Use separate service receipts.
 import os
 step=os.environ['SLURM_STEP_ID']
 if (r/('service-mtp-'+step)).is_dir() and (r/'idle-mtp.json').exists():
  (r/('service-mtp-'+step)).rename(r/('service-needs-'+step))
  (r/'idle-mtp.json').rename(r/'idle-needs.json')
 given(r,r/'U6T/GIVEN')
 jobs,l,t=specs(r,'pass1','test')
 for k,x in jobs.items():
  assert m.N.needs_text(read(r/'NEEDS_REF'/(x['tid']+'.json'))) in x['messages'][1]['content']
 s=Counter(x['column'] for x in jobs.values())
 print(len(jobs),s)
 save(r/'PLAN_M2.json',dict(count=len(jobs),columns=s,skips={k:v['note'] for k,v in l.items() if v['skip']}))
else:
 save(r/'LOCATIONS.json',(r/'AUTO_LOCATIONS.json').read_bytes())
 render(r)
 check=read(r/'COVERAGE.json')
 assert len(check)==37 and sum(z['raw_bodies'] for z in check.values())==read(r/'PLAN_M2.json')['count']==read(r/'COST/m2.json')['valid']
 for k in check:
  b=(r/'RENDERED'/(k+'.md')).read_text()
  assert all('| '+escape(n['id'])+' | '+escape(n['text'])+' |' in b for n in read(r/'U6T/GIVEN'/(k+'.json'))['needs'])
 fixed=read(r/'FIXED_LOCATIONS.json')
 for k in fixed:save(r/'RENDERED'/(k+'.md'),(r/'FIXED'/(k+'.md')).read_bytes())
 save(r/'LOCATIONS.json',{**read(r/'AUTO_LOCATIONS.json'),**fixed})
 print('M3 READY')
