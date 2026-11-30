"""Run fresh frozen v13.1 Q0 requests and record both the comparisons and shared inputs."""
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path
from time import monotonic
import sys

from chain_extractor_v2 import judge
from v113_runner import WIRE,endpoints,atomic,dump
from v113_cache import prefix_snapshot,prefix_delta
from v131_checked import checked
from v131_input import inputs,prompts_from
from v131_rules import validate_q0
from v13_rules import write


def escape(text):
    return text.replace("|","&#124;").replace("\n","<br>")


def main(control,work):
    prompts=prompts_from(control)
    old,fresh,meta=inputs(control,work)
    urls=endpoints(work)
    first=prefix_snapshot(urls)
    assert WIRE["reasoning_effort"]=="medium"
    start=monotonic()

    def execute(pair):
        n,c=pair
        q=c["query_id"]
        folder=work/"attempts"/c["trajectory_id"]/"Q0"
        row=checked(folder,"Q0",prompts["Q0"],{"题目原文":meta[q]["question"]},
                    {**WIRE,"url":urls[n%4]},validate_q0,judge)
        write(work/"q0_results"/(q+".json"),row)
        return q,row

    with ThreadPoolExecutor(max_workers=44) as pool:
        results=dict(pool.map(execute,enumerate(old+fresh)))
    fresh_q0={c["query_id"]:results[c["query_id"]] for c in fresh}
    write(work/"Q0_CALLS.json",results)
    write(work/"CONDITIONS_v131_new.json",fresh_q0)
    lines=["# Q0 与手写条件清单并排记录",""]
    for case in old:
        q=case["query_id"]
        lines += [f"## {q}","","| 手写 | Q0 |","|---|---|"]
        left=[f'{c["id"]} {c["text"]}' for c in case["conditions"]]+["所问类型 "+meta[q]["answer_type"]]
        parsed=results[q]["parsed"]
        right=[f'{c["id"]} {c["text"]}' for c in parsed["conditions"]]+["所问类型 "+parsed["answer_type"]] if parsed else ["未判"]
        lines.extend(f"| {escape(a)} | {escape(b)} |" for a,b in zip_longest(left,right,fillvalue=""))
        lines.append("")
    atomic(work/"Q0_COMPARE_14.md","\n".join(lines))
    stats={"status":"completed","validated":sum(c["passed"] for c in results.values()),
           "requests":sum(len(c["attempts"]) for c in results.values()),
           "seconds":round(monotonic()-start,2),
           "unjudged_new":[q for q,row in fresh_q0.items() if not row["passed"]],
           "prefix_before":first,"prefix_cache":prefix_delta(first,prefix_snapshot(urls))}
    write(work/"Q0_RECEIPT.json",stats)
    print(dump(stats),flush=True)


if __name__=="__main__":
    main(*(Path(a) for a in sys.argv[1:]))
