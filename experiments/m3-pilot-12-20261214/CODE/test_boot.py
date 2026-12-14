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
    assert x.pop('cache_salt')!=y.pop('cache_salt') and x==y
    assert not pat.search(json.dumps(x,ensure_ascii=False).encode())
    a[item['replica']]+=1
    for s,row in logs[k]['rows'].items():
        assert locate(s+' 第四列',logs[k])['unit']==row['c4']
print('PASS: 40 request skeletons, 173 C4 maps, routing',a)
print('DIAG',read(DIAG/'STATS.json')['jaccard']['A1-A2']['overall'])
assert read(SIMPLE/'runtime/GPU_IDLE_M2IND_SERVICE.json')['four_idle']
assert read(SIMPLE/'TIMEOUT.json')['group']=='S2'
old=read(SIMPLE/'MESSAGE_SEAL.json')
assert (SIMPLE/'driver.py').read_text().replace("'S1'","'P12-1'").replace("'S2'","'P12-2'")==P('driver.py').read_text()
for f in ('mapping.py','service_backend_m2ind.py','serve_sep.sh','smoke_m2ind.py','batch.sh','parse_simple.py'):
    assert (SIMPLE/f).read_bytes()==P(f).read_bytes(),f
stored={}
for group,prev in zip(groups,['S1','S2']):
    stored[prev]={}
    for k in seal:
        base=read(SIMPLE/'REQUESTS'/prev/(k+'.json'))
        assert old[k]['messages']==sig(base['messages'])
        assert base['messages'][1]==prompt(k)[1] and old[k]['replica']==seal[k]['replica']
        new=payload(k,group,100)
        diff={z for z in set(base)|set(new) if base.get(z)!=new.get(z)}
        assert diff=={'messages','max_tokens','cache_salt'}
        p=SIMPLE/'RAW'/prev/(k+'.json')
        if not p.exists():continue
        raw=read(p)
        assert raw['request']==base and raw['replica']==seal[k]['replica']
        out=(SIMPLE/'OUTPUTS'/prev/(k+'.md')).read_bytes()
        assert (raw['raw_response']['choices'][0]['message'].get('content') or '').encode()==out
        stored[prev][k]=dict(output=sha(out),request=sig(base),raw=sha(p.read_bytes()))
assert len(stored['S1'])==20 and len(stored['S2'])==19
dump(P('SIMPLE_AUDIT.json'),dict(receipts=stored,excluded=sorted(set(logs)-set(stored['S2'])),same_routing=True,same_user=True))
print('SIMPLE: 40 original user+routes verified; 20 + 19 saved responses, unchanged driver except experiment ids. Missing only:',sorted(set(logs)-set(stored['S2'])))
