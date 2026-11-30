"""Verify the Q0 stop receipt without issuing any new model requests."""
from pathlib import Path
import json,sys

from v13_input import inputs, prompts_from,read
from v13_q0 import WIRE
from v13_rules import write

control,work=map(Path,sys.argv[1:])
old,fresh,meta=inputs(control,work)
prompt=prompts_from(control)["Q0"]
gate=read(work/"TRUNCATION_STOP.json")
run=read(work/"Q0_RECEIPT.json")
assert run["status"]=="truncation_gate" and gate["phase"]=="Q0"
assert gate["truncated"]*50>gate["completed"]
assert all(run["attempt_counts"][f"Q{i}"]["completed"]==0 for i in range(1,6))
assert not (work/"submit-chains.log").exists() and not (work/"results").exists()
files=list((work/"attempts").glob("*__rep1/Q0/Q0.try*.1.json"))
assert len(files)==run["requests"]==gate["completed"]
missing=[]
truncated=[]
passed=retries=tin=tout=0
for case in old+fresh:
    q=case["query_id"]
    tid=case["trajectory_id"]
    case_files=sorted((work/"attempts"/tid/"Q0").glob("Q0.try*.1.json"))
    final=work/"q0_results"/f"{q}.json"
    if final.is_file():
        passed+=read(final)["passed"]
    else:
        missing.append(tid)
    retries+=max(0,len(case_files)-1)
    for f in case_files:
        r=read(f)
        msg=r["request"]["messages"]
        assert msg[0]["content"]==prompt
        assert json.loads(msg[1]["content"])=={"题目原文":meta[q]["question"]}
        assert all(r["request"][k]==WIRE[k] for k in ("model","reasoning_effort","temperature","seed","max_tokens"))
        if r["finish_reason"]=="length":
            truncated.append({"trajectory_id":tid,"output_tokens":r["output_tokens"],
                              "elapsed_seconds":r["elapsed_seconds"]})
        usage=json.loads(r["raw_response"])["usage"]
        tin+=usage["prompt_tokens"]
        tout+=usage["completion_tokens"]
assert len(truncated)==gate["truncated"] and passed==run["validated"]
result={"gate":gate,"passed":passed,"unjudged":44-passed,"unresolved":missing,"truncated":truncated,
        "retries":retries,"chain_runs":0,"requests":len(files),"input_tokens":tin,"output_tokens":tout,
        "seconds":run["seconds"],"prefix_cache":run["prefix_cache"]}
write(work/"STOP_VERIFIED.json",result)
print(json.dumps(result),flush=True)
