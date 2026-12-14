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
    x,y=[payload(k,g,100) for g in groups]
    assert len(set(salts.values()))==2
    assert x.pop('cache_salt')!=y.pop('cache_salt') and x==y
    assert x['temperature']==.6
    assert not pat.search(json.dumps(x,ensure_ascii=False).encode())
    a[item['replica']]+=1
    for s,row in logs[k]['rows'].items():
        assert locate(s+' 第四列',logs[k])['unit']==row['c4']
print('PASS: 40 request skeletons, 173 C4 maps, routing',a)

proof={}
for g in (*prev,*recent):
    origin=orig14 if g in prev else orig15
    proof[g]={}
    for k,z in seal.items():
        rec=json.loads(origin(f'RAW/{g}/{k}.json'))
        q=rec['request']
        assert q==json.loads(origin(f'REQUESTS/{g}/{k}.json'))
        assert rec['replica']==z['replica'] and q['messages'][1]==prompt(k)[1]
        assert q['messages'][0]['content'].encode()==origin(f'PROMPT_M3_PILOT{g[1:3]}.md')[:-1]
        assert dict(q,messages=prompt(k),cache_salt=salts[groups[0]],max_tokens=98204)==payload(k,groups[0],100)
        md=origin(f'OUTPUTS/{g}/{k}.md')
        assert md==(rec['raw_response']['choices'][0]['message']['content'] or '').encode()
        origin(f'MAPPED_OUTPUTS/{g}/{k}.json')
        proof[g][k]=dict(request=sig(q),user=z['user'],output=sha(md),replica=z['replica'])
for f in ('mapping.py','service_backend_m2ind.py','serve_sep.sh','smoke_m2ind.py'):
    assert (P14/f).read_bytes()==P(f).read_bytes(),f
assert read('LOCATIONS.json')==json.loads(orig14('LOCATIONS.json'))
for f in ['parse_simple.py','mapping.py','driver.py','service_backend_m2ind.py']:
    assert P(f).read_bytes()==orig14('CODE/'+f)
assert read('PROMPT_AUDIT.json')['diff_matches']
dump(P('BASELINE_AUDIT.json'),dict(commit15=src15,commit14=src14,checks=proof))
print('Pilot-14 and 15 controls verified 80/80. Same driver, mapping, parser and routing.')
