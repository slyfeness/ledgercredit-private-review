"""Offline assembly exerciser. No requests and no written receipts."""
import json
from pathlib import Path
src=Path('driver.py').read_text()
a=src[:src.index('svc=b.wait_ready()')]
b=src[src.index('def build('):src.index("write(R/'REQUEST_SEAL.json'")]
env=dict(__file__='driver.py',cfg=json.loads(Path('CONFIG.json').read_bytes()),tokenize=lambda *a,**kw:dict(count=2000,tokens=[248068,198]))
exec(a,env)
env['b'].ENDPOINTS=['offline0','offline1']
exec(b,env)
tasks=env['work']['11']
assert len(tasks)==len(set(k for i,k,q in tasks))==20
assert all(q['max_tokens']==98304-2000 and len(q['messages'])==2 for i,k,q in tasks)
print('offline queue check',len(tasks),[sum(i==j for i,k,q in tasks) for j in [0,1]])

