"""Replay selected v4 B request bodies against the resident Judge and record timing only."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import http.client
import json
import os
from pathlib import Path
import re
from statistics import median
import sys
from time import monotonic
from urllib.parse import urlsplit

SUITE=(("medium",1,4),("medium",8,32),("medium",32,32),("high",32,32))


def select_requests(source):
    cases=[]
    for q in ("528","55"):
        for run in ("R1","R2"):
            path=source/"S"/(q+"__rep1")/run/"RAW.jsonl"
            first=[]
            for raw in path.read_bytes().splitlines():
                row=json.loads(raw)
                if row["phase"]=="B" and row["attempt"]==1:
                    body=row["request"]
                    if (body["model"],body["temperature"],body["reasoning_effort"],body["max_tokens"]) != (
                        "gpt-oss-120b",0,"medium",16384
                    ):
                        raise ValueError("recorded B request settings differ from v4")
                    first.append((q,run,row["stage"],body))
            if len(first)<8:
                raise ValueError("missing recorded B requests")
            cases.append(first[:8])
    return [case for group in zip(*cases) for case in group]


def replay(url, index, request, effort, deadline,keep_raw=False):
    q,run,stage,original=request
    body=original if effort=="medium" else {**original,"reasoning_effort":effort}
    serialized=json.dumps(body,ensure_ascii=False).encode("utf-8")
    start=monotonic()
    row={"index":index,"query_id":q,"run":run,"stage":stage,"request_sha256":sha256(serialized).hexdigest(),
         "status":None,"finish_reason":None,"output_tokens":None,"error":None}
    remaining=deadline-start
    if remaining<=0:
        return {**row,"error":"benchmark_deadline","elapsed":0}
    conn=http.client.HTTPConnection(url.hostname,url.port,timeout=remaining)
    try:
        conn.request("POST","/v1/chat/completions",serialized,{"Content-Type":"application/json"})
        response=conn.getresponse()
        row["status"]=response.status
        raw=response.read().decode("utf-8",errors="replace")
        if effort=="high" or keep_raw:
            row["raw_response"]=raw
        if response.status!=200:
            row["error"]=f"http_{response.status}"
        else:
            parsed=json.loads(raw)
            row["output_tokens"]=parsed["usage"]["completion_tokens"]
            row["finish_reason"]=parsed["choices"][0]["finish_reason"]
    except (OSError,http.client.HTTPException,ValueError,KeyError,IndexError,TypeError) as exc:
        row["error"]=type(exc).__name__
    finally:
        conn.close()
    return {**row,"elapsed":monotonic()-start}


def benchmark(url,cases,effort,concurrency,count):
    start=monotonic()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        rows=list(pool.map(lambda entry:replay(url,*entry,effort,start+(720 if effort=="high" else 240)),enumerate(cases[:count],1)))
    elapsed=monotonic()-start
    usable=[row for row in rows if row["error"] is None and row["output_tokens"] is not None]
    tokens=sum(row["output_tokens"] for row in usable)
    med=lambda values:median(values) if values else None
    return {"effort":effort,"concurrency":concurrency,"planned":count,"success":len(usable),
            "wall_seconds":elapsed,"output_tokens":tokens,"throughput":tokens/elapsed,
            "request_tps":med([r["output_tokens"]/r["elapsed"] for r in usable]),
             "request_seconds":med([r["elapsed"] for r in usable]),"request_tokens":med([r["output_tokens"] for r in usable]),
            "length_finishes":sum(r["finish_reason"]=="length" for r in usable),
            "rows":rows}


def server_config(log_path):
    engine=next(line for line in log_path.read_text(encoding="utf-8").splitlines() if "Initializing a V1 LLM engine" in line)
    found=re.search(r"\(v([\w.+-]+)\) with config:",engine)
    args=next(x for x in log_path.read_text(encoding="utf-8").splitlines() if "non-default args:" in x)
    assert found and "tensor_parallel_size=4" in engine and "data_parallel_size=1" in engine
    assert "quantization=mxfp4" in engine and "enforce_eager=True" in engine
    assert "'max_num_seqs': 24" in args
    prefix=any(float(i)>0 for i in re.findall(r"Prefix cache hit rate: ([0-9.]+)%",log_path.read_text(encoding="utf-8")))
    if not prefix:
        raise RuntimeError("prefix cache activity was not verified")
    return found[1]


def render(path,version,results):
    out=["# gpt-oss-120b 请求回放测速","",
         f"- 现有服务：4× NVIDIA A800-SXM4-80GB，TP4、DP1，vLLM {version}。本地原生 MXFP4 权重，Marlin MoE 后端，eager，前缀缓存开启，max-num-seqs 24。",
         "- 温度 0，输出上限 16,384 token，客户端本轮最高并发 32。测速步骤和 v4 使用同一常驻服务。",
         "- 从 v4 S 组的两个指定轨迹各两遍选取前 8 个 B 原始请求，交错排列共 32 个。并发 1 用这一顺序的前 4 个，其余使用全部 32 个。medium 请求沿用原参数和消息；high 只改推理强度。",
         "- 按表中顺序依次发送，前缀缓存保留服务原状态。每条请求耗时从开始发送到收到完整响应，含排队和输入处理。输出 token 使用服务端 completion_tokens，含推理。总吞吐以整批墙钟时间为分母。没有重试。",
         "",  "|配置|推理强度|并发|成功/请求|单请求 token/s 中位数|总 token/s|耗时中位数（秒）|输出 token 中位数|长度截断|总输出 token|墙钟（秒）|",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def fmt(value):
        return "—" if value is None else f"{value:.2f}"
    for row in results:
        cells=("TP4 / DP1",row["effort"],row["concurrency"],f'{row["success"]}/{row["planned"]}',
               fmt(row["request_tps"]),fmt(row["throughput"]),fmt(row["request_seconds"]),
               fmt(row["request_tokens"]),row["length_finishes"],row["output_tokens"],fmt(row["wall_seconds"]))
        out.append("|"+"|".join(map(str,cells))+"|")
    out.extend(["","- 多副本（并发 8、32、64）跳过。常驻 TP4 占用本次分配的全部四卡，启动时未启用 sleep，主作业的生命周期绑定服务进程。停止服务会释放原常驻作业，因而保留该作业并按指定回退在 TP4 上以并发 32 测 high。"])
    for row in results:
        failed=[f'{r["index"]}:{r["error"]}' for r in row["rows"] if r["error"]]
        if row["effort"]=="high":
            out.append("- high 的原始服务端响应保存于 HIGH_RAW.jsonl。")
        if failed:
            out.append(f'- {row["effort"]} / 并发 {row["concurrency"]} 未获得回执的样本：'+", ".join(failed))
    path.write_text("\n".join(out)+"\n",encoding="utf-8")


def main():
    source,server,work=map(Path,sys.argv[1:])
    if not (source.parent/"RESULT_HASHES.json").is_file():
        raise RuntimeError("v4 delivery is incomplete")
    url=urlsplit(os.environ["LEDGER_JUDGE_URL"])
    assert (url.scheme,url.hostname,url.path)==("http","127.0.0.1","/v1")
    version=server_config(server)
    cases=select_requests(source)
    results=[]
    for effort,concurrency,count in SUITE:
        row=benchmark(url,cases,effort,concurrency,count)
        results.append(row)
        if effort=="high":
            (work/"HIGH_RAW.jsonl").write_text(
                "\n".join(json.dumps(r,ensure_ascii=False) for r in row["rows"])+"\n",encoding="utf-8")
        audit=[{**r,"rows":[{k:v for k,v in x.items() if k!="raw_response"} for x in r["rows"]]} for r in results]
        (work/"SPEED_RECEIPT.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({k:v for k,v in row.items() if k!="rows"}),flush=True)
    render(work/"SPEED.md",version,results)


if __name__=="__main__":
    main()
