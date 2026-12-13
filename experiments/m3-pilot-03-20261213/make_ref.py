from pathlib import Path as P
import json,re
from service_backend_m2ind import read,write
assert not P('SEAL.json').exists()
data=read(P('INPUT_HASHES.json'))['files']
events=[]
types=dict(r='P-ret',u='P-use',e='E',w='W',d='W',t='W',b='转折')
for l in P('REFERENCE/notes.txt').read_text().splitlines():
 if l.isdigit():
    i=l; k='new20c_'+i;continue
 pos,t,obj,why=l.split(' ',3)
 a=t.lstrip('?')[0]
 stage='F' if pos=='F' else 'S'+pos
 events.append(dict(key=i+'-'+t.lstrip('?')+'-'+pos,trajectory=k,stage=stage,kind=types[a],need='C'+t.lstrip('?')[1:],candidate=obj,basis=why,disputed=t.startswith('?'),subtype=dict(w='停滞重试',d='重复确认',t='末尾空转').get(a)))
assert len(set(x['key'] for x in events))==len(events)
paths=[]
for l in P('REFERENCE/paths.txt').read_text().splitlines():
 i,s=l.split(' ',1); actions,note=s.split('|')
 k='new20c_'+i
 a=actions.split('→')
 if i=='01':a=['姻亲','Josef']
 assert len(a)==data[k]['steps']+(i=='15'),(i,len(a))
 for n,obj in enumerate(a,1):
    hits=[x for x in events if x['trajectory']==k and x['stage']=='S'+str(n) and x['kind']=='W']
    paths.append(dict(trajectory=k,unit='S'+str(n),action=obj,W=('待核验' if hits[0]['disputed'] else hits[0]['subtype']) if hits else '保护',context=note))
assert len(paths)==174
write(P('REFERENCE/REF.json'),dict(events=events,steps=paths))
print(len(events),len(paths))
