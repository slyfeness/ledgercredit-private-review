from pathlib import Path
import sys
import time
import json
import re
import http.client
from urllib.parse import urlsplit
from v112_runner import read, atomic, dump
from datetime import datetime, timezone

root=Path(sys.argv[1])
receipt=read(root/"RUN_RECEIPT.json")
verified=read(root/"VERIFIED.json")
service=read(root/"SERVICE_RECEIPT.json")
assert receipt["model_requests"]==verified["requests"] and service["job"]=="198830"
samples=[]
for attempt in range(2):
    replicas=[]
    for endpoint in service["endpoints"]:
        p=urlsplit(endpoint)
        assert p.hostname=="127.0.0.1"
        c=http.client.HTTPConnection("127.0.0.1",p.port,timeout=8)
        try:
            c.request("GET","/metrics")
            r=c.getresponse()
            assert r.status==200
            text=r.read().decode()
        finally:
            c.close()
        counts={}
        for metric in ("num_requests_running","num_requests_waiting","request_success_total"):
            values=re.findall(r"^vllm:"+metric+r"(?:\{[^\n]+\})?\s+([0-9eE+.\-]+)$",text,re.M)
            assert values
            counts[metric]=sum(float(v) for v in values)
        assert counts["num_requests_running"]==counts["num_requests_waiting"]==0
        replicas.append(counts)
    samples.append(replicas)
    if attempt==0:
        time.sleep(5)
assert samples[0]==samples[1]
atomic(root/"IDLE_CHECK.json",dump({"judge_step":service["job"]+"."+service["step"],"samples":samples,
                                    "requests":receipt["model_requests"],"utc":datetime.now(timezone.utc).isoformat()})+"\n")
