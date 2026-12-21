from pathlib import Path as P
import sys
r=P.cwd()
sys.path.insert(0,str(r/'ledgercredit'))
from pipeline import *
use=read(r/'AUTO_LOCATIONS.json')
bad=[]
for key in list(use):
 obj=read(r/'U6T/GIVEN'/(key+'.json'))
 try:validate(obj,read(r/'inputs'/(key+'.json'))['question'])
 except ValueError as err:
  assert key=='new20c_11' and str(err)=='invalid need 2'
  bad.append(key)
  del use[key]
assert len(use)==36
save(r/'USED_LOCATIONS.json',use)
save(r/'LOCATIONS.json',use)
given(r,r/'U6T/GIVEN')
jobs,l,t=specs(r,'pass1','test')
for k,x in jobs.items():
 assert m.N.needs_text(read(r/'NEEDS_REF'/(x['tid']+'.json'))) in x['messages'][1]['content']
s=Counter(x['column'] for x in jobs.values())
print(len(jobs),s)
save(r/'PLAN_M2.json',dict(count=len(jobs),columns=s,skips={k:v['note'] for k,v in l.items() if v['skip']},blocked=bad))
