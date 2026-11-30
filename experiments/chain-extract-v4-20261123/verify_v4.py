from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import json
import sys

sys.path.insert(0,"code")
from chain_extractor import request_body
from chain_extractor_v2 import prompt_hashes
from chain_extractor_v2 import obj
from chain_extractor_v3 import checked_ids, scope, state_view
from chain_extractor_v4 import check_claim, missing_checks, prepare_numbered, v4_prompts, whole_payload
from chain_extractor_whole import check_steps
from publish_v4 import RESULT_FILES

SOURCE=Path('C:/Users/24413/.codex/chain-extract-v1-20261123/inputs')
ROOT=Path("results")
IDS=["170","528","301","853","55","429","1055","183"]


def jsonl(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line]


def verify():
    expected=json.loads(Path("RESULT_HASHES.json").read_bytes())
    actual={p.relative_to(ROOT).as_posix():sha256(p.read_bytes()).hexdigest()
            for p in ROOT.rglob("*") if p.is_file()}
    assert actual==expected and set(actual)==RESULT_FILES
    cfg=json.loads(Path("code/config_v4.json").read_bytes())
    assert cfg["reasoning_effort"]=="medium"
    prompts=v4_prompts(Path("code"))
    assert prompt_hashes(prompts)==json.loads(Path("PROMPT_HASHES.json").read_bytes())
    cond_file=Path("C:/Users/24413/.codex/chain-extract-v3-20261123/results/CONDITIONS.jsonl")
    assert sha256(cond_file.read_bytes()).hexdigest()=="c308571c82b1eb1e7dd55436258a2c3bf35436dd406b3f9cd17bd6ef0156692c"
    rows=jsonl(cond_file)
    assert [c["query_id"] for c in rows]==IDS
    runlog=(ROOT/"RUN_LOG.md").read_text(encoding="utf-8")
    assert "## \u4ea4\u4ed8\u524d\u81ea\u67e5" in runlog[:100]
    assert all(digest in runlog for digest in prompt_hashes(prompts).values())
    totals=Counter()
    results={}

    def receipt(row,phase,body,cap=16384):
        assert row["request"]==request_body(prompts[phase],body,{**cfg,"max_tokens":cap})
        totals["requests"]+=1
        totals["http_200"]+=row["http_status"]==200
        totals["json_parse_failures"]+=row["error"]=="json_parse_failed"
        totals["length_finishes"]+=row["finish_reason"]=="length"
        totals["reasoning_saved"]+=row["reasoning_full"] is not None
        totals["output_tokens"]+=row["output_tokens"] or 0

    for r in rows:
        q=r["query_id"]
        data=json.loads((SOURCE/q/"PREPARED.json").read_bytes())
        question=data["question"]
        conditions=r["conditions"]
        ids=[x["id"] for x in conditions]
        common={"question":question,"conditions":conditions}
        for group in ("S","W"):
            first,steps,last,answer,terminal=prepare_numbered(data,group)
            final_scope={**scope(last),**scope(answer)}
            final_number=len(steps)+1
            step_ids=[r["step"] for r in steps]
            for run in ("R1","R2"):
                folder=ROOT/group/(q+"__rep1")/run
                raw=jsonl(folder/"RAW.jsonl")
                states=jsonl(folder/"STATE.jsonl")
                cites=jsonl(folder/"CITES.jsonl")
                claims=jsonl(folder/"CLAIMS.jsonl")
                stats={"requests":len(raw),"stages":len(steps),"output_tokens":sum(r["output_tokens"] or 0 for r in raw),
                       "state_carried":sum(x["state_carried_due_to_failure"] for x in states),
                       "invalid_ids":sum(len(x["invalid_ids"]) for x in cites),
                       "claim_lookup":dict(Counter(x["status"] for x in claims))}
                results[f"{group}/{q}/{run}"]=stats
                totals[group+"_requests"]+=len(raw)
                if group=="W":
                    assert raw and all(row["phase"]=="W" for row in raw)
                    expanded=False
                    for i,row in enumerate(raw):
                        cap=row["request"]["max_tokens"]
                        assert cap in (16384,32768)
                        if cap==32768:
                            assert not expanded and i==len(raw)-1 and i>0
                            assert raw[i-1]["finish_reason"]=="length"
                            expanded=True
                        if i<len(raw)-1:
                            assert row["error"] in ("json_parse_failed","output_length_limit")
                        receipt(row,"W",whole_payload(common,first,steps,last,answer,terminal),cap)
                    assert [row["attempt"] for row in raw]==list(range(1,len(raw)+1))
                    assert len(raw)<=4+expanded
                    _, check=check_steps(raw[-1]["parsed"],step_ids)
                    check.update(request_error=raw[-1]["error"],length_retry=expanded)
                    assert check==json.loads((folder/"STEP_CHECK.json").read_bytes())
                    stats.update(step_check=check["exact_order_and_count"],length_retry=expanded,whole_failed=bool(check["request_error"]))
                    if check["request_error"]:
                        assert not states and not cites and not claims
                        continue

                assert [row["stage"] for row in states]==[0,*step_ids,final_number]
                assert [row["type"] for row in states]==["start",*(["call"]*len(steps)),"final"]
                assert (folder/"CHAIN.md").read_text(encoding="utf-8").count("## \u7b2c ")==len(steps)
                previous=set()
                for item in states:
                    state=item["state"]
                    names={x["name"] for x in state["candidates"]}
                    assert len(names)==len(state["candidates"]) and previous<=names
                    assert sum(x["status"]=="\u5f53\u524d" for x in state["candidates"])<=1
                    assert set(state["confirmed"]).isdisjoint(state["open"]) and set(state["confirmed"])|set(state["open"])==set(ids)
                    previous=names

                allowed={("S",0):scope(first),("F",final_number):final_scope}
                corpora={}
                corpus=[]
                for s in steps:
                    i=s["step"]
                    corpus.extend(s["snippets"])
                    corpora[("B",i)]=corpus[:]
                    allowed[("A1",i)]=scope(s["before"])
                    allowed[("A2",i)]={sid:v[1] for sid,v in s["document_sentences"].items()}
                    allowed[("B",i)]=scope(s["after"])
                corpora[("F",final_number)]=corpus

                for cite in cites:
                    key=(cite["phase"],cite["step"])
                    available=allowed[key]
                    _, audited=checked_ids(cite["requested_ids"],available)
                    assert all(cite[k]==value for k,value in audited.items())
                    assert not cite["applied"] or cite["valid_ids"]
                for claim in claims:
                    key=(claim["phase"],claim["step"])
                    refs=claim["cited_sentences"]
                    assert all(allowed[key].get(x["id"])==x["text"] for x in refs)
                    assert claim=={"phase":key[0],"step":key[1],**check_claim(claim["claim"],refs,question,corpora[key])}
                if group=="W":
                    continue

                phases={key:list(values) for key,values in groupby(raw,lambda x:(x["phase"],x["stage"]))}
                expected_phases=[("S",0)]
                for i in step_ids:
                    expected_phases.extend((phase,i) for phase in ("A1","A2","B"))
                    record=states[i]["condition_followup"]
                    if record["requested"]:
                        expected_phases.append(("B_followup",i))
                    totals["S_condition_followups"]+=record["requested"]
                    totals["S_conditions_missing_after"]+=len(record["missing_after"])
                expected_phases.append(("F",final_number))
                assert list(phases)==expected_phases
                def assert_phase(phase,i,body):
                    tries=phases[phase,i]
                    assert len(tries) in ((1,) if phase=="B_followup" else (1,2,3,4))
                    assert [r["attempt"] for r in tries]==list(range(1,len(tries)+1))
                    assert all(r["error"]=="json_parse_failed" for r in tries[:-1])
                    for row in tries:
                        receipt(row,"B" if phase=="B_followup" else phase,body)
                    totals["S_parse_retries"]+=len(tries)-1
                    return tries[-1]
                assert_phase("S",0,{**common,"start_thinking":first})
                facts=[]
                for s in steps:
                    i=s["step"]
                    state=states[i-1]["state"]
                    pre=state_view(state,conditions)
                    head={**common,"state":pre,"queries":[c["query"] for c in s["calls"]]}
                    assert_phase("A1",i,{**head,"thinking_before":s["before"]})
                    assert_phase("A2",i,{**head,"returns":[{k:v for k,v in c.items() if k!="query"} for c in s["calls"]]})
                    facts.extend({"step":i,"fact":x["key"]} for x in cites
                                 if x["phase"]=="A2" and x["step"]==i and x["field"]=="new_facts" and x["applied"])
                    b={**common,"state":pre,"verified_facts":facts,"thinking_after":s["marker"] or s["after"]}
                    first_b=assert_phase("B",i,b)
                    followup=states[i]["condition_followup"]
                    before=missing_checks(obj(first_b["parsed"]),state["open"])
                    assert before==followup["missing_before"]
                    assert followup["requested"]==(bool(before) and not first_b["error"])
                    if followup["requested"]:
                        after=assert_phase("B_followup",i,{**b,"missing_condition_ids":before})
                        recovered=set(before)-set(missing_checks(obj(after["parsed"]),before)) if not after["error"] else set()
                        assert followup["missing_after"]==[k for k in before if k not in recovered]
                    else:
                        assert followup["missing_after"]==before
                assert_phase("F",final_number,{**common,"state":state_view(states[-2]["state"],conditions),"verified_facts":facts,
                                               "last_thinking":last,"answer":answer,
                                               "submission_status":"\u672a\u4ea4\u5377" if terminal["formal_answer"]=="\u672a\u4ea4\u5377" else "\u5df2\u4ea4\u5377",
                                               "termination_reason":terminal["termination_reason"]})
    assert len(results)==32
    print(json.dumps({"verified_files":len(actual),"metrics":dict(totals),"per_run":results},indent=2))


if __name__=="__main__":
    verify()
