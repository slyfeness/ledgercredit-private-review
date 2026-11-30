"""For v11.4 offline recovery use recorded requests and an exclusive service baseline."""
from pathlib import Path
from urllib.parse import urlsplit
import http.client
import json,re,sys


def compare_request(request):
    return {**request,"messages":[
        {**message,"content":json.loads(message["content"])} if message["role"]=="user" else message
        for message in request["messages"]]}


def replay(folder,key,prompt,payload,cfg,max_retries=0):
    from chain_extractor import request_body
    path=folder/f"{key}.1.json"
    row=json.loads(path.read_bytes())
    assert compare_request(row["request"])==compare_request(request_body(prompt,payload,cfg)), (
        folder.parent.name,folder.name,key,"cached request identity differs")
    return row["parsed"],row["error"],[row]


def recorded_success(url):
    dest=urlsplit(url)
    assert dest.hostname=="127.0.0.1"
    conn=http.client.HTTPConnection(dest.hostname,dest.port,timeout=8)
    try:
        conn.request("GET","/metrics")
        reply=conn.getresponse()
        assert reply.status==200
        text=reply.read().decode()
    finally:
        conn.close()
    values=re.findall(r"^vllm:request_success_total(?:\{[^\n]+\})?\s+([0-9eE+.\-]+)$",text,re.M)
    assert values
    return sum(int(float(k)) for k in values)


if __name__=="__main__":
    from v114_runner import endpoints, atomic, dump, prefix_snapshot, read
    work=Path(sys.argv[1])
    rows=[read(p) for p in (work/"attempts").rglob("*.json")]
    assert len(rows)==414 and all(r["http_status"]==200 for r in rows)
    urls=endpoints(work)
    observed=sum(recorded_success(u) for u in urls)
    assert observed==len(rows),"service has requests outside the frozen recovery set"
    metrics=prefix_snapshot(urls)
    # The fresh service was used only by this recorded workload.
    atomic(work/"RESUME_BASELINE.json",dump([{"hits":0,"queries":0} for _ in urls])+"\n")
    atomic(work/"RESUME_CHECK.json",dump({"recorded_requests":len(rows),"observed_success":observed,"end":metrics})+"\n")
    print("Frozen recovery set and service count both 414")
