from build import *
import subprocess
subprocess.run(['bash','-n','batch.sh'],check=True)
for f in ['driver.py','build.py','split.py','mapping.py','final_stage.py','service_backend_m2ind.py']:
    raw=P(f).read_bytes()
    assert not pat.search(raw)
    compile(raw,f,'exec')
for f in ['stage.py','final_stage.py','mapping.py','split.py','service_backend_m2ind.py']:
    assert sha(P(f).read_bytes())==hs['CODE/'+f]
z=read('MESSAGE_SEAL.json')
assert len(set(salts.values()))==4
for k in logs:
    assert audit(k)==z[k]
    a,b,c,d=[payload(k,g,100) for g in groups]
    for q in (a,b,c,d):
        assert q.pop('cache_salt') in salts.values() and q['messages'][1]['content']==verified('INPUTS/'+k+'.md')
    assert a==b and c==d and dict(a,messages=c['messages'])==c and c['messages']==ref('RAW/'+k+'.json')['request']['messages']
assert read("PROMPT_AUDIT.json")["diff_matches"]
assert read("LOCATIONS.json")==logs
assert (p16/'batch.sh').read_bytes()==P('batch.sh').read_bytes()
print('All 80 request skeletons verified; 4 salts; Pilot-11 parser and mapping intact')
