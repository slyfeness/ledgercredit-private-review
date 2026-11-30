"""Double sample the private Judge service only after verifying all v11 artifacts."""
from datetime import datetime, timezone
from pathlib import Path
from time import sleep
from urllib.parse import urlsplit
import http.client
import re
import sys
from v113_runner import read, dump, atomic

root = Path(sys.argv[1])
run = read(root/"RUN_RECEIPT.json")
verified = read(root/"VERIFIED.json")
service = read(root/"SERVICE_RECEIPT.json")
assert service["job"]=="198830" and run["model_requests"]==verified["requests"]
observations = []
for attempt in range(2):
    replicas = []
    for url in service["endpoints"]:
        dst = urlsplit(url)
        assert dst.hostname=="127.0.0.1"
        with_conn = http.client.HTTPConnection("127.0.0.1", dst.port, timeout=8)
        try:
            with_conn.request("GET","/metrics")
            response = with_conn.getresponse()
            assert response.status==200
            text = response.read().decode()
        finally:
            with_conn.close()
        counts = {}
        for name in ("num_requests_running","num_requests_waiting","request_success_total"):
            values = re.findall(r"^vllm:"+name+r"(?:\{[^\n]+\})?\s+([0-9eE+.\-]+)$",text,re.M)
            assert values
            counts[name] = sum(float(x) for x in values)
        assert counts["num_requests_running"]==counts["num_requests_waiting"]==0
        replicas.append(counts)
    observations.append(replicas)
    if attempt==0:
        sleep(5)
assert observations[0]==observations[1]
atomic(root/"IDLE_CHECK.json", dump({"judge_step":service["job"]+"."+service["step"],
                                   "samples":observations,"requests":run["model_requests"],
                                   "utc":datetime.now(timezone.utc).isoformat()})+"\n")
