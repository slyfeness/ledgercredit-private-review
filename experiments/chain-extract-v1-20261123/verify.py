from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

sys.path.insert(0,"code")
from chain_extractor import audits, encode

root=Path("results")
manifest=json.loads(Path("RESULT_HASHES.json").read_bytes())
seal=json.loads(Path("REF_SEAL.json").read_bytes())
cfg=json.loads(Path("code/config.json").read_bytes())
selection=json.loads(Path("inputs/SELECTION.json").read_bytes())
cases=selection["selected_ids"]
assert cases==["170","528","301","853","55","429","1055","183"]
assert len(manifest)==50 and len(seal["hashes"])==14
for folder, hashes in ((root,manifest),(Path("ref"),seal["hashes"])):
    assert {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}==set(hashes)
    for name,expected in hashes.items():
        assert sha256((folder/name).read_bytes()).hexdigest()==expected, name

def lines(p):
    return [json.loads(row) for row in p.read_bytes().splitlines()]

prompts={name:(Path("code")/(name+".txt")).read_text(encoding="utf-8") for name in ("conditions","extract")}
tot=Counter()
per={}
differ=[]
for q in cases:
    out=root/(q+"__rep1")
    base=Path("ref")/(q+"__rep1")
    data=json.loads((Path("inputs")/q/"PREPARED.json").read_bytes())
    conditions=json.loads((base/"CONDITIONS.json").read_bytes())
    ids={x["id"] for x in conditions["conditions"]}
    raw=lines(out/"RAW_JUDGE.jsonl")
    assert lines(out/"INPUTS.jsonl")==[{"question":data["question"],"numbered_conditions":conditions,"ring":r} for r in data["rings"]]
    per[q]={"rings":len(data["rings"]),"runs":{}}
    for run in ("conditions","T0","T03_A","T03_B", *(("T0_REPEAT",) if q=="170" else ())):
        rows=[a for a in raw if a["run"]==run]
        params=cfg["condition_run"] if run=="conditions" else cfg["runs"]["T0" if run=="T0_REPEAT" else run]
        rings=([None] if run=="conditions" else list(range(len(data["rings"]))))
        assert [a["ring"] for a in rows if a["attempt"]==1]==rings
        chain=[conditions] if run=="conditions" else lines(out/f"CHAIN_{run}.jsonl")
        assert len(chain)==len(rings)
        per[q]["runs"][run]=[len(chain),len(rows)]
        output=[]
        state=None
        for ring in rings:
            attempts=[a for a in rows if a["ring"]==ring]
            assert len(attempts) in (1,2)
            if len(attempts)==2:
                assert attempts[0]["error"]=="json_parse_failed" and attempts[0]["request"]==attempts[1]["request"]
            else:
                assert attempts[0]["error"]!="json_parse_failed"
            l=attempts[-1]
            if ring is None:
                payload={"question":data["question"]}
                source=prompts["conditions"]
            else:
                payload={"question":data["question"],"numbered_conditions":conditions,"prior_chain":output,"ring":data["rings"][ring]}
                source=prompts["extract"]
            for a in attempts:
                r=a["request"]
                assert all(r[k]==v for k,v in params.items())
                assert r["model"]==cfg["model"] and r["max_tokens"]==cfg["max_tokens"] and r["reasoning_effort"]==cfg["reasoning_effort"]
                assert r["messages"]==[{"role":"system","content":source},{"role":"user","content":encode(payload)}]
                assert a["elapsed_seconds"]>=0
                if a["http_status"]==200:
                    rep=json.loads(a["raw_response"])["choices"][0]["message"]
                    expected=rep.get("reasoning") if rep.get("reasoning") is not None else rep.get("reasoning_content")
                    assert a["reasoning_full"]==expected
                tot["requests"]+=1
                tot["tokens"]+=a["output_tokens"] or 0
                tot["parse_failures"]+=a["error"]=="json_parse_failed"
                tot["retries"]+=a["attempt"]==2
                tot["reasoning_full"]+=bool(a["reasoning_full"])
                tot["http_or_transport_failures"]+=a["error"] is not None and a["error"]!="json_parse_failed"
            value=chain[0 if ring is None else ring]
            if l["error"] is not None:
                assert ring is not None
                assert value=={"type":data["rings"][ring]["type"],"extraction_failed":True,"state":state}
                tot["failed_rings"]+=1
            else:
                assert json.loads(l["assistant_content"])==l["parsed"]==value
            if ring is not None:
                assert l["ring_audit"]==audits(value,data["rings"][ring],data["quote_sources"][ring],ids)
                if isinstance(value,dict) and "state" in value:
                    state=value["state"]
            output.append(value)
        if run=="conditions":
            tot["condition_requests"]+=len(rows)
        else:
            tot["extract_requests"]+=len(rows)
            tot["ring_outputs"]+=len(chain)
    if q=="170":
        def raw_text(run):
           return {a["ring"]:a["assistant_content"] for a in raw if a["run"]==run}
        aa,bb=(raw_text(run) for run in ("T0","T0_REPEAT"))
        differ=[i for i in aa if aa[i]!=bb[i]]
        byte_same=(out/"CHAIN_T0.jsonl").read_bytes()==(out/"CHAIN_T0_REPEAT.jsonl").read_bytes()
assert tot["ring_outputs"]==309 and sum(p["rings"] for p in per.values())==100
print(json.dumps({"files":len(manifest)+len(seal["hashes"]),"totals":dict(tot),"per_trajectory":per,
                  "byte_identical":byte_same,"different_raw_rings":differ}))
