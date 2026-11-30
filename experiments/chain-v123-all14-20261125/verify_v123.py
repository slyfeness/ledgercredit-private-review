"""Verify preserved full-document inputs, phase receipts, and result hashes."""
from pathlib import Path
import json,re,sys
from v122_inputs import load_cases
from v123_runner import (PHASES,WIRE,prompts_from,prepare_returns,calls_of,atomic,dump)
from v121_filters import ground_answer
from v123_finalize import finish_ledger
from v113_runner import read,digest


def verify(work,control):
    prompts=prompts_from(control)
    cases,meta=load_cases(work)
    run=read(work/"RUN_RECEIPT.json")
    assert (run["runs"],run["stages"])==(28,308)
    assert 0<run["prefix_cache"]["queries"] and 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
    files=work/"results"
    checked, stray_count, doc_count = 0,0,0
    for case in cases:
        tid=case["trajectory_id"]
        views,return_text=prepare_returns(case["steps"])
        for variant in ("a","b"):
            rows=[json.loads(r) for r in (files/"STATE"/tid/f"{variant}.jsonl").read_bytes().splitlines()]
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
                all_strays=[]
                for phase,call in calls_of(row):
                    assert 1<=len(call["attempts"])<=3
                    for attempt in call["attempts"]:
                        r=attempt["receipt"]
                        request=r["request"]
                        assert all(request[k]==WIRE[k] for k in ("model","reasoning_effort","temperature","seed","max_tokens"))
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
                            stray=[k for k in raw if k not in eligible] if isinstance(raw,dict) and not r["error"] else []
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
    assert checked==run["model_requests"]
    hashes={p.relative_to(files).as_posix():digest(p) for p in files.rglob("*") if p.is_file()}
    assert len(hashes)==56
    atomic(work/"VERIFIED.json",dump({"requests":checked,"files":hashes,"stray_keys":stray_count,"q2_calls":doc_count})+"\n")
    print(f"Verified {checked} receipts, 28 chains, 308 stages, {stray_count} stray keys, {doc_count} Q2 document calls")


if __name__=="__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
