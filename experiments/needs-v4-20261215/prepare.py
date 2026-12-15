from pathlib import Path as P
import json,hashlib
v3=P('../needs-v3-20261215')
def sha(d):return hashlib.sha256(d).hexdigest()
def put(name,data):
    p=P(name)
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_bytes(data)
m=(v3/'SHA256SUMS').read_bytes()
assert sha(m)=='f801a32521ddb050a07fb4c4d816c5eec89e02224c725b2f4e07a675fd61b021'
manifest={n:h for h,n in [s.split('  ') for s in m.decode().splitlines()]}
def fetch(n):
    d=(v3/n).read_bytes()
    assert sha(d)==manifest[n],n
    return d
a=json.loads(fetch('V1_AUDIT.json'))
assert a['commit']=='7c8b622f3d78cda6fd8e41ab9fbb67f146bc2169'
for n,h in a['original_code'].items():
    d=(v3/n).read_bytes()
    assert sha(d)==manifest.get(n,h),n
    put(n,d)
for n in ['LOCATIONS.json','V1_AUDIT.json','needs.patch','tests/test_needs_v2.py','tests/test_quotes.py','audit.py']:
    put(n,fetch(n))
for k,info in a['inputs'].items():
    n='inputs/'+k+'.json'
    d=fetch(n)
    q=json.loads(d)['question']
    assert sha(q.encode())==info['sha256']
    for g in ['V3-1','V3-2']:
        assert json.loads(fetch(f'REQUESTS/{g}/{k}.json'))['messages'][1]==dict(role='user',content=q)
    put(n,d)
cfg=json.loads(fetch('config.json'))
assert cfg['needs_retry']==cfg['needs_thinking']==False and cfg['per_replica_limit']==10
cfg.update(auto=['V4-1','V4-2'],needs_prompt='PROMPT_NEEDS_V4.md')
put('config.json',(json.dumps(cfg,indent=2)+'\n').encode())
v3counts=json.loads(fetch('STATS.json'))['counts']
assert len(v3counts)==len(a['inputs'])==20
put('V3_COUNTS.json',(json.dumps(dict(commit='c969c7ee417c7f6706972207fbeefda517bcd2c8',counts=v3counts),indent=2)+'\n').encode())
print('V1 and V3 checks OK, exact V3 runtime, 20 questions',flush=True)