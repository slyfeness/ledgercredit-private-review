from pathlib import Path as P
import json,hashlib
v2=P('../needs-v2-20261215')
def sha(d):return hashlib.sha256(d).hexdigest()
def put(name,data):
    p=P(name)
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_bytes(data)
m=(v2/'SHA256SUMS').read_bytes()
assert sha(m)=='b0b4aba31cb16ed57803b04cc1bbf338089c87d2b852ccda4d9b7af920541875'
manifest={n:h for h,n in [s.split('  ') for s in m.decode().splitlines()]}
def fetch(n):
    d=(v2/n).read_bytes()
    assert sha(d)==manifest[n],n
    return d
a=json.loads(fetch('V1_AUDIT.json'))
assert a['commit']=='7c8b622f3d78cda6fd8e41ab9fbb67f146bc2169'
for n,h in a['original_code'].items():
    d=(v2/n).read_bytes()
    assert sha(d)==manifest.get(n,h),n
    put(n,d)
for n in ['LOCATIONS.json','V1_AUDIT.json','needs.patch','tests/test_needs_v2.py','tests/test_quotes.py','audit.py']:
    put(n,fetch(n))
for k,info in a['inputs'].items():
    n='inputs/'+k+'.json'
    d=fetch(n)
    q=json.loads(d)['question']
    assert sha(q.encode())==info['sha256']
    for g in ['V2-1','V2-2']:
        assert json.loads(fetch(f'REQUESTS/{g}/{k}.json'))['messages'][1]==dict(role='user',content=q)
    put(n,d)
cfg=json.loads(fetch('config.json'))
assert cfg['needs_retry']==cfg['needs_thinking']==False and cfg['per_replica_limit']==10
cfg.update(auto=['V3-1','V3-2'],needs_prompt='PROMPT_NEEDS_V3.md')
put('config.json',(json.dumps(cfg,indent=2)+'\n').encode())
v2counts=json.loads(fetch('STATS.json'))['counts']
assert len(v2counts)==len(a['inputs'])==20
put('V2_COUNTS.json',(json.dumps(dict(commit='07dd682d801d83cf5608686932131ca1a806499e',counts=v2counts),indent=2)+'\n').encode())
print('V1 and V2 checks OK, exact V2 runtime, 20 questions',flush=True)