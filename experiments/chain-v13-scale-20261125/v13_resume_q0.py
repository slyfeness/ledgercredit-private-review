"""Reuse the 43 accepted Q0s and replace only the comparison-only Q0 for 183."""
from itertools import zip_longest
from pathlib import Path
from time import monotonic
import json,sys

from chain_extractor_v2 import judge
from v113_runner import atomic,dump,endpoints
from v113_cache import prefix_snapshot
from v13_input import inputs,prompts_from,read
from v13_q0 import WIRE
from v13_rules import validate_q0,write


def escape(text):
    return text.replace("|","&#124;").replace("\n","<br>")


def main(control, work):
    original=work.parent
    old,fresh,meta=inputs(control,work)
    prompts=prompts_from(control)
    source=read(original/"STOP_VERIFIED.json")
    assert source["requests"]==44 and source["passed"]==43 and source["unresolved"]==["183__rep1"]
    results={}
    for case in old+fresh:
        q=case["query_id"]
        if q=="183":
            assert case in old
            continue
        stored=read(original/"q0_results"/(q+".json"))
        assert stored["passed"] and not validate_q0(stored["parsed"])
        results[q]={**stored,"reused":True,"fallback_medium":False}
    assert len(results)==43
    frozen_new=read(work/"CONDITIONS_v13_new.json")
    assert set(frozen_new)=={c["query_id"] for c in fresh}
    for q,r in frozen_new.items():
        assert r["passed"] and r["parsed"]==results[q]["parsed"]

    before,=list((original/"attempts"/"183__rep1"/"Q0").glob("Q0.try*.1.json"))
    initial=read(before)
    assert initial["finish_reason"]=="length"
    assert all(initial["request"][k]==WIRE[k] for k in ("model","reasoning_effort","temperature","seed","max_tokens"))
    assert initial["request"]["messages"][0]["content"]==prompts["Q0"]
    payload=json.loads(initial["request"]["messages"][1]["content"])
    assert payload=={"题目原文":meta["183"]["question"]}
    urls=endpoints(work)
    cache_before=prefix_snapshot(urls)
    start=monotonic()
    parsed,error,attempts=judge(work/"attempts"/"183__rep1"/"Q0","Q0.medium",prompts["Q0"],payload,
                              {**WIRE,"reasoning_effort":"medium","url":urls[old.index(next(c for c in old if c["query_id"]=="183"))%4]},
                              max_retries=0)
    lowered,=attempts
    request=lowered["request"]
    assert request=={**initial["request"],"reasoning_effort":"medium"}
    length=lowered["finish_reason"]=="length"
    errors=["medium_output_truncated"] if length else [error] if error else validate_q0(parsed)
    results["183"]={"passed":not errors,"parsed":None if errors else parsed,"fallback_medium":True,
                    "attempts":[{"attempt":1,"fallback_medium":False,"errors":["output_truncated"],"receipt":initial},
                                {"attempt":1,"fallback_medium":True,"errors":errors,"receipt":lowered}]}
    write(work/"Q0_CALLS.json",results)

    lines=["# Q0 与手写条件清单并排记录",""]
    for case in old:
        q=case["query_id"]
        fallback="（medium 补跑）" if q=="183" else ""
        lines += [f"## {q}","","| 手写 | Q0"+fallback+" |","|---|---|"]
        left=[f'{c["id"]} {c["text"]}' for c in case["conditions"]]+["所问类型 "+meta[q]["answer_type"]]
        parsed=results[q]["parsed"]
        right=[f'{c["id"]} {c["text"]}' for c in parsed["conditions"]]+["所问类型 "+parsed["answer_type"]] if parsed else ["未判"]
        lines.extend(f"| {escape(x)} | {escape(y)} |" for x,y in zip_longest(left,right,fillvalue=""))
        lines.append("")
    atomic(work/"Q0_COMPARE_14.md","\n".join(lines))
    r={"status":"completed","reused":43,"fallback_qid":"183","fallback_passed":not errors,
       "fallback_truncated":length,"validated":sum(v["passed"] for v in results.values()),
       "requests":sum(len(v["attempts"]) for v in results.values()),
       "seconds":round(monotonic()-start,2),"initial_seconds":source["seconds"],
       "prefix_before":cache_before,"initial_prefix_cache":source["prefix_cache"],
       "unjudged_new":[]}
    write(work/"Q0_RECEIPT.json",r)
    print(dump(r),flush=True)


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
