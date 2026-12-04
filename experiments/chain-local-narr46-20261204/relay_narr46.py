"""Relay local client frames through Slurm to assigned loopback ports without files."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys
from threading import Lock
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, ProxyHandler, Request

root=Path(sys.argv[1])
ready=json.loads((root/'READY_MODELS_NARR46.json').read_bytes())
urls=[r['url'].removesuffix('/v1') for r in ready['replicas']]
assert len(urls)==2 and all(urlsplit(u).hostname=='127.0.0.1' for u in urls)
output_lock=Lock()
METRICS=('kv_cache_usage_perc','gpu_cache_usage_perc','spec_decode_num_draft_tokens_total',
         'spec_decode_num_accepted_tokens_total','spec_decode_num_drafts_total','generation_tokens_total','num_requests_running','num_requests_waiting','request_success_total')
kv_gib=[]
for replica in range(2):
    log=(root/f'replica-{replica}'/'server.log').read_text(encoding='utf-8',errors='replace')
    matches=re.findall(r'Available KV cache memory:\s*([0-9.]+)\s*GiB',log,re.I)
    kv_gib.append(float(matches[-1]) if matches else None)

def handle(frame):
    result={'id':frame['id']}
    try:
        payload=frame['payload']
        destination=frame['path']
        assert destination in {'/tokenize','/v1/chat/completions','/v1/models','/metrics'}
        req=Request(urls[frame['replica']]+destination,
                    data=None if payload is None else json.dumps(payload,ensure_ascii=False).encode('utf-8'),
                    headers={'Content-Type':'application/json'})
        with build_opener(ProxyHandler({})).open(req, timeout=frame['timeout']) as response:
            if destination=='/metrics':
                rows=response.read().decode().splitlines()
                values={}
                for key in METRICS:
                    items=[float(row.split()[-1]) for row in rows if
                           row.startswith('vllm:'+key+'{') or row.startswith('vllm:'+key+' ')]
                    if items:
                        values[key]=max(items) if 'usage_perc' in key else sum(items)
                values['kv_capacity_gib_per_gpu']=kv_gib[frame['replica']]
                result['response']=values
            else:
                result['response']=json.load(response)
    except HTTPError as error:
        result['http_status']=error.code
        error.close()
    except Exception as error:
        result['error']=type(error).__name__
    with output_lock:
        print(json.dumps(result,ensure_ascii=True),flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=28) as pool:
        print('R46_RELAY_READY',flush=True)
        for line in sys.stdin.buffer:
            pool.submit(handle,json.loads(line))

