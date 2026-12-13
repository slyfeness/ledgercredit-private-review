from prepare import *
import m2ind as m
dest=R/'PROBES.json'
assert not dest.exists()
data=[]
for l in Path('targets.txt').read_text().splitlines():
    c,key,a,b=l.split()
    t,s=key.split('.')
    f,meta=m.fragment(traj('new20c_'+t),int(c),int(s))
    assert f
    data.append(dict(column=int(c),key=key,claims=[a,b],source_sha=hashlib.sha256(f.encode()).hexdigest(),final='＋正式作答' in meta.get('pos','')))
calls=[dict(key=t[-2:]+'.'+str(k),call=i,query=q) for t in m.CASES for k,s in enumerate(traj(t)['stages'],1) for i,q in enumerate(s['queries'],1)]
assert len(data)==40 and len(calls)==190
write(dest,dict(probes=data,calls=calls))
write(R/'SEAL.json',{n:sha(R/n) for n in ('targets.txt','PROTOCOL.md','PROBES.json','freeze.py','FREEZE.json')})
print(sha(dest),[d['key'] for d in data if d['final']])
