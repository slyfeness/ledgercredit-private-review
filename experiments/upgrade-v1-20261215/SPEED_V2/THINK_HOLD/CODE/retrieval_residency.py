"""Switch the Wiki18 Flat index between its pinned CPU original and the GPU clone."""
import json
from contextlib import contextmanager
from pathlib import Path
import os
import time
from urllib.request import build_opener, ProxyHandler, Request

endpoint = "http://127.0.0.1:8000/go2/retrieval-residency"

def set_residency(resident):
    data = json.dumps({"resident":resident}).encode()
    opener = build_opener(ProxyHandler({}))
    req = Request(endpoint,data,{"Content-Type":"application/json"})
    with opener.open(req,timeout=180) as response:
        reply = json.load(response)
    if reply["resident"] is not resident:
        raise RuntimeError("GPU Flat residency acknowledgement disagrees with request")
    return reply

@contextmanager
def resident_for_rollout(timings):
    if os.environ.get("GO2_PAGED_RETRIEVAL")!="1":
        yield
        return
    def record(name, load):
        start=time.perf_counter()
        data=set_residency(load)
        timings["retrieval_index_"+name]=time.perf_counter()-start
        with (Path(os.environ["GO2_CASE"])/"retrieval-residency.jsonl").open("a") as out:
            out.write(json.dumps({"phase":name,**data},allow_nan=False)+"\n")
    record("load",True)
    try:
        yield
    finally:
        record("release",False)
