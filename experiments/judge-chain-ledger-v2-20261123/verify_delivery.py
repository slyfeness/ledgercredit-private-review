from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from run_v2 import HISTORY, NOTES, load_inputs, quote_source

def rows(p):
    return [json.loads(line) for line in p.read_bytes().splitlines()]

def notes(x):
    return {k:x.get(k) if isinstance(x,dict) else None for k in NOTES}

folder=Path("final_delivery")
manifest=json.loads(Path("RESULT_HASHES.json").read_bytes())
sealed=Path("stage_s")
seal_hashes=json.loads(Path("S_HASHES.json").read_bytes())
for root, hashes in ((folder,manifest),(sealed,seal_hashes)):
    assert set(hashes)=={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    for name,digest in hashes.items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest
assert len(manifest)==19 and len(seal_hashes)==16
cases,receipt,s,prompts,digest=load_inputs(Path("INPUT_CHECKED.json"),Path("sealed"))
audit=rows(sealed/"AUDIT.jsonl")
assert len(audit)==17
results=[]
for case in cases:
    tid=case["trajectory_id"]
    manifest_facts=rows(sealed/tid/"FACTS.jsonl")
    assert manifest_facts==[x["facts"] for x in case["steps"]]
    for group in "RMO":
        base=folder/tid/group
        raw=rows(base/"RAW_JUDGE.jsonl")
        a=rows(base/"LEDGER_A.jsonl")
        b=json.loads((base/"FINAL_B.json").read_bytes())
        assert [x["stage"] for x in a]==[x["facts"]["stage"] for x in case["steps"]]
        seen={}
        doc_cache={}
        first=[]
        prefix=[]
        b_rows=[]
        for r in raw:
            key=(r["phase"],r["stage"])
            if r["attempt"]==1:
                assert key not in seen
                first.append(key)
            else:
                prior=seen[key]
                assert r["attempt"]==2 and prior["attempt"]==1 and prior["parse_error"]=="json_parse_failed"
                assert prior["request"]==r["request"]
            seen[key]=r
        assert first==[("A",x["stage"]) for x in a]+[("B",None)]
        for index,key in enumerate(first):
            r=seen[key]
            assert r["request_started_utc"].replace("+00:00","Z")>=receipt["committed_at_utc"]
            req=r["request"]
            assert req["model"]=="gpt-oss-120b" and req["temperature"]==0 and req["reasoning_effort"]=="high"
            assert [m["role"] for m in req["messages"]]==["system","user"]
            assert req["messages"][0]["content"]==prompts[group,key[0]]
            payload=json.loads(req["messages"][1]["content"])
            common={"question":case["question"],"assertions":case["assertions"]}
            if key[0]=="B":
                assert payload=={**common,"ledger":b_rows,"formal_answer":case["formal_answer"]}
                if r["parse_error"] is None:
                    reply=json.loads(r["raw_response"])["choices"][0]["message"]
                    assert b==json.loads(reply["content"])
                else:
                    assert b is None
                break
            step=case["steps"][index]
            facts=step["facts"]
            current={**facts,"thinking_before":step["thinking_before"],"next_thinking":step["next_thinking"]}
            if "formal_answer" in step:
                current["formal_answer"]=step["formal_answer"]
            assert payload=={**common,"current":current,"ledger_before":prefix}
            assert r["parse_error"]==a[index]["parse_error"]
            if r["parse_error"] is None:
                reply=json.loads(r["raw_response"])["choices"][0]["message"]
                assert a[index]["output"]==json.loads(reply["content"])
                assert r["reasoning_full"]==(reply.get("reasoning") if reply.get("reasoning") is not None else reply.get("reasoning_content"))
            else:
                assert a[index]["output"] is None
            observed=[]
            for d in facts["returned"]:
                if "snippet" in d:
                    doc_cache[d["docid"]]=d["snippet"]
                observed.append(doc_cache[d["docid"]])
            assert a[index]["reaction_quote_check"]==quote_source(a[index]["output"],step["next_thinking"],observed)
            summary=notes(s[tid][index] if group=="O" else a[index]["output"])
            prefix.append({**{k:facts[k] for k in HISTORY},**{k:summary[k] for k in NOTES[:-1]}})
            b_rows.append({**facts,**summary})
        results.append({"group":group,"trajectory":tid,"requests":len(raw),"parsed_final_records":sum(r["parse_error"] is None for r in seen.values()),
                        "parse_failures":sum(r["parse_error"]=="json_parse_failed" for r in raw),
                        "final_failures":sum(r["parse_error"] is not None for r in seen.values()),
                        "retries":sum(r["attempt"]==2 for r in raw),"reasoning_full":sum(r["reasoning_present"] for r in raw),
                        "quote_sources":dict(Counter(x["reaction_quote_check"]["source"] for x in a)),
                        "tokens":sum(r["completion_tokens"] or 0 for r in raw),
                        "finish_reasons":dict(Counter(r["finish_reason"] for r in raw))})
print(json.dumps({"verified_files":len(manifest)+len(seal_hashes),"groups":results}))
