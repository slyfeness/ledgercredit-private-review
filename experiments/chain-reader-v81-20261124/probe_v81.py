"""Replay a selected prefix strictly through the frozen, local Actor runtime."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import copy
import http.client
import json
import os
from pathlib import Path
import sys
from time import monotonic

from run_v81 import OLD, HOLD, freeze_gate, put_json, load
from chain_extractor import jsonl

ASK = "Based on the information gathered so far, give your final answer now. Do not call any tools."
REV = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
PROFILE = "306ea3bdc0c03deee19410f3f4ea7acd965988baa05332fa9ff635015fc72204"


def request_source(trace, step):
    step_rounds = sorted({row["round_id"] for row in trace["tool_events"]})
    wanted = 1 if step == 0 else step_rounds[step - 1] + 1
    sent = [r for r in trace["rounds"] if r["round_id"] == wanted and r.get("request_sent")]
    blocked = [r for r in trace["unsent_guard_attempts"] if r["attempted_round_id"] == wanted]
    if len(sent) + len(blocked) == 0:
        return wanted, None, None
    assert len(sent) + len(blocked) == 1
    return wanted, (sent or blocked)[0], "raw_request_path" if sent else "unsent_guard_attempts"


def render_original(tokenizer, request):
    """Match the template and argument decoding used by the frozen Recorder."""
    messages=copy.deepcopy(request["messages"])
    for message in messages:
        if message.get("reasoning") is not None:
            message["reasoning_content"]=message["reasoning"]
        for call in message.get("tool_calls", []):
            function=call["function"]
            if isinstance(function.get("arguments"), str):
                function["arguments"]=json.loads(function["arguments"])
    text=tokenizer.apply_chat_template(messages,tools=request.get("tools"),tokenize=False,
              add_generation_prompt=True,**request["chat_template_kwargs"])
    return tokenizer.encode(text,add_special_tokens=False)


def plan_point(item, source, render, tokenizer):
    q, step = item["query_id"], item["step"]
    assert q in {**OLD, **HOLD}
    trace_dir = source / (q + "__rep1")
    trace_path = trace_dir / "trajectory.json"
    assert sha256(trace_path.read_bytes()).hexdigest() == item["trajectory_sha256"]
    trajectory = load(trace_path)
    meta = trajectory["metadata"]
    assert meta["profile_sha256"] == PROFILE
    assert meta["model"] == "Qwen/Qwen3.5-9B"
    assert meta["model_revision"] == meta["tokenizer_revision"] == REV
    wanted, rec, kind = request_source(trajectory, step)
    receipt = {**item, "actor_round": wanted, "prefix_source": kind}
    if rec is None or not rec.get("raw_request_path"):
        return {**receipt, "status": "缺原始请求"}
    path = Path(rec["raw_request_path"]).resolve()
    assert path.is_relative_to(trace_dir.resolve())
    if not path.is_file():
        return {**receipt, "status": "缺原始请求"}
    original = path.read_bytes()
    body = json.loads(original)
    original_ids=render(tokenizer,body)
    orig_tokens=len(original_ids)
    expected=path.with_name("expected_prompt_token_ids.json")
    if not expected.is_file():
        return {**receipt,"status":"缺原始提示 token"}
    assert original_ids == load(expected), (q,step,"frozen template mismatch")
    assert all(body[k]==value for k,value in meta["sampling"].items())
    exact_guard=rec.get("exact_guard", {})
    if isinstance(exact_guard,dict) and isinstance(exact_guard.get("actual_local_templated_tokens"),int):
        assert exact_guard["actual_local_templated_tokens"] == orig_tokens
    body["messages"].append({"role": "user", "content": ASK})
    expected_modified=render(tokenizer, body)
    length=len(expected_modified)
    cap = int(meta["service_max_model_len"])
    receipt.update(original_sha256=sha256(original).hexdigest(), source_prompt_tokens=orig_tokens,
                   prompt_tokens=length, remaining_context=cap - length,
                   prompt_tokens_sha256=sha256(json.dumps(expected_modified,separators=(",",":")).encode()).hexdigest(),
                   model=meta["model"], revision=REV, profile_sha256=PROFILE, sampling=meta["sampling"])
    if cap - length < 2000:
        return {**receipt, "status": "上下文不足"}
    return {**receipt, "status": "待调用", "request": body}


def probe_one(url, point, sample):
    body=point["request"]
    key = {k:v for k,v in point.items() if k not in ("request","status","sampling")}
    receipt={**key,"sample":sample}
    port=int(url.removeprefix("http://127.0.0.1:"))
    conn=http.client.HTTPConnection("127.0.0.1",port,timeout=1800)
    start=monotonic()
    try:
        conn.request("POST","/v1/chat/completions",json.dumps(body,ensure_ascii=False).encode("utf-8"),
                     headers={"Content-Type":"application/json"})
        response=conn.getresponse()
        raw=response.read().decode("utf-8")
        receipt.update(http_status=response.status,raw=raw)
        if response.status!=200:
            return {**receipt,"status":"请求失败"}
        envelope=json.loads(raw)
        observed=envelope.get("prompt_token_ids")
        verified = isinstance(observed,list) and sha256(
            json.dumps(observed,separators=(",",":")).encode()).hexdigest()==point["prompt_tokens_sha256"]
        receipt["prompt_tokens_verified"]=verified
        if not verified:
            return {**receipt,"status":"前缀不一致"}
        choice=envelope["choices"][0]
        reason=choice.get("finish_reason")
        message=choice["message"]
        content=message.get("content")
        if message.get("tool_calls") or reason in ("tool_calls","function_call"):
            return {**receipt,"status":"未作答","reason":"工具调用","finish_reason":reason}
        if reason=="length":
            return {**receipt,"status":"未作答","reason":"长度截断","finish_reason":reason}
        if reason!="stop" or not isinstance(content,str) or not content.strip():
            return {**receipt,"status":"未作答","reason":"无正式答案","finish_reason":reason}
        return {**receipt,"status":"作答","answer":content,"finish_reason":reason}
    except (OSError,http.client.HTTPException,ValueError,KeyError,IndexError) as error:
        return {**receipt,"status":"请求失败","error":type(error).__name__}
    finally:
        receipt["seconds"]=monotonic()-start
        conn.close()


def main(work,source,actor_sources,mode):
    from transformers import AutoTokenizer
    sys.path.insert(0,str(actor_sources))
    import frozen_search_tool20 as native
    freeze_gate(work/"split.json")
    assert native.PROFILE_SHA==PROFILE and native.base.MODEL_REV==REV
    frozen=load(source.parent/"EXECUTION_FREEZE.json")
    assert native.sha(Path(native.__file__))==frozen["runner_sha256"]
    assert native.sha(actor_sources/"tool_budget.py")==frozen["tool_budget"]["runner_sha256"]
    assert native.sha(Path(native.base.__file__))=="856c65ab0a74116e251999b7d293800ca1086fd8c12f85ee46dbec393cefcfa0"
    tokenizer=AutoTokenizer.from_pretrained(str(native.base.MODEL),local_files_only=True)
    folder=work/"PROBE"
    folder.mkdir(exist_ok=True)
    points=[plan_point(row,source,render_original,tokenizer) for row in load(folder/("PREFLIGHT_PLAN.json" if mode=="preflight" else "PLAN.json"))]
    if mode=="preflight":
        jsonl(folder/"PREFLIGHT.jsonl",[{k:v for k,v in p.items() if k!="request"} for p in points])
        print({"preflight_points":len(points),"tokens_matched":sum("source_prompt_tokens" in p for p in points),
               "below_2000":sum(p["status"]=="上下文不足" for p in points)})
        return
    jsonl(folder/"REQUESTS.jsonl",points)
    active=[p for p in points if p["status"]=="待调用"]
    if not active:
        return
    assert mode=="run"
    start=monotonic()
    devices=os.environ["CUDA_VISIBLE_DEVICES"].split(",")
    assert len(devices)==len(set(devices))==native.SERV["actors"]==4
    actors=[]
    try:
        for i,(device,memory) in enumerate(zip(devices,frozen["memory_per_actor"],strict=True)):
            actors.append(native.make_server(folder/f"actor-{i}",device,memory))
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda server:server.wait(),actors))
        ready=monotonic()-start
        bundles=[[] for _ in actors]
        for i,point in enumerate(active):
            for sample in range(1,5):
                bundles[(i+sample-1)%4].append((point,sample))
        def use_actor(bundle):
            actor, tasks=bundle
            out=[]
            for point,sample in tasks:
                begin=monotonic()
                row=probe_one(actor.url,point,sample)
                item={**row,"seconds":monotonic()-begin}
                out.append(item)
                put_json(folder/"responses"/str(point["query_id"])/f"{point['step']}.{sample}.json",item)
            return out
        with ThreadPoolExecutor(max_workers=4) as pool:
            finished=[r for seq in pool.map(use_actor,zip(actors,bundles,strict=True)) for r in seq]
        order={(r["query_id"],r["step"]):i for i,r in enumerate(points)}
        jsonl(folder/"RAW.jsonl",sorted(finished,key=lambda r:(order[r["query_id"],r["step"]],r["sample"])))
        put_json(folder/"RECEIPT.json",{"job":os.environ["SLURM_JOB_ID"],"step":os.environ["SLURM_STEP_ID"],
             "seconds":monotonic()-start,"startup_seconds":ready,"requests":len(finished),
             "eligible_points":len(active),"points":len(points),"preserved_wire_seed":True})
    finally:
        for actor in actors:
            actor.stop()


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:4]),sys.argv[4])
