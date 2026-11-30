"""Check that all replicas are idle before swapping this step to the frozen Actor."""
import http.client
import json
import re
from datetime import datetime,timezone
from pathlib import Path
import sys
import time
from urllib.parse import urlsplit

work=Path(sys.argv[1])
receipt=json.loads((work/"SERVICE_RECEIPT.json").read_bytes())
for name in ("A1","old","hold"):
    assert (work/(name+"_RECEIPT.json")).is_file()
assert receipt["job"]=="198830" and receipt["step"]=="6"
obs=[]
for sample in range(2):
    current=[]
    for url in receipt["endpoints"]:
        endpoint=urlsplit(url)
        assert endpoint.hostname=="127.0.0.1"
        connection=http.client.HTTPConnection("127.0.0.1",endpoint.port,timeout=8)
        try:
            connection.request("GET","/metrics")
            response=connection.getresponse()
            assert response.status==200
            body=response.read().decode("utf-8")
            values={}
            for metric in ("num_requests_running","num_requests_waiting","request_success_total"):
                matches=[float(x) for x in re.findall(r"^vllm:"+metric+r"(?:\{[^\n]+\})?\s+([0-9eE+.\-]+)$",body,re.M)]
                assert matches,metric
                values[metric]=sum(matches)
            assert values["num_requests_running"]==values["num_requests_waiting"]==0
            current.append(values)
        finally:
            connection.close()
    obs.append(current)
    if sample==0:
        time.sleep(5)
assert obs[0]==obs[1]
e={"checked_utc":datetime.now(timezone.utc).isoformat(),"samples":obs,"judge_step":"198830.6"}
receipt_path=work/"JUDGE_IDLE.json"
receipt_path.write_text(json.dumps(e)+"\n",encoding="ascii")
print(json.dumps(e))
