"""Run the frozen reader inputs and validate shape only."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import http.client
import json
from pathlib import Path
import sys
from time import monotonic
from urllib.parse import urlsplit

MODES=("R_stage","R_whole")
LABELS={"有进展","重复核实","原地打转","自加限定","查没问的","追已排除","放过线索","漏采证据","改正","冲突不改"}
TIERS={"有进展","冗余","跑偏","无进展"}
WIRE={"model":"gpt-oss-120b","temperature":0,"seed":2026112004,"reasoning_effort":"medium",
      "max_tokens":16384,"response_format":{"type":"json_object"}}
HASHES={
    "prompt_R_stage.txt":"b3bc69ca2bf551943d5116c8318142f7a9ef4e6a55d61b023b3765e0fb40a6e5",
    "prompt_R_whole.txt":"4fce343155b71080b6ca8f3ad616d0724f4298312f535ebe72c4bfdfd0e2b8ce",
    "R_stage.jsonl":"e0fa312dc3138154eb68396446b19fa3b65494ac4e6298c114484a268463e998",
    "R_whole.jsonl":"ed8ad1dd624d56c0def02530c1c4053d810844ddbc6c66861c320b0245d8df9d",
}


def encode(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":"))


def hash_bytes(data):
    return sha256(data).hexdigest()


def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".part")
    tmp.write_text(text,encoding="utf-8",newline="\n")
    tmp.replace(path)


def load_inputs(control,work):
    prompts,inputs={},{}
    for mode,n in (("R_stage",142),("R_whole",12)):
        file=f"prompt_{mode}.txt"
        raw=(control/file).read_bytes()
        assert hash_bytes(raw)==HASHES[file], file
        prompts[mode]=raw.decode("utf-8")
        name=f"{mode}.jsonl"
        data=(work/"inputs"/name).read_bytes()
        assert hash_bytes(data)==HASHES[name], name
        items=[json.loads(line) for line in data.splitlines()]
        assert len(items)==n and len({row["id"] for row in items})==n
        for row in items:
            assert row["prompt"]==file and isinstance(row["user"],str) and isinstance(row["id"],str)
            if mode=="R_whole":
                assert type(row["steps"]) is int and row["steps"]>0
        inputs[mode]=items
    return prompts,inputs


def validate(value,steps=None):
    if not isinstance(value,dict):
        return ["输出必须是 JSON 对象"]
    def one(row):
        if not isinstance(row,dict):
            return ["每步必须是对象"]
        errors=[]
        labels=row.get("labels")
        if not isinstance(labels,list) or any(not isinstance(x,str) or x not in LABELS for x in labels):
            errors.append("labels 必须是数组，每项均要在提示词定义的 10 个标签内")
        tier=row.get("tier")
        if not isinstance(tier,str) or tier not in TIERS:
            errors.append("tier 必须为有进展 / 冗余 / 跑偏 / 无进展之一")
        return errors
    if steps is None:
        return one(value)
    rows=value.get("steps")
    if not isinstance(rows,list):
        return ["steps 必须是数组"]
    errors=[]
    ids=[r.get("step") for r in rows if isinstance(r,dict)]
    if len(rows)!=steps or len(ids)!=steps or any(type(i) is not int for i in ids) or set(ids)!=set(range(1,steps+1)):
        errors.append(f"steps 必须恰好覆盖整数步号 1 到 {steps}，每步一次")
    for number,row in enumerate(rows,1):
        errors.extend(f"steps 第 {number} 项：{e}" for e in one(row))
    return errors


def request(prompt,user,errors):
    if errors:
        prompt+="\n\n上一次输出校验有以下错误，请按原格式重新输出：\n"+"\n".join("- "+e for e in errors)
    return {**WIRE,"messages":[{"role":"system","content":prompt},{"role":"user","content":user}]}


def post(url,body):
    dst=urlsplit(url)
    if (dst.scheme,dst.hostname,dst.path)!=("http","127.0.0.1","/v1"):
        raise ValueError("Expected localhost Judge")
    conn=http.client.HTTPConnection(dst.hostname,dst.port,timeout=1800)
    try:
        conn.request("POST","/v1/chat/completions",encode(body).encode("utf-8"),{"Content-Type":"application/json"})
        response=conn.getresponse()
        return response.status,response.read().decode("utf-8")
    finally:
        conn.close()


def obtain(url,body,kind,send):
    start=monotonic()
    row={"kind":kind,"request_sha256":hash_bytes(encode(body).encode("utf-8")),
         **dict.fromkeys(("http_status","raw_response","parsed","assistant_content","reasoning_full",
                          "input_tokens","output_tokens","finish_reason"))}
    errors=[]
    try:
        status,raw=send(url,body)
        row.update(http_status=status,raw_response=raw)
        if status!=200:
            errors=[f"请求返回 HTTP {status}"]
        else:
            envelope=json.loads(raw)
            usage=envelope.get("usage") or {}
            row.update(input_tokens=usage.get("prompt_tokens"),output_tokens=usage.get("completion_tokens"))
            choice=envelope["choices"][0]
            message=choice["message"]
            reasoning=message.get("reasoning")
            if reasoning is None:
                reasoning=message.get("reasoning_content")
            row.update(finish_reason=choice.get("finish_reason"),assistant_content=message.get("content"),
                       reasoning_full=reasoning)
            row["parsed"]=json.loads(row["assistant_content"])
    except (OSError,http.client.HTTPException) as exc:
        errors=[f"请求失败（{type(exc).__name__}）"]
    except (ValueError,TypeError,KeyError,IndexError,AttributeError):
        errors=["模型输出无法解析为 JSON"]
    if row["finish_reason"]=="length":
        errors=["输出达到长度上限"]
    row.update(errors=errors,elapsed_seconds=round(monotonic()-start,4))
    return row


def execute(item,prompt,url,send=post):
    errors,attempts=[],[]
    for number in range(3):
        body=request(prompt,item["user"],errors)
        row=obtain(url,body,"initial" if not number else "validation_retry",send)
        attempts.append(row)
        if row["finish_reason"]=="length":
            row=obtain(url,body,"truncation_retry",send)
            attempts.append(row)
            if row["finish_reason"]=="length":
                break
        row["errors"] = row["errors"] or validate(row["parsed"],item.get("steps"))
        errors=row["errors"]
        if not errors:
            break
    row=attempts[-1]
    passed=not row["errors"]
    last={k:row[k] for k in ("assistant_content","reasoning_full","input_tokens","output_tokens","finish_reason")}
    return {"id":item["id"],"passed":passed,"attempts":attempts,"parsed":row["parsed"] if passed else None,**last}


def totals(files):
    result={}
    for mode in MODES:
        rows=files[(mode,"a")]+files[(mode,"b")]
        attempts=[a for row in rows for a in row["attempts"]]
        usage=[a for a in attempts if type(a["input_tokens"]) is int and type(a["output_tokens"]) is int]
        result[mode]={"cases":len(rows),"passed":sum(r["passed"] for r in rows),
                      "unjudged":sum(not r["passed"] for r in rows),"retries":len(attempts)-len(rows),
                      "truncated":sum(a["finish_reason"]=="length" for a in attempts),
                      "terminal_truncated":sum(r["finish_reason"]=="length" for r in rows),
                      "input_tokens":sum(a["input_tokens"] for a in usage),"output_tokens":sum(a["output_tokens"] for a in usage),
                      "usage":len(usage),"requests":len(attempts)}
    return result


def render_report(results,cache):
    lines=["# 读链运行记录","",
           "| 类型 | 通过 | 重试 | 未判 | 截断 | 重试仍截断 | 平均输入 token | 平均输出 token |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    combined=Counter()
    for r in results.values():
        combined.update(r)
    for mode,t in [*results.items(),("合计",combined)]:
        it,ot=(f"{t[k]/t['usage']:,.1f}" if t["usage"] else "—" for k in ("input_tokens","output_tokens"))
        lines.append(f"| {mode} | {t['passed']}/{t['cases']} | {t['retries']} | {t['unjudged']} | {t['truncated']} | {t['terminal_truncated']} | {it} | {ot} |")
    hit=cache["hit_rate"]
    shown=f"{hit:.2%}" if hit is not None else "—"
    lines += ["","token 均值按有用量回执的请求计算，含重试。",
              f"前缀缓存 token 命中率 **{shown}**（{cache['hits']:,}/{cache['queries']:,}）。",""]
    for mode in MODES:
        links=" · ".join(f"[{mode}_{v}.jsonl](results/{mode}_{v}.jsonl)" for v in ("a","b"))
        lines.append(links)
    return "\n".join(lines)+"\n"


def main(control,work):
    from v113_runner import endpoints
    from v113_cache import prefix_snapshot,prefix_delta
    prompts,inputs=load_inputs(control,work)
    servers=endpoints(work)
    cache_before=prefix_snapshot(servers)
    started=monotonic()
    results={}
    for variant in ("a","b"):
        queue=[(mode,i,row) for mode in MODES for i,row in enumerate(inputs[mode])]
        def run(item):
            mode,i,row=item
            result=execute(row,prompts[mode],servers[i%len(servers)])
            write(work/"receipts"/variant/mode/f"{i:03}.json",encode(result)+"\n")
            return mode,result
        data={mode:[] for mode in MODES}
        with ThreadPoolExecutor(max_workers=48) as pool:
            for mode, result in pool.map(run,queue):
                data[mode].append(result)
        for mode,rows in data.items():
            results[(mode,variant)]=rows
            path=work/"results"/f"{mode}_{variant}.jsonl"
            write(path,"".join(encode(x)+"\n" for x in rows))
        print(encode({"pass":variant,"cases":{m:len(v) for m,v in data.items()}}),flush=True)
    stats=totals(results)
    cache=prefix_delta(cache_before,prefix_snapshot(servers))
    write(work/"REPORT.md",render_report(stats,cache))
    run={"stats":stats,"prefix_cache":cache,"model_requests":sum(r["requests"] for r in stats.values()),
         "seconds":round(monotonic()-started,2)}
    assert sum(r["cases"] for r in stats.values())==308
    write(work/"RUN_RECEIPT.json",encode(run)+"\n")
    print(encode(run),flush=True)


if __name__=="__main__":
    main(*(Path(a) for a in sys.argv[1:]))
