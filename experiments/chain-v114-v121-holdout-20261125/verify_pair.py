from collections import Counter
import json,re,sys
from pathlib import Path

import v114_runner as base
import v121_runner as short
from v121_filters import ground_answer
from holdout_types import load_types


def verify(root,control,prior):
    types=load_types(root,base.IDS)
    setup={
        "v114":(*base.frozen_inputs(control,root/"v114")[:1],base.frozen_inputs(control,root/"v114")[2]),
        "v121":(short.frozen_holdout(prior,root/"v121")[0],short.prompts_from(control)),
    }
    all_files={}
    for version,(cases,prompts) in setup.items():
        work=root/version
        output=work/"results"
        run=base.read(work/"RUN_RECEIPT.json")
        assert run["runs"]==16 and run["stages"]==138
        assert 0<=run["prefix_cache"]["hits"]<=run["prefix_cache"]["queries"]
        assert run["prefix_cache"]["queries"]>0
        requests=0
        for case in cases:
            tid=case["trajectory_id"]
            views,_=base.prepare_returns(case["steps"])
            for variant in ("a","b"):
                path=output/"STATE"/tid/f"{variant}.jsonl"
                rows=[json.loads(l) for l in path.read_bytes().splitlines()]
                md=(output/"CHAIN"/tid/f"{variant}.md").read_text(encoding="utf-8")
                assert len(rows)==len(re.findall(r"^## #[0-9]+$",md,re.M))==len(case["steps"])
                archive=[]
                for i,(row,step) in enumerate(zip(rows,case["steps"],strict=True)):
                    assert row["step"]==step["step"]==row["derived"]["step"]==row["record"]["step"]
                    assert row["record"]["query"]==" | ".join(step["queries"])
                    fresh={x["key"] for x in row["record"]["evidence"]}
                    verdicts=set(row["record"]["verdicts"])
                    unjudged=set(row["record"]["unjudged_evidence"])
                    assert fresh==verdicts | (unjudged & fresh) and not verdicts&unjudged
                    archive.extend(row["record"]["evidence"])
                    calls=row["calls"].items() if version=="v114" else short.calls_of(row)
                    for phase,call in calls:
                        for attempt in call["attempts"]:
                            request=attempt["receipt"]["request"]
                            assert all(request[k]==base.WIRE[k] for k in ("model","reasoning_effort","temperature","seed","max_tokens"))
                            prompt=prompts[phase]
                            if phase=="Q4":
                                prompt=(prompt.replace("{上一步答案}",row["before"]["chain"]["answer"] or "无")
                                              .replace("{所问对象类型}",types[case["query_id"]]))
                            assert request["messages"][0]["content"]==prompt
                            payload=json.loads(request["messages"][1]["content"])
                            assert payload["条件清单"]==case["conditions"]
                            assert not {"gold","标准答案","t_belief"}&payload.keys()
                            if phase=="B2":
                                assert payload["所问对象类型"]==types[case["query_id"]]
                                assert payload["另一套抽取记录给出的此刻的主要候选"]==(step["candidate_after"] or "无")
                            else:
                                assert "所问对象类型" not in payload
                            if phase=="Q2":
                                new=views[step["step"]]["新文档"]
                                targets=row["record"]["targets"]
                                if not targets or any(t["object"].strip()=="未知" for t in targets):
                                    assert payload["返回句子"]==new
                                else:
                                    assert all(len(doc["sentences"])<=60 for doc in payload["返回句子"])
                                    assert {d["docid"] for d in payload["返回句子"]}=={d["docid"] for d in new}
                            requests+=1
                    if version=="v121":
                        q4=row["calls"]["Q4"]
                        check=q4["name_check"]
                        proposed=(q4["parsed"] or {}).get("answer")
                        assert check["proposed"]==proposed
                        source=ground_answer(proposed,{
                           "thought":[r["text"] for origin in case["steps"][:i+1] for r in origin["before"]+origin["after"]],
                           "query":[q for origin in case["steps"][:i+2] for q in origin["queries"]],
                           "evidence":[ev["text"] for ev in archive],
                        })
                        assert check["matched_source"]==source
                        assert (row["record"]["answer_chain"] or {}).get("answer")== (proposed if source else None)
                        assert all(set(ev["sents"])<=views[step["step"]]["citations"].keys() for ev in row["record"]["evidence"])
        assert requests==run["model_requests"]
        hashes={r.relative_to(output).as_posix():base.digest(r) for r in output.rglob("*") if r.is_file()}
        assert len(hashes)==(33 if version=="v114" else 32)
        all_files[version]={"files":hashes,"requests":requests}
        base.atomic(work/"VERIFIED.json",base.dump(all_files[version])+"\n")
    base.atomic(root/"VERIFIED.json",base.dump(all_files)+"\n")
    print("Verified both versions, 32 chains and 276 stages")


if __name__=="__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
