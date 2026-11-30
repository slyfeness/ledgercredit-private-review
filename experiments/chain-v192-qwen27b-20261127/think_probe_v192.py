"""Replay preselected real request bodies against the thinking configuration."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
from sys import argv
from time import monotonic

from qwen_v192 import prompt_path, transport, wire
from run_v192 import FORBIDDEN, read, save


def enum_counts(kind, parsed):
    if not isinstance(parsed,dict):
        return 0,0
    if kind=="T":
        rows=parsed.get("targets")
        if not isinstance(rows,list):
            return 0,1
        return sum(isinstance(row,dict) and isinstance(row.get("object"),str)
                   and row["object"].strip().lower() not in ("","unknown","none","null")
                   for row in rows),len(rows)
    if kind=="D":
        facts=parsed.get("facts")
        if not isinstance(facts,list):
            return 0,1
        values=[row.get("effect") if isinstance(row,dict) else None
                for fact in facts if isinstance(fact,dict)
                for row in (fact.get("conditions") if isinstance(fact.get("conditions"),list) else [])]
        return sum(v in ("支持","否定","线索") for v in values),len(values)
    if kind=="Q":
        rows=parsed.get("reactions")
        if not isinstance(rows,list):
            return 0,1
        return sum(isinstance(row,dict) and row.get("reaction") in ("采纳","否定","没提")
                   for row in rows),len(rows)
    actual,verdict=parsed.get("actually_rejected"),parsed.get("verdict")
    return int(type(actual) is bool and (verdict in ("成立","不成立","说不清") if actual else verdict is None)),1


def completion_breakdown(attempt, tokenizer):
    total=attempt["output_tokens"]
    if attempt["http_status"] != 200:
        return dict(reasoning_tokens=None,content_tokens=None,total_output_tokens=total,token_method=None)
    reply=json.loads(attempt["raw_response"])
    message=reply["choices"][0]["message"]
    reasoning=message.get("reasoning") or message.get("reasoning_content") or ""
    content=message.get("content") or ""
    reasoning_count=(reply.get("usage",{}).get("completion_tokens_details") or {}).get("reasoning_tokens")
    method="server"
    if type(reasoning_count) is not int or type(total) is not int or not 0 <= reasoning_count <= total:
        reasoning_count=len(tokenizer.encode(reasoning,add_special_tokens=False))
        method="retokenized_split"
    return dict(reasoning_tokens=reasoning_count,content_tokens=len(tokenizer.encode(content,add_special_tokens=False)),
                total_output_tokens=total,token_method=method)


def gate_summary(rows):
    tokens=[r["total_output_tokens"] for r in rows]
    avg=mean(tokens) if len(tokens)==12 and all(type(t) is int for t in tokens) else None
    trunc=sum(r["truncated"] for r in rows)
    valid=sum(r["json_valid"] for r in rows)
    return dict(count=len(rows),mean_total_output_tokens=avg,truncated=trunc,json_valid=valid,
                go=len(rows)==12 and valid==12 and trunc==0 and avg is not None and avg<=1800)


def main(service_path, work, archive, roster_file, model_path):
    from collect_v16 import input_keys
    from transformers import AutoTokenizer
    service=read(service_path)
    assert service["tp"]==1 and service["replicas"]==4 and service["context"]==16384
    endpoints=service["endpoints"]
    assert len(set(endpoints))==4
    baseline=read(archive/"SUMMARY.json")["roster"]
    allowed={(r["group"],r["id"]) for r in baseline["items"]}
    assert baseline["subset"]=="pilot8" and len(allowed)==8
    roster=read(roster_file)
    assert len(roster)==12 and len({p["path"] for p in roster})==12
    clients=[transport(endpoint) for endpoint in endpoints]
    tokenizer=AutoTokenizer.from_pretrained(model_path,local_files_only=True,trust_remote_code=False)
    prompts={k:prompt_path(Path(__file__).parent,k,"think").read_text(encoding="utf-8") for k in "TDQV"}

    def invoke(item):
        index, spec=item
        path=Path(spec["path"])
        group,qid,variant,step,_=path.parts
        assert (group,qid) in allowed and variant=="a"
        prior=read(archive/"receipts"/path)
        kind=prior["kind"]
        body=json.loads(prior["attempts"][0]["request"]["messages"][1]["content"])
        assert not FORBIDDEN & set(input_keys(body))
        replica=index % len(clients)
        attempt=clients[replica].complete(wire(prompts[kind],body,"think"))
        parsed=attempt["parsed"]
        r=spec | dict(kind=kind,group=group,qid=qid,step=int(step),replica=replica,
                       json_valid=isinstance(parsed,dict),truncated=attempt["finish_reason"]=="length",
                       enum_valid=enum_counts(kind,parsed), baseline_parsed=prior["parsed"],attempt=attempt)
        r.update(completion_breakdown(attempt,tokenizer))
        save(work/"probe_receipts"/f"{index+1:02d}.json",r)
        return r

    began=monotonic()
    with ThreadPoolExecutor(max_workers=12) as pool:
        rows=list(pool.map(invoke,enumerate(roster)))
    assert {r["kind"] for r in rows}=={"T","D","Q","V"}
    gate=gate_summary(rows)
    save(work/"THINK_PROBE.json",dict(gate=gate,cases=rows,seconds=round(monotonic()-began,2),
                                     service_sha256=sha256(service_path.read_bytes()).hexdigest()))
    print(json.dumps(gate),flush=True)


if __name__=="__main__":
    main(*(Path(x) for x in argv[1:]))

