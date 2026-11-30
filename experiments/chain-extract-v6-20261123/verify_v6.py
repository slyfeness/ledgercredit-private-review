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
from chain_extractor_v4 import missing_checks, prepare_numbered
from chain_extractor_v6 import check_groups, read_prompts, split_clauses, candidate_key, V6Protocol
from chain_extractor_whole import check_steps
from publish_v6 import RESULT_FILES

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
    cfg=json.loads(Path("code/config_v6.json").read_bytes())
    assert cfg["reasoning_effort"]=="medium"
    prompts=read_prompts(Path("code"))
    assert prompt_hashes(prompts)==json.loads(Path("PROMPT_HASHES.json").read_bytes())
    rows=jsonl(ROOT/"CONDITIONS.jsonl")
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
        clauses=split_clauses(question)
        assert r["question_clauses"]==clauses
        current={"question_clauses":clauses}
        assert len(r["attempts"]) in (1,2)
        for attempt in r["attempts"]:
            reply=attempt["receipt"]
            receipt(reply,"C",current)
            totals["condition_requests"]+=1
            current={"question_clauses":clauses,"previous_validation_errors":attempt["validation"]["reasons"]}
        assert r["validation"]==check_groups(question,clauses,r)
        clause_text={part["id"]:part["text"] for part in clauses}
        for condition in r["conditions"]:
            assert condition["text"]==" ".join(clause_text[key] for key in sorted(condition["clauses"],key=lambda key:int(key[1:])))
        totals["condition_retries"]+=r["retried"]
        totals["condition_fallbacks"]+=r["sentence_fallback"]
        conditions=r["conditions"]
        ids=[x["id"] for x in conditions]
        assert r["answer_type"].strip()
        common={"question":question,"conditions":conditions,"所问对象类型":r["answer_type"]}
        for group in ("S",):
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
                assert [row["stage"] for row in states]==[0,*step_ids,final_number]
                assert [row["type"] for row in states]==["start",*(["call"]*len(steps)),"final"]
                assert (folder/"CHAIN.md").read_text(encoding="utf-8").count("## \u7b2c ")==len(steps)
                previous=set()
                for item in states:
                    state=item["state"]
                    names={candidate_key(x["name"]) for x in state["candidates"]}
                    assert len(names)==len(state["candidates"]) and previous<=names
                    assert sum(x["status"]=="\u5f53\u524d" for x in state["candidates"])<=1
                    assert set(state["confirmed"]).isdisjoint(state["open"]) and set(state["confirmed"])|set(state["open"])==set(ids)
                    previous=names

                allowed={("S",0):scope(first),("F",final_number):final_scope}
                proto=V6Protocol(r["answer_type"])
                seen_docids={}
                checker_history=set()
                for st in states:
                    value=st.get("checking_object")
                    if value:
                        checker_history.add(" ".join(value.casefold().split()))
                    conflict=st.get("checking_object_candidate_conflict")
                    if conflict:
                        assert " ".join(conflict.casefold().split()) in checker_history
                        totals["checking_object_conflicts"]+=1
                stats["final_candidates"]=len(states[-1]["state"]["candidates"])
                corpora={}
                corpus=[]
                for s in steps:
                    i=s["step"]
                    corpus.extend(s["snippets"])
                    proto.observe(s)
                    seen_docids[("B",i)]=proto.docids.copy()
                    corpora[("B",i)]=corpus[:]
                    allowed[("A1",i)]=scope(s["before"])
                    allowed[("A2",i)]={sid:v[1] for sid,v in s["document_sentences"].items()}
                    allowed[("B",i)]=scope(s["after"])
                corpora[("F",final_number)]=corpus
                seen_docids[("F",final_number)]=proto.docids.copy()

                for cite in cites:
                    key=(cite["phase"],cite["step"])
                    available=scope(answer) if cite["field"]=="answer_ids" else allowed[key]
                    _, audited=checked_ids(cite["requested_ids"],available)
                    assert all(cite[k]==value for k,value in audited.items())
                    assert not cite["applied"] or cite["valid_ids"]
                    if cite.get("blocked_by_checking_object"):
                        assert not cite["applied"] and cite["field"]=="main_candidate"
                for claim in claims:
                    key=(claim["phase"],claim["step"])
                    refs=claim["cited_sentences"]
                    assert all(allowed[key].get(x["id"])==x["text"] for x in refs)
                    proto.docids=seen_docids[key]
                    assert claim=={"phase":key[0],"step":key[1],
                                  **proto.check_claim(claim["claim"],refs,question,corpora[key])}

                phases={key:list(values) for key,values in groupby(raw,lambda x:(x["phase"],x["stage"]))}
                expected_phases=[("S",0)]
                for i in step_ids:
                    expected_phases.extend((phase,i) for phase in ("A1","A2","B"))
                    record=states[i]["condition_followup"]
                    if record["requested"]:
                        expected_phases.append(("B_followup",i))
                    totals["S_condition_followups"]+=record["requested"]
                    totals["S_conditions_missing_after"]+=len(record["missing_after"])
                    assert states[i]["unjudged_conditions"]==[{"id":key,"status":"未判断"} for key in record["missing_after"]]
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
                last_receipt=assert_phase("F",final_number,{**common,"state":state_view(states[-2]["state"],conditions),"verified_facts":facts,
                                               "last_thinking":last,"answer":answer,
                                               "submission_status":"\u672a\u4ea4\u5377" if terminal["formal_answer"]=="\u672a\u4ea4\u5377" else "\u5df2\u4ea4\u5377",
                                               "termination_reason":terminal["termination_reason"]})
                final=states[-1]
                assert set(final["answer_ids"])<=set(scope(answer))
                wanted=last_receipt["parsed"].get("answer_kind") if isinstance(last_receipt["parsed"],dict) else None
                assert final["reported_answer_kind"]==wanted
                if terminal["formal_answer"]=="未交卷":
                    assert final["answer_kind"]=="未交卷" and not final["answer_ids"]
                else:
                    assert final["answer_kind"]==(wanted if wanted in ("作答","拒答") and not last_receipt["error"] else None)
    assert len(results)==16
    summary={"verified_files":len(actual),"metrics":dict(totals),"per_run":results}
    Path("VERIFY_RECEIPT.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"verified_files":len(actual),"chain_runs":len(results),"metrics":dict(totals)},indent=2))


if __name__=="__main__":
    verify()
