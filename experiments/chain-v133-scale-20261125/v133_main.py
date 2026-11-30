"""Run paired v13.3 chains without changing the v12.3 extraction pipeline."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from time import monotonic
import re,sys

from chain_extractor_v2 import judge
import v133_pair as pair_runner
from v113_runner import atomic,dump,endpoints
from v113_cache import prefix_snapshot,prefix_delta
from v133_input import load
from v131_q0 import WIRE
from v13_rules import confidence,write

MARKER="（两遍不一致，低置信）"


def mark_chain(text,paired):
    matches=list(re.finditer(r"(?m)^## #([0-9]+)$", text))
    assert [int(m[1]) for m in matches]==[r["step"] for r in paired]
    blocks=[text[:matches[0].start()]] if matches else [text]
    limits=[m.start() for m in matches]+[len(text)]
    for record,start,end in zip(paired,limits[:-1],limits[1:],strict=True):
        block=text[start:end]
        if not record["agree"]:
            lines=block.splitlines(keepends=True)
            candidates=[i for i,line in enumerate(lines) if line.startswith("- 机制：")]
            assert candidates
            pos=candidates[-1]
            line=lines[pos]
            assert line.endswith("\n")
            lines[pos]=line.rstrip("\n")+MARKER+"\n"
            block="".join(lines)
        blocks.append(block)
    return "".join(blocks)


def write_pair(work,tid,a,b):
    paired=confidence(a,b)
    root=work/"results_v133"
    atomic(root/"CONFIDENCE"/tid/"CONFIDENCE.jsonl","".join(dump(row)+"\n" for row in paired))
    a_path=root/"CHAIN"/tid/"a.md"
    atomic(a_path,mark_chain(a_path.read_text(encoding="utf-8"),paired))


def main(control,work,frozen):
    prompts,old,fresh,meta,hashes=load(control,frozen)
    selected=old+fresh
    assert len(selected)==44
    write(work/"PREFLIGHT.json",{"hashes":hashes,"trajectories":len(selected),"q0_requests":0})
    urls=endpoints(work)
    pair_runner.WIRE=WIRE
    cache_before=prefix_snapshot(urls)
    start=monotonic()
    pending, queue=[0]*len(urls),[]
    for case in sorted(selected,key=lambda c:-len(c["steps"])):
        for variant in ("a","b"):
            ix=min(range(len(urls)),key=pending.__getitem__)
            pending[ix]+=len(case["steps"])
            queue.append((case,variant,urls[ix]))
    done={}
    with ThreadPoolExecutor(max_workers=96) as q2_pool, ThreadPoolExecutor(max_workers=len(queue)) as pool:
        jobs={pool.submit(pair_runner.execute,work,c,meta[c["query_id"]],v,url,prompts,judge,q2_pool):
              (c["trajectory_id"],v) for c,v,url in queue}
        for future in as_completed(jobs):
            tid,variant=jobs[future]
            rows=future.result()
            done[(tid,variant)]=rows
            print(tid,variant,len(rows),flush=True)
            if (tid,"a") in done and (tid,"b") in done:
                write_pair(work,tid,done[(tid,"a")],done[(tid,"b")])
    pairs=sum((tid,"b") in done for tid,v in done if v=="a")
    calls=(call for rows in done.values() for row in rows for _,call in pair_runner.calls_of(row))
    new_requests=sum(len(c["attempts"]) for c in calls)
    model_requests=new_requests
    elapsed=round(monotonic()-start,2)
    assert pairs==len(selected)==44
    cache=prefix_delta(cache_before,prefix_snapshot(urls))
    report={"status":"completed","runs":len(done),"pairs":pairs,
            "stages":sum(map(len,done.values())),"model_requests":model_requests,
            "chain_seconds":elapsed,"q0_requests":0,"prefix_cache":cache}
    write(work/"RUN_RECEIPT.json",report)
    print(dump(report),flush=True)


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
