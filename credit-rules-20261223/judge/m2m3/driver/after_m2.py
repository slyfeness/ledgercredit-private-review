import sys
from pathlib import Path as P
r=P.cwd()
sys.path.insert(0,str(r/'ledgercredit'))
from pipeline import *
used=read(r/'USED_LOCATIONS.json')
save(r/'LOCATIONS.json',used)
render(r)
check=read(r/'COVERAGE.json')
assert set(check)==set(used) and sum(z['raw_bodies'] for z in check.values())==read(r/'PLAN_M2.json')['count']==read(r/'COST/m2.json')['valid']
for k in check:
 b=(r/'RENDERED'/(k+'.md')).read_text()
 assert all('| '+escape(n['id'])+' | '+escape(n['text'])+' |' in b for n in read(r/'NEEDS_REF'/(k+'.json'))['needs'])
fixed=read(r/'FIXED_LOCATIONS.json')
for k in fixed:save(r/'RENDERED'/(k+'.md'),(r/'FIXED'/(k+'.md')).read_bytes())
save(r/'LOCATIONS.json',{**used,**fixed})
print('M3 READY')
