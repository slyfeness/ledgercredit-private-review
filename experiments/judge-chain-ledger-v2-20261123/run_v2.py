from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import http.client
import json
import os
from pathlib import Path
import sys
import time
from urllib.parse import urlsplit

CASES = ("170__rep1", "528__rep1")
GROUPS = "RMO"
HISTORY = ("stage", "query", "new_documents", "old_documents", "first_supported")
NOTES = ("intent", "new_info", "reaction", "reaction_quote")
PINNED = {
    "R_A": "69f41585cbd7562bf52e584a9604f0f88cd78cad2dee4a6a229df1daa340b394",
    "R_B": "cbe4e99213481679eaaa89c4e97e16884094ceaf9cb33474787900654aa81d87",
    "M_A": "409e52f06bda7fe769de129f49b66d14b58b339ddfc26ec2e4287af97c1efbf1",
    "M_B": "5e9e72effa0eb547fef866301f3937b3860070a034c1d8f027a962a1574d025d",
}

def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def append(f,row):
    f.write(json.dumps(row,ensure_ascii=False)+"\n")
    f.flush()

def direct_request(port, body):
    connection=http.client.HTTPConnection("127.0.0.1",port,timeout=1200)
    try:
        connection.request("POST","/v1/chat/completions",
                           body=json.dumps(body,ensure_ascii=False).encode("utf-8"),
                           headers={"Content-Type":"application/json"})
        with connection.getresponse() as response:
            return response.status,response.read().decode("utf-8",errors="replace")
    finally:
        connection.close()

def ask(port, stage, prompt, payload, journal, attempts, request=direct_request):
    body={"model":"gpt-oss-120b","temperature":0,"reasoning_effort":"high",
          "seed":2026112004,"max_tokens":12288,"response_format":{"type":"json_object"},
          "messages":[{"role":"system","content":prompt},
                      {"role":"user","content":json.dumps(payload,ensure_ascii=False)}]}
    for attempt in (1,2):
        started=utc()
        clock=time.monotonic()
        raw=status=parsed=reasoning=finish=tokens=error=None
        try:
            status,raw=request(port,body)
        except (OSError,http.client.HTTPException) as exc:
            error=f"transport:{type(exc).__name__}"
        if error is None and status!=200:
            error=f"http_{status}"
        if error is None:
            try:
                response=json.loads(raw)
                usage=response.get("usage") or {}
                tokens=usage.get("completion_tokens")
                choice=response["choices"][0]
                message=choice["message"]
                reasoning=message.get("reasoning")
                if reasoning is None:
                    reasoning=message.get("reasoning_content")
                finish=choice.get("finish_reason")
                parsed=json.loads(message.get("content"))
            except (json.JSONDecodeError,TypeError,AttributeError,KeyError,IndexError):
                error="json_parse_failed"
        meta={"phase":"B" if stage is None else "A","stage":stage,"attempt":attempt,
              "request_started_utc":started,"elapsed_seconds":round(time.monotonic()-clock,6),
              "completion_tokens":tokens,"http_status":status,"finish_reason":finish,
              "parse_error":error,"reasoning_present":reasoning is not None}
        append(journal,{**meta,"request":body,"raw_response":raw,"reasoning_full":reasoning})
        attempts.append(meta)
        if error!="json_parse_failed" or attempt==2:
            return parsed,error

def quote_source(output, next_thinking, returned):
    q=output.get("reaction_quote") if isinstance(output,dict) else None
    present=isinstance(q,str) and bool(q.strip())
    thought=present and q in (next_thinking or "")
    observation=present and any(q in p for p in returned)
    source="出自下一步思考" if thought else "出自本步返回" if observation else "两边都找不到"
    return {"source":source,"quote_present":present,"in_next_thinking":thought,
            "in_current_return":observation,"word_count":len(q.split()) if present else None}

def run_chain(group, data, sealed_rows, prompts, out, port, request=direct_request):
    tid=data["trajectory_id"]
    out.mkdir(parents=True)
    prefix=[]
    ledger=[]
    attempts=[]
    quote_checks=[]
    known={}
    common={"question":data["question"],"assertions":data["assertions"]}
    clock=time.monotonic()
    with (out/"RAW_JUDGE.jsonl").open("x",encoding="utf-8") as raw, (
        out/"LEDGER_A.jsonl").open("x",encoding="utf-8") as annotated:
        for index,step in enumerate(data["steps"]):
            facts=step["facts"]
            n=facts["stage"]
            current={**facts, "thinking_before":step["thinking_before"], "next_thinking":step["next_thinking"]}
            if "formal_answer" in step:
                current["formal_answer"]=step["formal_answer"]
            payload={**common,"ledger_before":prefix,"current":current}
            parsed,error=ask(port,n,prompts[(group,"A")],payload,raw,attempts,request)
            observed=[]
            for doc in facts["returned"]:
                docid=doc["docid"]
                if "snippet" in doc:
                    known[docid]=doc["snippet"]
                observed.append(known.get(docid,""))
            check=quote_source(parsed,step["next_thinking"],observed)
            quote_checks.append(check)
            append(annotated,{"stage":n,"output":parsed,"parse_error":error,"reaction_quote_check":check})
            state=sealed_rows[index] if group=="O" else parsed
            notes={key:state.get(key) if isinstance(state,dict) else None for key in NOTES}
            prefix.append({**{k:facts[k] for k in HISTORY}, **{k:notes[k] for k in NOTES[:-1]}})
            ledger.append({**facts,**notes})
            print(json.dumps({"group":group,"trajectory":tid,"stage":n,"parsed":error is None}),flush=True)
        result,error=ask(port,None,prompts[(group,"B")],
                         {**common,"ledger":ledger,"formal_answer":data["formal_answer"]},raw,attempts,request)
        with (out/"FINAL_B.json").open("x",encoding="utf-8") as f:
            append(f,result)
        print(json.dumps({"group":group,"trajectory":tid,"stage":"B","parsed":error is None}),flush=True)
    return {"group":group,"trajectory":tid,"wall":time.monotonic()-clock,
            "attempts":attempts,"quote_checks":quote_checks}

def report(out, rows, receipt, start, wall, input_sha):
    lines=["# 思维链账本 v2 运行记录","",
           f"- Slurm 作业 `{os.environ.get('SLURM_JOB_ID','local')}`。UTC {start} 至 {utc()}，运行墙钟 {wall:.3f} 秒。",
           f"- S 固定提交 `{receipt['commit']}`，提交时间 UTC {receipt['committed_at_utc']}。S_A 与 S_B 的 SHA-256 已在启动前核对。",
           f"- 统一输入 SHA-256 `{input_sha}`。两条轨迹均通过冻结训练划分核对。",
           "- 170 的 Stage 1–7 与原始搜索轮次及 v6.1 Unit 一一对应，轮次 8 提交答案。528 的对应区间为 1–10，轮次 11 提交答案。",
           "- 保留冻结支持记录。528 第 5 步的 k5 与本步新文档数为 0 同时出现，详见 AUDIT.jsonl。",
           "- 已见 docid 的标题取片段开头 title 行，缺失时为 null。引文出处比较使用完整的实际返回；同时匹配时归入下一步思考，空引文归入两边都找不到并单列缺失数。",
           "- gpt-oss-120b，temperature 0，reasoning_effort high，seed 2026112004，输出上限 12,288 token，服务上下文上限 131,072。",
           "- 各组逐步判定并各做一次 B。每条链内顺序执行，六条链并行。产物中的正式答案均为轨迹自己提交的答案。",
           "",
           "|组|轨迹|请求|耗时秒|输出 token|计量缺失|解析失败|重试|最终请求错误|下一步|本步返回|两边未找到|其中空引文|",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for row in rows:
        a=row["attempts"]
        q=row["quote_checks"]
        cnt=Counter(x["source"] for x in q)
        failed=sum(x["parse_error"] is not None and not (
            x["parse_error"]=="json_parse_failed" and x["attempt"]==1) for x in a)
        cells=(row["group"],row["trajectory"],len(a),f"{row['wall']:.3f}",
               sum(x["completion_tokens"] or 0 for x in a),sum(x["completion_tokens"] is None for x in a),
               sum(x["parse_error"]=="json_parse_failed" for x in a),sum(x["attempt"]==2 for x in a),
               failed,cnt["出自下一步思考"],cnt["出自本步返回"],cnt["两边都找不到"],
               sum(not x["quote_present"] for x in q))
        lines.append("|"+"|".join(map(str,cells))+"|")
    lines.extend(["","## 逐请求回执","",
                  "|组|轨迹|阶段|尝试|启动 UTC|耗时秒|输出 token|HTTP|结束原因|错误|",
                  "|---|---|---|---:|---|---:|---:|---:|---|---|"])
    for row in rows:
        for x in row["attempts"]:
            cells=(row["group"],row["trajectory"],x["stage"] if x["phase"]=="A" else "B",
                   x["attempt"],x["request_started_utc"],f"{x['elapsed_seconds']:.3f}",
                   x["completion_tokens"],x["http_status"],x["finish_reason"],x["parse_error"])
            lines.append("|"+"|".join(str(v) if v is not None else "—" for v in cells)+"|")
    (out/"RUN_LOG.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

def load_inputs(doc, sealed):
    raw=doc.read_bytes()
    digest=sha256(raw).hexdigest()
    if digest!="c72c1e8c0223513570d394e6e4f8aef78df5471b8a80575f6431e924a6384aec":
        raise RuntimeError("prepared input changed")
    cases=json.loads(raw)
    if tuple(c["trajectory_id"] for c in cases)!=CASES:
        raise RuntimeError("unexpected trajectories")
    receipt=json.loads((sealed/"S_COMMIT.json").read_bytes())
    pinned=json.loads((sealed/"S_HASHES.json").read_bytes())
    if len(receipt["commit"])!=40 or not receipt["committed_at_utc"]:
        raise RuntimeError("group S commit is missing")
    s={}
    for case in cases:
        tid=case["trajectory_id"]
        for name in ("S_A.jsonl","S_B.json"):
            rel=f"{tid}/{name}"
            path=sealed/rel
            data=path.read_bytes()
            if sha256(data).hexdigest()!=pinned[rel]:
                raise RuntimeError("group S changed since commit")
            if name=="S_A.jsonl":
                s[tid]=[json.loads(row) for row in data.splitlines()]
                if [a["stage"] for a in s[tid]]!=[a["facts"]["stage"] for a in case["steps"]]:
                    raise RuntimeError("sealed S does not align with prepared stages")
    prompts={}
    for group in "SRMO":
        for phase in "AB":
            key=f"{group}_{phase}"
            path=f"PROMPTS/{key}.txt"
            data=(sealed/path).read_bytes()
            check=sha256(data).hexdigest()
            if check!=pinned[path] or check!=PINNED.get(key,PINNED[f"M_{phase}"]):
                raise RuntimeError("system prompt digest changed")
            prompts[group,phase]=data.decode("utf-8")
    return cases, receipt, s, prompts, digest

def main():
    doc,sealed,out,url=sys.argv[1:]
    target=urlsplit(url)
    if (target.scheme,target.hostname,target.path)!=("http","127.0.0.1","/v1") or target.query or target.fragment:
        raise RuntimeError("expected loopback only")
    cases,receipt,s,prompts,digest=load_inputs(Path(doc),Path(sealed))
    out=Path(out)
    out.mkdir(mode=0o700)
    start=utc()
    clock=time.monotonic()
    with ThreadPoolExecutor(max_workers=6) as pool:
        work=[pool.submit(run_chain,g,x,s[x["trajectory_id"]],prompts,
                          out/x["trajectory_id"]/g,target.port) for g in GROUPS for x in cases]
        result=[f.result() for f in work]
    report(out,result,receipt,start,time.monotonic()-clock,digest)
    checks={p.relative_to(out).as_posix():sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.rglob("*")) if p.is_file()}
    (out.parent/"RESULT_HASHES.json").write_text(json.dumps(checks),encoding="ascii")
    print(json.dumps({"files":len(checks),"requests":sum(len(x["attempts"]) for x in result)}),flush=True)

if __name__=="__main__":
    main()
