"""Verify all four probe attempts at each planned point and materialize scores."""
from collections import Counter
from pathlib import Path

from run_v81 import load, put_json, rows
from chain_extractor import jsonl
from probe_v81 import ASK


def main(root):
    probe=root/"PROBE"
    plan=load(probe/"PLAN.json")
    points=rows(probe/"REQUESTS.jsonl")
    attempts=rows(probe/"RAW.jsonl")
    run=load(probe/"RECEIPT.json")
    assert run["points"]==len(points)==len(plan)
    assert run["requests"]==len(attempts)
    actual={}
    for row in rows(root/"GRADES.jsonl"):
        for use,*key in row["uses"]:
            if use=="probe":
                actual[row["query_id"],*key]=row["correct"]
    review=[]
    for expected,point in zip(plan,points,strict=True):
        assert {key:point[key] for key in expected}==expected
        q,t=point["query_id"],point["step"]
        selected=[r for r in attempts if (r["query_id"],r["step"])==(q,t)]
        slot={**expected,"context_remaining":point.get("remaining_context"),"attempts":[]}
        if point["status"]=="待调用":
            wire=point["request"]
            assert wire["messages"][-1]=={"role":"user","content":ASK}
            assert {k:wire[k] for k in point["sampling"]}==point["sampling"]
            assert [r["sample"] for r in selected]==list(range(1,5))
            for raw in selected:
                if raw["status"] not in ("请求失败","前缀不一致"):
                    assert raw["prompt_tokens_verified"] is True
                key=(q,t,raw["sample"])
                assert (raw["status"]=="作答")==(key in actual)
                slot["attempts"].append({"sample":raw["sample"],"status":raw["status"],
                    "prompt_tokens_verified":raw.get("prompt_tokens_verified"),
                    "finish_reason":raw.get("finish_reason"),"correct":actual.get(key,False)})
            slot["correct"]=sum(r["correct"] for r in slot["attempts"])
            slot["denominator"]=4
        else:
            assert not selected
            slot["skipped"]=point["status"]
        review.append(slot)
    jsonl(probe/"SCORES.jsonl",review)
    points_out={r["query_id"]:{} for r in review}
    for row in review:
        if row.get("denominator")==4:
            points_out[row["query_id"]].update({key:row["correct"] for key in row["roles"]})
    with_belief=[r["信念点"] for r in points_out.values() if "信念点" in r]
    paired=[r for r in points_out.values() if {"信念点","信念前一步"}<=r.keys()]
    statuses=Counter(r["status"] for r in attempts)
    summary={"points":len(points),"eligible":run["eligible_points"],"requests":len(attempts),
             "skip_reasons":dict(Counter(r["skipped"] for r in review if "skipped" in r)),
             "statuses":dict(statuses),"full_answer_correct":sum(actual.values()),
             "belief_ge3":[sum(x>=3 for x in with_belief),len(with_belief)],
             "paired":[len(paired),sum(r["信念前一步"] for r in paired),sum(r["信念点"] for r in paired),4*len(paired)],
             "tool_calls_unexecuted":sum(r.get("reason")=="工具调用" for r in attempts),
             "length_truncation":sum(r.get("reason")=="长度截断" for r in attempts),
             "prompt_tokens_verified":sum(r.get("prompt_tokens_verified",False) for r in attempts)}
    put_json(probe/"STATUS.json",summary)
    print(summary)


if __name__=="__main__":
    main(Path.cwd())
