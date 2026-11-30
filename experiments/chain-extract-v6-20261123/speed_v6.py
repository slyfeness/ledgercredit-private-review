from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import monotonic
from urllib.parse import urlsplit
import json
import sys

import v4_speed_source as v4


def key_fields(value):
    if not isinstance(value,dict):
        raise ValueError("B output is not an object")
    main=value.get("main_candidate")
    confirmed={item["id"] for item in value.get("condition_checks",[])
               if isinstance(item,dict) and item.get("confirmed") is True and isinstance(item.get("id"),str)}
    excluded={item["name"] for item in value.get("excluded",[])
              if isinstance(item,dict) and isinstance(item.get("name"),str)}
    return (main.get("name") if isinstance(main,dict) else main,confirmed,excluded)


def request(url,i,item,deadline):
    row=v4.replay(url,i,item,"medium",deadline,keep_raw=True)
    value=None
    if row["error"] is None:
        try:
            value=key_fields(json.loads(json.loads(row["raw_response"])["choices"][0]["message"]["content"]))
        except (ValueError,KeyError,IndexError,TypeError,AttributeError):
            row["parse_failed"]=True
    row.pop("raw_response",None)
    return row,value


def sweep(items,urls,concurrency):
    keys=list(dict.fromkeys((row[0],row[1]) for row in items))
    route={chain:urls[i%len(urls)] for i,chain in enumerate(keys)}
    t=monotonic()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        records=list(pool.map(lambda x:request(route[x[1][:2]],x[0],x[1],t+1800),enumerate(items*4,1)))
    wall=monotonic()-t
    rows=[x[0] for x in records]
    valid=[r for r in rows if r["error"] is None and r["output_tokens"] is not None]
    tokens=sum(r["output_tokens"] for r in valid)
    def med(f):
        return median(f(r) for r in valid) if valid else None
    return ({"effort":"medium","concurrency":concurrency,"planned":len(items)*4,"success":len(valid),
             "wall_seconds":wall,"output_tokens":tokens,"throughput":tokens/wall,
             "request_tps":med(lambda r:r["output_tokens"]/r["elapsed"]),
             "request_seconds":med(lambda r:r["elapsed"]),"request_tokens":med(lambda r:r["output_tokens"]),
             "length_finishes":sum(r["finish_reason"]=="length" for r in valid),
             "parse_failures":sum(r.get("parse_failed",False) for r in valid),"rows":rows},
            [x[1] for x in records[:32]])


def original_outputs(source,items):
    output=[]
    for q,run,s,body in items:
        path=source/"S"/(q+"__rep1")/run/"RAW.jsonl"
        rows=[json.loads(line) for line in path.read_bytes().splitlines()]
        ref=next(row for row in rows if row["phase"]=="B" and row["attempt"]==1 and row["stage"]==s)
        assert ref["request"]==body
        output.append(key_fields(ref["parsed"]))
    return output


def report(out,service,sweeps,baseline,matched,gate):
    layout=service["layout"]
    lines=["# gpt-oss-120b v6 回放测速","",
           f"- 4× A800 80 GB，vLLM {service['vllm']}，MXFP4，{layout}，eager={service['eager']}。前缀缓存开启。",
           "- 本次每档将同一批 32 条 B 请求复制四份，共 128 条，temperature 0、medium、输出上限 16,384。",
           "- 同一链固定副本。v4 对照各档使用原 32 条请求，档位和请求量见表。",
           f"- 解析通过要求与 v4 原始 S 组 B 请求一致。v4 为 0/168。继续建链：{'是' if gate else '否'}。",
           "", "|配置|强度|并发|成功/请求|单请求 token/s 中位数|总 token/s|耗时中位数秒|输出 token 中位数|截断|总输出 token|墙钟秒|解析失败|",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def f(value):
        return "—" if value is None else f"{value:.2f}"
    for name,records in (("v4 TP4 / DP1 eager",baseline),("v6 "+layout,sweeps)):
        for a in records:
            if a["effort"]!="medium" or a["concurrency"] not in (8,32,64,128):
                continue
            cells=(name,"medium",a["concurrency"],f"{a['success']}/{a['planned']}",
                   f(a["request_tps"]),f(a["throughput"]),f(a["request_seconds"]),f(a["request_tokens"]),
                   a["length_finishes"],a["output_tokens"],f(a["wall_seconds"]),a.get("parse_failures","—"))
            lines.append("|"+"|".join(map(str,cells))+"|")
    lines.extend(["","## 逐请求字段一致记录","", "取并发 8 批每个原始请求的第一份结果。比较 v4 原始 S 组同一 B 请求。只比名字或集合。",
                  f"- 可比较 {matched['usable']}/32",
                  f"- main_candidate 相同 {matched['main_candidate']}/32",
                  f"- confirmed=true 的条件集合相同 {matched['confirmed']}/32",
                  f"- excluded 名字集合相同 {matched['excluded']}/32",
                  f"- 三项同时一致 {matched['all']}/32"])
    for row in sweeps:
        errors=Counter(r["error"] for r in row["rows"] if r["error"])
        if errors:
            lines.append(f"- 并发 {row['concurrency']} 请求错误："+", ".join(f"{k} {v}" for k,v in sorted(errors.items())))
    (out/"SPEED_v6.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


def main():
    source,header,out=map(Path,sys.argv[1:])
    service=json.loads((out/"SERVICE_RECEIPT.json").read_bytes())
    urls=[urlsplit(url) for url in service["endpoints"]]
    assert all(u.scheme=="http" and u.hostname=="127.0.0.1" and u.path=="/v1" for u in urls)
    items=v4.select_requests(source)
    baseline=json.loads(header.read_bytes())
    ref=next(x["rows"] for x in baseline if x["effort"]=="medium" and x["concurrency"]==32)
    assert len(items)==len(ref)==32
    for r,(q,run,s,body) in zip(ref,items):
        assert (q,run,s)==(r["query_id"],r["run"],r["stage"])
        assert sha256(json.dumps(body,ensure_ascii=False).encode()).hexdigest()==r["request_sha256"]
    original=original_outputs(source,items)
    sweeps=[]
    matched=None
    for concurrency in (8,32,64,128):
        a,values=sweep(items,urls,concurrency)
        sweeps.append(a)
        if matched is None:
            eq=[tuple(x==y for x,y in zip(old,new)) for old,new in zip(original,values) if new is not None]
            matched={"usable":len(eq),"all":sum(all(row) for row in eq)}
            matched.update({name:sum(row[i] for row in eq)
                            for i,name in enumerate(("main_candidate","confirmed","excluded"))})
        gate=len(sweeps)==4 and all(r["parse_failures"]==0 and r["success"]==128 for r in sweeps)
        report(out,service,sweeps,baseline,matched,gate)
        temp=out/"SPEED_RECEIPT.json.tmp"
        temp.write_text(json.dumps({"gate":gate,"service":service,"results":sweeps,"quality":matched})+"\n",encoding="utf-8")
        temp.replace(out/"SPEED_RECEIPT.json")
        print(json.dumps({k:v for k,v in a.items() if k!="rows"}),flush=True)
        if a["success"]!=128:
            return 5
    return 0 if gate else 5


if __name__=="__main__":
    sys.exit(main())
