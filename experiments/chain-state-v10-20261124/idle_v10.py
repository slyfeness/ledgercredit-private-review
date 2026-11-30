"""Verify the v10 Judge has finished all work before releasing its Slurm step."""
from datetime import datetime,timezone
import http.client
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlsplit

root=Path(sys.argv[1])
run=json.loads((root/"EXECUTION_RECEIPT.json").read_bytes())
raw=json.loads((root/"RAW_INDEX.json").read_bytes())
service=json.loads((root/"SERVICE_RECEIPT.json").read_bytes())
assert service["job"]==run["job_id"]=="198830"
assert run["requests"]==raw["requests"] and len(run["runs"])==12
assert sum(r["steps"] for r in run["runs"])==170

observations=[]
for n in range(2):
    replicas=[]
    for url in service["endpoints"]:
        endpoint=urlsplit(url)
        assert endpoint.hostname=="127.0.0.1"
        c=http.client.HTTPConnection("127.0.0.1",endpoint.port,timeout=8)
        try:
            c.request("GET","/metrics")
            reply=c.getresponse()
            assert reply.status==200
            body=reply.read().decode("utf-8")
        finally:
            c.close()
        observed={}
        for metric in ("num_requests_running","num_requests_waiting","request_success_total"):
            values=re.findall(r"^vllm:"+metric+r"(?:\{[^\n]+\})?\s+([0-9eE+.\-]+)$",body,re.M)
            assert values,metric
            observed[metric]=sum(float(v) for v in values)
        assert observed["num_requests_running"]==observed["num_requests_waiting"]==0
        replicas.append(observed)
    observations.append(replicas)
    if n==0:
        time.sleep(5)
assert observations[0]==observations[1]
audit={"judge_step":service["job"]+"."+service["step"],"client_step":run["job_id"]+"."+run["step_id"],
       "utc":datetime.now(timezone.utc).isoformat(),"idle_samples":observations,"requests":run["requests"]}
(root/"IDLE_CHECK.json").write_text(json.dumps(audit)+"\n",encoding="ascii")
print(json.dumps(audit))
