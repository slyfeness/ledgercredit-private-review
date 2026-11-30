"""Verify preserved full-document inputs, phase receipts, and result hashes."""
from pathlib import Path
import json,re,sys
from v131_input import inputs, prompts_from
from v131_pair import PHASES,prepare_returns,calls_of,atomic,dump
from v131_q0 import WIRE
from v13_rules import confidence
from v131_rules import prior_candidates, validate_q0
from v131_main import mark_chain
import ledger_v131 as ledger
from v121_filters import ground_answer
from v131_finalize import finish_ledger
from v113_runner import read,digest


def verify(work,control):
    prompts=prompts_from(control)
    old,new,meta=inputs(control,work)
    cases=old+new
    cols=read(work/"CONDITIONS_v131_new.json")
    gold=read(work/"GOLD_NEW.json")["gold"]
    q0=read(work/"Q0_CALLS.json")
    assert set(q0)=={c["query_id"] for c in cases}
    q0_requests,q0_retries=0,0
    for case in cases:
        q=case["query_id"]
        call=q0[q]
        if call["passed"]:
            assert not validate_q0(call["parsed"])
        attempts=call["attempts"]
        assert 1<=len(attempts)<=6
        for ix,a in enumerate(attempts):
            req=a["receipt"]["request"]
            assert req["messages"][0]["content"]==prompts["Q0"]
            body=json.loads(req["messages"][1]["content"])
            assert set(body)<={"题目原文","上一次校验错误"}
            assert body["题目原文"]==meta[q]["question"]
            assert all(req[k]==WIRE[k] for k in ("model","temperature","seed","max_tokens","reasoning_effort"))
            q0_requests+=1
            finish=a["receipt"]["finish_reason"]
            if a["truncation_retry"]:
                assert ix>0
                high=attempts[ix-1]
                assert not high["truncation_retry"] and high["receipt"]["finish_reason"]=="length"
                assert req==high["receipt"]["request"]
                if finish=="length": assert ix==len(attempts)-1 and not call["passed"]
                q0_retries+=1
            elif finish=="length":
                assert ix+1<len(attempts) and attempts[ix+1]["truncation_retry"]
    assert len(q0)==44 and q0_requests==read(work/"Q0_RECEIPT.json")["requests"]
    for case in new:
        q=case["query_id"]
        assert cols[q]==q0[q]
        if cols[q]["passed"]:
            case["conditions"]=cols[q]["parsed"]["conditions"]
            meta[q].update(answer_type=cols[q]["parsed"]["answer_type"],gold=gold[q])
    cases=old+[c for c in new if cols[c["query_id"]]["passed"]]
    run=read(work/"RUN_RECEIPT.json")
    expected_steps=2*sum(len(case["steps"]) for case in cases)
    assert (run["runs"],run["pairs"],run["stages"])==(2*len(cases),len(cases),expected_steps)
    assert run["unjudged_q0"]==[c["query_id"] for c in new if not cols[c["query_id"]]["passed"]]
    assert 0<run["prefix_cache"]["queries"] and 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
    files=work/"results"
    checked, stray_count, doc_count, retry_count = q0_requests,0,0,q0_retries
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
                assert tuple(row["calls"])==PHASES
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
                evidence.extend(rec["evidence"])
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
                        assert all(request[k]==WIRE[k] for k in ("model","temperature","seed","max_tokens"))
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
                        expected=prompts[phase]
                        if phase=="Q4":
                            expected=(expected.replace("{上一步答案}",row["before"]["chain"]["answer"] or "无")
                                              .replace("{所问对象类型}",meta[case["query_id"]]["answer_type"]))
                        assert request["messages"][0]["content"]==expected
                        user=json.loads(request["messages"][1]["content"])
                        assert user["条件清单"]==case["conditions"]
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
                assert all_strays==row["q3_stray_keys"]==row["calls"]["Q3"]["q3_stray_keys"]
                stray_count+=len(all_strays)
                q4=row["calls"]["Q4"]
                name=(q4["parsed"] or {}).get("answer")
                src=ground_answer(name,{
                    "thought":[r["text"] for origin in case["steps"][:i+1] for r in origin["before"]+origin["after"]],
                    "query":[q for origin in case["steps"][:i+2] for q in origin["queries"]],
                    "evidence":[ev["text"] for ev in evidence],
                })
                assert q4["name_check"]["proposed"]==name and q4["name_check"]["matched_source"]==src
            record={"query_id":case["query_id"],"group":case["group"],
                    "conditions":[co["id"] for co in case["conditions"]],
                    "steps":[row["record"] for row in rows]}
            scores=finish_ledger(record,return_text,meta[case["query_id"]]["gold"],meta[case["query_id"]]["t_belief"])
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
    atomic(work/"VERIFIED.json",dump({"requests":checked,"files":hashes,"stray_keys":stray_count,"q2_calls":doc_count,"truncation_retry":retry_count})+"\n")
    print(f"Verified {checked} receipts, {2*len(cases)} chains, {expected_steps} stages, {stray_count} stray keys, {doc_count} Q2 document calls, {retry_count} exact-config length retries")


if __name__=="__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
