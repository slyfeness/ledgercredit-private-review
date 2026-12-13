from pathlib import Path as P
import hashlib,json,time
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not P('SEAL.json').exists()
ops=json.loads(P('../m3-pilot-09-20261213/position-replay/bundle/SEAL.json').read_bytes())['ops']
assert all(sha(P(k))==h for k,h in ops.items())
names='RUN_CODEX.md PROMPT_M3.md PROMPT_DIFF.md CONFIG.json LOCATIONS.json INPUT_AUDIT.md driver.py mapping.py service_backend_m2ind.py prepare.py seal.py test_mapping.py split.py test_split.py test_queue.py'.split()+[str(x) for x in sorted(P('INPUTS').glob('*.md'))]
assert len(names)==35
for f in names:
    if f.endswith('.py'):compile(P(f).read_bytes(),f,'exec')
P('SEAL.json').write_text(json.dumps(dict(at=time.time(),files={f:sha(P(f)) for f in names},ops=ops),indent=2)+'\n')
print('sealed')


