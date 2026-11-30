"""Collect vLLM cache counters within this job; use token-weighted deltas."""
import http.client
import re
from urllib.parse import urlsplit
import ledger_v113 as ledger


def same_answer(left,right):
    return (left is None and right is None) or (
        left is not None and right is not None and ledger.same(left,right))


def prefix_snapshot(urls):
    output=[]
    for url in urls:
        site=urlsplit(url)
        if site.hostname != "127.0.0.1":
            raise ValueError("Expected loopback metrics")
        conn=http.client.HTTPConnection(site.hostname,site.port,timeout=8)
        try:
            conn.request("GET","/metrics")
            response=conn.getresponse()
            if response.status!=200:
                raise ValueError("vLLM metrics unavailable")
            body=response.read().decode()
        finally:
            conn.close()
        row={}
        for key in ("hits","queries"):
            matches=re.findall(r"^vllm:prefix_cache_"+key+r"_total(?:\{[^\n]+\})?\s+([0-9eE+.\-]+)$",body,re.M)
            if not matches:
                raise ValueError(f"Missing prefix-cache {key} counter")
            row[key]=sum(int(float(v)) for v in matches)
        output.append(row)
    return output


def prefix_delta(first,last):
    hits=queries=0
    for a,b in zip(first,last,strict=True):
        h,q=b["hits"]-a["hits"],b["queries"]-a["queries"]
        if not 0<=h<=q:
            raise ValueError("Invalid prefix-cache delta")
        hits+=h
        queries+=q
    return {"hits":hits,"queries":queries,"hit_rate":hits/queries if queries else None}
