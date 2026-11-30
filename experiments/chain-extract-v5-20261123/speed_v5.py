from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import comb
from pathlib import Path
from statistics import median
import json
import sys
from time import monotonic
from urllib.parse import urlsplit
import v4_speed_source as v4


def call(url, i, item, deadline):
    row=v4.replay(urlsplit(url),i,item,"medium",deadline,keep_raw=True)
    if row["error"] is None:
        try:
            body=json.loads(row["raw_response"])
            json.loads(body["choices"][0]["message"]["content"])
            row["parse_failed"]=False
        except (ValueError,KeyError,IndexError,TypeError):
            row["parse_failed"]=True
    row.pop("raw_response",None)
    return row


def sweep(items, urls, concurrency):
    keys=list(dict.fromkeys((row[0],row[1]) for row in items))
    route={chain:urls[i%len(urls)] for i,chain in enumerate(keys)}
    t=monotonic()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        raw=list(pool.map(lambda pair:call(route[pair[1][:2]],pair[0],pair[1],t+360),
                          enumerate(items,1)))
    wall=monotonic()-t
    valid=[r for r in raw if r["error"] is None and r["output_tokens"] is not None]
    tokens=sum(r["output_tokens"] for r in valid)
    def med(f):
        return median(f(r) for r in valid) if valid else None
    return {"effort":"medium","concurrency":concurrency,"planned":len(items),"success":len(valid),
            "wall_seconds":wall,"output_tokens":tokens,"throughput":tokens/wall,
            "request_tps":med(lambda r:r["output_tokens"]/r["elapsed"]),
            "request_seconds":med(lambda r:r["elapsed"]),"request_tokens":med(lambda r:r["output_tokens"]),
            "length_finishes":sum(r["finish_reason"]=="length" for r in valid),
            "parse_failures":sum(r.get("parse_failed",False) for r in valid),"rows":raw}


def write_report(out, results, baseline, layout, fail, note, p_value):
    resident=(layout=="TP4 / DP1")
    config=("eager，前缀缓存开启，max-num-seqs=24" if resident else
            "CUDA Graph FULL_AND_PIECEWISE，前缀缓存开启，每副本 max-num-seqs=128")
    context="131,072" if resident else "32,768"
    lines=["# gpt-oss-120b v5 请求回放测速","",
           f"- 实测服务：A800 80 GB ×4，vLLM 0.19.1，原生 MXFP4，{layout}，{config}。最大上下文 {context}。",
           "- v4 对照为同一组 32 个 B 请求的 TP4/DP1 eager 结果。均为 medium、temperature 0、输出上限 16,384。",
           "- 同一条链固定到一个副本，不同链轮询分配。批内只有 32 个请求，客户端设 64 时实际最多 32 个并发。保留前缀缓存状态。",
           f"- 闸门：有 HTTP/传输/响应协议错误即停止。解析失败率用单侧 Fisher 精确检验与 v4 B 阶段 0/168 对照，累计 p≤0.05 停止。最后一次 p={p_value:.6g}。",
           "- 当前状态："+("停止，"+fail if fail else "已通过" if len(results)==3 else "运行中")]
    if note:
        lines.append("- 布局说明："+note)
    lines.extend(["","|配置|强度|并发|成功/请求|单请求 token/s 中位数|总 token/s|耗时中位数秒|输出 token 中位数|截断|输出 token 总数|墙钟秒|解析失败|",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    def f(value):
        return "—" if value is None else f"{value:.2f}"
    def cells(name,row):
        return (name,row["effort"],row["concurrency"],f'{row["success"]}/{row["planned"]}',
                f(row["request_tps"]),f(row["throughput"]),f(row["request_seconds"]),f(row["request_tokens"]),
                row["length_finishes"],row["output_tokens"],f(row["wall_seconds"]),row.get("parse_failures","—"))
    for req in (8,32,64):
        for name,table in (("v4 TP4 / DP1 eager",baseline),("v5 "+layout,results)):
            for row in table:
                if row["concurrency"]==req and row["effort"]=="medium":
                    lines.append("|"+"|".join(map(str,cells(name,row)))+"|")
    for row in results:
        errors=Counter(r["error"] for r in row["rows"] if r["error"])
        if errors:
            lines.append(f'- 并发 {row["concurrency"]} 请求错误：'+", ".join(f"{k} {v}" for k,v in sorted(errors.items())))
    (out/"SPEED_v5.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


def main():
    src,header,work,tp,note,*urls=sys.argv[1:]
    out=Path(work)
    items=v4.select_requests(Path(src))
    baseline=json.loads(Path(header).read_bytes())
    for b4 in baseline:
        if b4["effort"]!="medium":
            continue
        for r,item in zip(b4["rows"],items):
            index=r["index"]
            q,run,s,body=item
            assert index<=len(items) and (q,run,s)==(r["query_id"],r["run"],r["stage"])
            assert v4.sha256(json.dumps(body,ensure_ascii=False).encode("utf-8")).hexdigest()==r["request_sha256"]
    assert len(urls)*int(tp)==4 and len(items)==32
    layout=f"TP{tp} / DP{len(urls)}"
    results=[]
    fail=None
    for c in (8,32,64):
        r=sweep(items,urls,c)
        results.append(r)
        count=sum(x["success"] for x in results)
        parsed=sum(x["parse_failures"] for x in results)
        p=comb(count,parsed)/comb(count+168,parsed)
        if r["success"]!=r["planned"]:
            fail="检测到请求错误"
        elif p<=0.05:
            fail="解析失败率显著高于 v4 B 阶段"
        print(json.dumps({k:v for k,v in r.items() if k!="rows"}),flush=True)
        write_report(out,results,baseline,layout,fail,note,p)
        (out/"SPEED_RECEIPT.json").write_text(json.dumps({"layout":layout,"fallback":note,
            "gate":not fail and len(results)==3,"endpoints":urls,"results":results})+"\n",encoding="utf-8")
        if fail:
            return 5
    return 0


if __name__=="__main__":
    sys.exit(main())
