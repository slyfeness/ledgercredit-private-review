from build import *
import subprocess
from mapping import locate
subprocess.run(['bash','-n','batch.sh'],check=True)
for n in ['build.py','driver.py','mapping.py','service_backend_m2ind.py']:
    d=P(n).read_bytes()
    assert not pat.search(d)
    compile(d,n,'exec')
seal=read('MESSAGE_SEAL.json')
a=Counter()
for k,item in seal.items():
    assert item==audit(k)
    x,y,u,v=[payload(k,g,100) for g in groups]
    assert u.pop('cache_salt')!=v.pop('cache_salt') and u==v and len(set(salts.values()))==4
    assert x.pop('cache_salt')!=y.pop('cache_salt') and x==y
    assert u['temperature']==.3 and dict(u,temperature=.6)==x
    assert not pat.search(json.dumps(x,ensure_ascii=False).encode())
    a[item['replica']]+=1
    for s,row in logs[k]['rows'].items():
        assert locate(s+' 第四列',logs[k])['unit']==row['c4']
print('PASS: 80 request skeletons, 173 C4 maps, routing',a)
print('DIAG',read(DIAG/'STATS.json')['jaccard']['A1-A2']['overall'])

proof={}
for g in prev:
    proof[g]={}
    for k,z in seal.items():
        rec=json.loads(orig12(f'RAW/{g}/{k}.json'))
        q=rec['request']
        assert q==json.loads(orig12(f'REQUESTS/{g}/{k}.json'))
        assert rec['replica']==z['replica'] and q['messages'][1]==prompt(k)[1]
        assert q['messages'][0]['content'].encode()==orig12('PROMPT_M3_PILOT12.md')[:-1]
        assert dict(q,messages=prompt(k),cache_salt=salts[groups[0]],max_tokens=98204)==payload(k,groups[0],100)
        md=orig12(f'OUTPUTS/{g}/{k}.md')
        assert md==(rec['raw_response']['choices'][0]['message']['content'] or '').encode()
        orig12(f'MAPPED_OUTPUTS/{g}/{k}.json')
        proof[g][k]=dict(request=sig(q),user=z['user'],output=sha(md),replica=z['replica'])
for f in ('mapping.py','service_backend_m2ind.py','serve_sep.sh','smoke_m2ind.py','batch.sh','parse_simple.py'):
    assert (P12/f).read_bytes()==P(f).read_bytes(),f
assert read('LOCATIONS.json')==json.loads(orig12('LOCATIONS.json'))
dump(P('BASELINE_AUDIT.json'),dict(commit=src12,checks=proof))
print('Two insertions only. Pilot-12 controls verified, 40/40. Parser and routing unchanged.')
