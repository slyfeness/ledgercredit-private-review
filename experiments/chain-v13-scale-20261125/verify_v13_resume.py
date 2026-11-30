"""Verify preserved full-document inputs, phase receipts, and result hashes."""
from pathlib import Path
import json,re,sys
from v13_input import inputs, prompts_from
from v13_pair import PHASES,prepare_returns,calls_of,atomic,dump
from v13_q0 import WIRE
from v13_rules import confidence, validate_q0
from v13_main_resume import mark_chain
import ledger_v123 as ledger
from v121_filters import ground_answer
from v123_finalize import finish_ledger
from v113_runner import read,digest


def verify(work,control):
    prompts=prompts_from(control)
    old,new,meta=inputs(control,work)
    cases=old+new
    cols=read(work/"CONDITIONS_v13_new.json")
    gold=read(work/"GOLD_NEW.json")["gold"]
    q0=read(work/"Q0_CALLS.json")
    assert set(q0)=={c["query_id"] for c in cases}
    assert "medium 补跑" in (work/"Q0_COMPARE_14.md").read_text(encoding="utf-8")
    q0_requests=0
    for case in cases:
        q=case["query_id"]
        call=q0[q]
        if call["passed"]: assert not validate_q0(call["parsed"])
        assert len(call["attempts"])==(2 if q=="183" else 1)
        if q!="183":
            frozen=read(work.parent/"q0_results"/(q+".json"))
            assert all(call[k]==frozen[k] for k in ("parsed","passed","attempts"))
        for index,a in enumerate(call["attempts"]):
            req=a["receipt"]["request"]
            assert req["messages"][0]["content"]==prompts["Q0"]
            assert json.loads(req["messages"][1]["content"])=={"题目原文":meta[q]["question"]}
            assert all(req[k]==WIRE[k] for k in ("model","temperature","seed","max_tokens"))
            assert req["reasoning_effort"]==("medium" if index else "high")
            q0_requests+=1
            if index:
                old_req=call["attempts"][0]["receipt"]["request"]
                assert call["attempts"][0]["receipt"]["finish_reason"]=="length"
                assert req=={**old_req,"reasoning_effort":"medium"}
    assert q0_requests==45
    for case in new:
        q=case["query_id"]
        assert cols[q]["passed"]
        assert cols[q]["parsed"]==q0[q]["parsed"]
        case["conditions"]=cols[q]["parsed"]["conditions"]
        meta[q].update(answer_type=cols[q]["parsed"]["answer_type"],gold=gold[q])
    run=read(work/"RUN_RECEIPT.json")
    expected_steps=2*sum(len(case["steps"]) for case in cases)
    assert run["status"]=="completed" and (run["runs"],run["pairs"],run["stages"])==(88,44,expected_steps)
    assert 0<run["prefix_cache"]["queries"] and 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
    files=work/"results"
    checked, stray_count, doc_count, fallback_count = q0_requests,0,0,1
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

                assert row["fallback_medium"] == any(c["fallback_medium"] for _,c in calls_of(row))
                all_strays=[]
                for phase,call in calls_of(row):
                    attempts=call["attempts"]
                    assert 1<=len(attempts)<=6
                    assert call["fallback_medium"] == any(a["fallback_medium"] for a in attempts)
                    assert call["fallback_medium_count"] == sum(a["fallback_medium"] for a in attempts)
                    for ix,attempt in enumerate(attempts):
                        r=attempt["receipt"]
                        request=r["request"]
                        assert all(request[k]==WIRE[k] for k in ("model","temperature","seed","max_tokens"))
                        if attempt["fallback_medium"]:
                            fallback_count+=1
                            assert ix>0
                            high=attempts[ix-1]
                            assert not high["fallback_medium"] and high["receipt"]["finish_reason"]=="length"
                            assert request=={**high["receipt"]["request"],"reasoning_effort":"medium"}
                            if r["finish_reason"]=="length":
                                assert ix==len(attempts)-1 and not call["passed"]
                        else:
                            assert request["reasoning_effort"]=="high"
                            if r["finish_reason"]=="length":
                                assert ix+1<len(attempts) and attempts[ix+1]["fallback_medium"]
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
    assert len(hashes)==220
    atomic(work/"VERIFIED.json",dump({"requests":checked,"files":hashes,"stray_keys":stray_count,"q2_calls":doc_count,"fallback_medium":fallback_count})+"\n")
    print(f"Verified {checked} receipts, 88 chains, {expected_steps} stages, {stray_count} stray keys, {doc_count} Q2 document calls, {fallback_count} fallbacks")


if __name__=="__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
