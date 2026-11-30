"""Run Q0 once per question and save each independent attempt."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import monotonic
import sys

from chain_extractor_v2 import judge
from v113_runner import WIRE as OLD_WIRE, endpoints, checked, atomic, dump
from v113_cache import prefix_snapshot, prefix_delta
from v13_input import inputs,prompts_from
from v13_rules import TruncationGuard, StopRequested, validate_q0, write

WIRE={**OLD_WIRE,"reasoning_effort":"high"}


def main(control,work):
    prompts=prompts_from(control)
    old,fresh,meta=inputs(control,work)
    urls=endpoints(work)
    first=prefix_snapshot(urls)
    start=monotonic()
    guard=TruncationGuard(work,judge)

    def one(i,case):
        q=case["query_id"]
        folder=work/"attempts"/case["trajectory_id"]/"Q0"
        result=checked(folder,"Q0",prompts["Q0"],{"题目原文":meta[q]["question"]},
                       {**WIRE,"url":urls[i%4]},validate_q0,guard)
        write(work/"q0_results"/(q+".json"),result)
        return q,result

    results={}
    with ThreadPoolExecutor(max_workers=44) as pool:
        futures=[pool.submit(one,i,case) for i,case in enumerate(old+fresh)]
        for f in as_completed(futures):
            try:
                q,value=f.result()
            except StopRequested:
                continue
            results[q]=value
    new_q0={c["query_id"]:results.get(c["query_id"]) for c in fresh}
    write(work/"CONDITIONS_v13_new.json",new_q0)
    lines=["# Q0 与手写条件清单并排记录",""]
    for case in old:
        q=case["query_id"]
        lines += [f"## {q}","","| 手写 | Q0 |","|---|---|"]
        left=[f'{c["id"]} {c["text"]}' for c in case["conditions"]]+["所问类型 "+meta[q]["answer_type"]]
        parsed=(results.get(q) or {}).get("parsed")
        right=[f'{c["id"]} {c["text"]}' for c in parsed["conditions"]]+["所问类型 "+parsed["answer_type"]] if parsed else ["未判"]
        from itertools import zip_longest
        lines.extend(f"| {x.replace('|', '&#124;').replace(chr(10),'<br>')} | {y.replace('|', '&#124;').replace(chr(10),'<br>')} |"
                     for x,y in zip_longest(left,right,fillvalue=""))
        lines.append("")
    atomic(work/"Q0_COMPARE_14.md","\n".join(lines))
    last=prefix_snapshot(urls)
    status="truncation_gate" if guard.triggered else "completed"
    run={"status":status,"validated":sum(r["passed"] for r in results.values()),"completed":len(results),
         "requests":guard.stats["Q0"]["completed"],"seconds":round(monotonic()-start,2),
         "attempt_counts":guard.stats,"prefix_before":first,"prefix_cache":prefix_delta(first,last),
         "unjudged_new":[q for q,r in new_q0.items() if not r or not r["passed"]]}
    write(work/"Q0_RECEIPT.json",run)
    print(dump(run),flush=True)


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
