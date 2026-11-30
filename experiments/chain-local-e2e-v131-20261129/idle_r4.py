"""Check the existing R4 replicas twice before their authorized shutdown."""
from pathlib import Path
import json
from time import sleep
from urllib.request import build_opener, ProxyHandler
import sys

rec=json.loads(Path(sys.argv[1]).read_bytes())
assert rec['job']=='205054' and rec['step']=='8' and len(rec['replicas'])==2
opener=build_opener(ProxyHandler({}))
def snapshot():
    result=[]
    for row in rec['replicas']:
        with opener.open(row['url'].removesuffix('/v1')+'/metrics',timeout=8) as f:
            lines=[x for x in f.read().decode().splitlines() if not x.startswith('#')]
        counters={}
        for name in ('num_requests_running','num_requests_waiting','request_success_total'):
            metrics=[float(x.split()[-1]) for x in lines if x.startswith('vllm:'+name+'{')]
            assert metrics or name=='request_success_total'
            counters[name]=sum(metrics)
        assert not counters['num_requests_running'] and not counters['num_requests_waiting']
        result.append(counters)
    return result
a=snapshot()
sleep(3)
b=snapshot()
assert a==b
print(json.dumps({'two_idle_snapshots':True,'replicas':b}))

