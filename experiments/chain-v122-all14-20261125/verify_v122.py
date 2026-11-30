"""Verify preserved full-document inputs, phase receipts, and result hashes."""
from pathlib import Path
import json,re,sys
from v122_inputs import load_cases
from v122_runner import (PHASES,WIRE,prompts_from,prepare_returns,calls_of,atomic,dump)
from v121_filters import ground_answer
from v113_runner import read,digest


def verify(work,control):
    prompts=prompts_from(control)
    cases,meta=load_cases(work)
    run=read(work/"RUN_RECEIPT.json")
    assert (run["runs"],run["stages"])==(28,308)
    assert 0<run["prefix_cache"]["queries"] and 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
    files=work/"results"
    checked, stray_count = 0,0
    for case in cases:
        tid=case["trajectory_id"]
        views,_=prepare_returns(case["steps"])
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
                            assert user["返回句子"]==views[t]["新文档"]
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
    assert checked==run["model_requests"]
    hashes={p.relative_to(files).as_posix():digest(p) for p in files.rglob("*") if p.is_file()}
    assert len(hashes)==56
    atomic(work/"VERIFIED.json",dump({"requests":checked,"files":hashes,"stray_keys":stray_count})+"\n")
    print(f"Verified {checked} receipts, 28 chains, 308 stages, {stray_count} stray keys")


if __name__=="__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
