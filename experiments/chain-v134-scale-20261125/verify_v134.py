"""Verify preserved full-document inputs, phase receipts, and result hashes."""
from pathlib import Path
import json,re,sys
from v134_input import load
from v134_pair import prepare_returns,calls_of,atomic,dump,finish_ledger
from v134_rules import Q1_CONFIGS,check_document_facts,combine_votes,facts_with_broad
from v131_q0 import WIRE
from v13_rules import confidence
from v131_rules import prior_candidates
from v134_main import mark_chain
import ledger_v134 as ledger
from v121_filters import ground_answer
from v113_runner import read,digest


def verify(control,work,frozen):
    prompts,old,new,meta,hashes=load(control,frozen)
    cases=old+new
    run=read(work/"RUN_RECEIPT.json")
    preflight=read(work/"PREFLIGHT.json")
    assert preflight=={"hashes":hashes,"trajectories":44,"q0_requests":0}
    expected_steps=2*sum(len(case["steps"]) for case in cases)
    assert (run["runs"],run["pairs"],run["stages"],run["q0_requests"])==(88,44,expected_steps,0)
    assert 0<run["prefix_cache"]["queries"] and 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
    files=work/"results_v134"
    checked, stray_count, doc_count, retry_count, normalized_empty_citations = 0,0,0,0,0
    for case in cases:
        tid=case["trajectory_id"]
        views,return_text=prepare_returns(case["steps"])
        paired={}
        for variant in ("a","b"):
            rows=[json.loads(r) for r in (files/"STATE"/tid/f"{variant}.jsonl").read_bytes().splitlines()]
            paired[variant]=rows
            chain=(files/"CHAIN"/tid/f"{variant}.md").read_text(encoding="utf-8")
            assert len(rows)==len(case["steps"])==len(re.findall(r"^## #[0-9]+$",chain,re.M))
            evidence=[]
            for i,(row,step) in enumerate(zip(rows,case["steps"],strict=True)):
                t=step["step"]
                rec=row["record"]
                assert t==row["step"]==row["derived"]["step"]==rec["step"]
                assert rec["query"]==" | ".join(step["queries"]) and "plan_match" not in rec
                assert tuple(row["calls"])==("Q1","Q2","Q3","Q4","Q5")
                votes=row["q1_votes"]
                q1_calls=[b["call"] for b in votes["ballots"]]
                assert len(q1_calls)==3 and row["calls"]["Q1"]==q1_calls[0]
                vote_request=json.loads(q1_calls[0]["attempts"][0]["receipt"]["request"]["messages"][1]["content"])
                known=vote_request["已出现过的对象"]
                targets,recomputed=combine_votes(q1_calls,meta[case["query_id"]]["question"],known)
                assert rec["targets"]==targets and recomputed==votes
                assert "q2_dropped_no_key" not in row
                accepted_sources = []
                docs=views[t]["新文档"]
                per_doc=row["calls"]["Q2"]
                assert [c["docid"] for c in per_doc]==[str(d["docid"]) for d in docs]
                assert row["unjudged_q2_documents"]==[c["docid"] for c in per_doc if not c["passed"]]
                doc_count+=len(docs)
                by_doc=dict(zip((str(d["docid"]) for d in docs),docs,strict=True))
                ordered=[str(d["docid"]) for d in docs]
                seen_order=[ordered.index(ev["doc"]) for ev in rec["evidence"]]
                assert seen_order==sorted(seen_order)
                for ev in rec["evidence"]:
                    assert set(ev["sents"])<={s["id"] for s in by_doc[ev["doc"]]["sentences"]}
                assert [ev["key"] for ev in rec["evidence"]]==[f"E{j}@{t}" for j in range(1,len(rec["evidence"])+1)]
                eids={e["key"] for e in rec["evidence"]}
                verdicts=set(rec["verdicts"])
                missing=set(rec["unjudged_evidence"])
                assert eids==verdicts | (eids & missing) and not verdicts&missing
                assert len(row["calls"]["Q5"])==len(rec["excluded"])
                assert all(set(ev["sents"])<=views[t]["citations"].keys() for ev in rec["evidence"])
                assert row["未判"]==[phase for phase,call in calls_of(row) if not call["passed"]]

                assert row["truncation_retry"] == any(c["truncation_retry"] for _,c in calls_of(row))
                all_strays=[]
                for phase,call in calls_of(row):
                    attempts=call["attempts"]
                    assert 1<=len(attempts)<=6
                    assert call["truncation_retry"] == any(a["truncation_retry"] for a in attempts)
                    assert call["truncation_retry_count"] == sum(a["truncation_retry"] for a in attempts)
                    for ix,attempt in enumerate(attempts):
                        r=attempt["receipt"]
                        request=r["request"]
                        settings=WIRE
                        if phase.startswith("Q1."):
                            phase_name="Q1"
                            settings={**WIRE,**Q1_CONFIGS[int(phase[-1])-1]}
                        else:
                            phase_name=phase
                        assert all(request[k]==settings[k] for k in ("model","temperature","seed","max_tokens","reasoning_effort"))
                        if attempt["truncation_retry"]:
                            retry_count+=1
                            assert ix>0
                            high=attempts[ix-1]
                            assert not high["truncation_retry"] and high["receipt"]["finish_reason"]=="length"
                            assert request==high["receipt"]["request"]
                            if r["finish_reason"]=="length":
                                assert ix==len(attempts)-1 and not call["passed"]
                        else:
                            assert request["reasoning_effort"]=="medium"
                            if r["finish_reason"]=="length":
                                assert ix+1<len(attempts) and attempts[ix+1]["truncation_retry"]
                        expected=prompts[phase_name]
                        if phase=="Q4":
                            expected=(expected.replace("{上一步答案}",row["before"]["chain"]["answer"] or "无")
                                              .replace("{所问对象类型}",meta[case["query_id"]]["answer_type"]))
                        assert request["messages"][0]["content"]==expected
                        user=json.loads(request["messages"][1]["content"])
                        assert user["题目原文"]==meta[case["query_id"]]["question"]
                        assert user["条件清单"]==case["conditions"]
                        if phase_name=="Q1":
                            assert all(user[k]==v for k,v in vote_request.items())
                            assert user["调用前思考"]==step["before"] and user["本次查询"]==step["queries"]
                        assert not {"gold","标准答案","t_belief"}&user.keys()
                        if phase=="Q2":
                            assert user["返回句子"]==[by_doc[call["docid"]]]
                            if call["passed"]: assert len(call["parsed"]["facts"])<=3
                            assert user["本步目标"]==rec["targets"]
                            expected_candidates=prior_candidates([prev["record"] for prev in rows[:i]])
                            assert user["已提到的候选"]==row["prior_candidates_q2"]==expected_candidates
                        if phase=="Q3":
                            eligible={ev["id"] for ev in user["事实清单"]}
                            value=r.get("parsed")
                            raw=value.get("verdicts") if isinstance(value,dict) else None
                            stray=[k for k in raw if k not in eligible] if isinstance(raw,dict) and not r["error"] and r["finish_reason"]!="length" else []
                            assert stray==attempt["q3_stray_keys"]
                            assert set(call["parsed"]["verdicts"])<=eligible
                            all_strays.extend(stray)
                        checked+=1
                for call in per_doc:
                    doc=by_doc[call["docid"]]
                    if call["passed"]:
                        assert not check_document_facts(call["parsed"])
                    valid,invalid=facts_with_broad(call["parsed"] or {"facts":[]},
                        {co["id"] for co in case["conditions"]},
                        {sent["id"] for sent in doc["sentences"]})
                    accepted_sources.extend(valid)
                assert len(accepted_sources)==len(rec["evidence"])
                for source, ev in zip(accepted_sources,rec["evidence"],strict=True):
                    assert "evidence_id" not in ev and ev["broad"] in ("是","否")
                    assert ev["sents"]==source["ids"]
                    assert all(ev[k]==source[k] for k in ("broad","about","fact","conditions","strength"))
                    raw_text=" ".join(views[t]["citations"][idx]["text"] for idx in source["ids"])
                    normalized_empty=bool(meta[case["query_id"]]["gold"] and raw_text and not ledger.norm(raw_text))
                    normalized_empty_citations+=normalized_empty
                    assert ev["text"]==("" if normalized_empty else raw_text)
                    evidence.append(raw_text)
                assert all_strays==row["q3_stray_keys"]==row["calls"]["Q3"]["q3_stray_keys"]
                stray_count+=len(all_strays)
                q4=row["calls"]["Q4"]
                name=(q4["parsed"] or {}).get("answer")
                src=ground_answer(name,{
                    "thought":[r["text"] for origin in case["steps"][:i+1] for r in origin["before"]+origin["after"]],
                    "query":[q for origin in case["steps"][:i+2] for q in origin["queries"]],
                    "evidence":evidence,
                })
                assert q4["name_check"]["proposed"]==name and q4["name_check"]["matched_source"]==src
            record={"query_id":case["query_id"],"group":case["group"],
                    "conditions":[co["id"] for co in case["conditions"]],
                    "steps":[row["record"] for row in rows]}
            scores=finish_ledger(record,return_text,meta[case["query_id"]])
            assert json.loads(dump(scores["steps"]))==[row["derived"] for row in rows]
            pristine=ledger.render(record,scores,f"{tid} · {variant}")
            if variant=="b":
                assert pristine==chain
            else:
                chain_a,pristine_a=chain,pristine
        conf=confidence(paired["a"],paired["b"])
        actual=[json.loads(l) for l in (files/"CONFIDENCE"/tid/"CONFIDENCE.jsonl").read_bytes().splitlines()]
        assert conf==actual and mark_chain(pristine_a,conf)==chain_a
    assert checked==run["model_requests"]
    hashes={p.relative_to(files).as_posix():digest(p) for p in files.rglob("*") if p.is_file()}
    assert len(hashes)==5*len(cases)
    atomic(work/"VERIFIED.json",dump({"requests":checked,"files":hashes,"stray_keys":stray_count,
        "q2_calls":doc_count,"truncation_retry":retry_count,"normalized_empty_citations":normalized_empty_citations})+"\n")
    print(f"Verified {checked} receipts, {2*len(cases)} chains, {expected_steps} stages, {stray_count} stray keys, {doc_count} Q2 document calls, {retry_count} exact-config length retries")


if __name__=="__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
