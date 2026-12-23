"""Verify identical ranked GPU Flat responses across one release/reload cycle."""
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.request import build_opener, ProxyHandler, Request

from retrieval_residency import set_residency

def search():
    data=json.dumps({"queries":["Synthetic Wikipedia retrieval initialization",
                                "Synthetic geographical information search"],
                     "topk":3,"return_scores":True}).encode()
    req=Request("http://127.0.0.1:8000/retrieve",data,{"Content-Type":"application/json"})
    begin=time.perf_counter()
    with build_opener(ProxyHandler({})).open(req,timeout=35) as resp:
        result=json.load(resp)["result"]
    if len(result)!=2 or any(len(group)!=3 for group in result):
        raise RuntimeError("Unexpected smoke retrieval response size")
    compact=json.dumps(result,ensure_ascii=False,sort_keys=True).encode()
    return hashlib.sha256(compact).hexdigest(),time.perf_counter()-begin

before,first=search()
drop=set_residency(False)
load=set_residency(True)
after,second=search()
if before!=after:
    raise RuntimeError("Native GPU Flat results changed after residency cycle")
record={"queries":2,"topk":3,"full_result_digest":before,"ranked_responses_identical":True,
        "search_seconds_before":first,"search_seconds_after":second,"release":drop,"load":load}
Path(sys.argv[1]).write_text(json.dumps(record,indent=2)+"\n")
print(json.dumps(record))
