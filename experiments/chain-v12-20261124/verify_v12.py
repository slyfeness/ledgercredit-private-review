"""Validate v12 output, exact request scope, and SHA-256 on the Slurm node."""
from collections import Counter
import json
from pathlib import Path
import re
import sys

from v12_runner import PHASES, WIRE, calls_of, atomic, dump, digest, frozen_inputs, prompts_from
from v112_runner import read, prepare_returns


def verify(work, control, prior_control):
    prompts = prompts_from(control)
    cases, _, _ = frozen_inputs(prior_control, work)
    root = work / "results"
    receipt = read(work/"RUN_RECEIPT.json")
    assert (receipt["runs"],receipt["stages"])==(12,170)
    requests, reasons=0, Counter()
    for case in cases:
        tid=case["trajectory_id"]
        visible,_=prepare_returns(case["steps"])
        for variant in ("a","b"):
            rows=[json.loads(line) for line in (root/"STATE"/tid/f"{variant}.jsonl").read_bytes().splitlines()]
            chain=(root/"CHAIN"/tid/f"{variant}.md").read_text(encoding="utf-8")
            assert len(re.findall(r"^## #[0-9]+$",chain,re.M))==len(rows)==len(case["steps"])
            for row, step in zip(rows,case["steps"],strict=True):
                idx=step["step"]
                assert idx==row["step"]==row["derived"]["step"]==row["record"]["step"]
                assert row["record"]["query"]==" | ".join(step["queries"])
                assert "plan_match" not in row["record"]
                assert tuple(row["calls"])==PHASES
                assert len(row["calls"]["Q5"])==len(row["record"]["excluded"])
                assert row["未判"]==[phase for phase,call in calls_of(row) if not call["passed"]]
                seen_ids={s for doc in row["selection"]["Q2_selected"] for s in doc["kept_ids"]}
                v2_ids={x["docid"] for x in visible[idx]["新文档"]}
                assert seen_ids<=visible[idx]["citations"].keys()
                for phase,call in calls_of(row):
                    assert 1<=len(call["attempts"])<=3
                    for attempt in call["attempts"]:
                        r=attempt["receipt"]
                        req=r["request"]
                        assert all(req[param]==WIRE[param] for param in ("model","reasoning_effort","temperature","seed","max_tokens"))
                        expected=prompts[phase]
                        if phase=="Q4":
                            expected=expected.replace("{上一步答案}",row["before"]["chain"]["answer"] or "无")
                        assert req["messages"][0]["content"]==expected
                        payload=json.loads(req["messages"][1]["content"])
                        assert payload["条件清单"]==case["conditions"]
                        assert not {"gold","标准答案","t_belief"} & set(payload)
                        if phase=="Q1":
                            assert payload["调用前思考"]==step["before"] and payload["本次查询"]==step["queries"]
                        elif phase=="Q2":
                            assert {doc["docid"] for doc in payload["返回句子"]}==v2_ids
                            assert all(len(doc["sentences"])<=60 for doc in payload["返回句子"])
                            assert {s["id"] for doc in payload["返回句子"] for s in doc["sentences"]}==seen_ids
                        elif phase in ("Q3","Q4") and idx==len(case["steps"]):
                            assert payload["正式答案"]==step["final_sentences"] and "下一次查询" not in payload
                        elif phase in ("Q3","Q4"):
                            assert payload["下一次查询"]==case["steps"][idx]["queries"] and "正式答案" not in payload
                        reasons[phase,str(r.get("finish_reason"))]+=1
                        requests+=1
                assert all(set(e["sents"])<=seen_ids for e in row["record"]["evidence"])
                fresh={e["key"] for e in row["record"]["evidence"]}
                assert fresh==set(row["record"]["verdicts"]) | (fresh & set(row["record"]["unjudged_evidence"]))
                assert not set(row["record"]["verdicts"]) & set(row["record"]["unjudged_evidence"])
    assert requests==receipt["model_requests"]
    hashes={p.relative_to(root).as_posix():digest(p) for p in root.rglob("*") if p.is_file()}
    assert len(hashes)==24
    return {"files":hashes,"requests":requests,"finish_reasons":{".".join(k):v for k,v in reasons.items()}}


if __name__=="__main__":
    work,control,prior=map(Path,sys.argv[1:])
    atomic(work/"VERIFIED.json",dump(verify(work,control,prior))+"\n")
