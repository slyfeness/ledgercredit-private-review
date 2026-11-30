"""Explain reader validation failures from recorded responses without repairing them."""
from collections import Counter
from pathlib import Path

from run_v81 import OLD,HOLD,RUNS,load,rows,put_json


def defects(reply, step, counts):
    if not isinstance(reply,dict) or not isinstance(reply.get("subgoals"),list):
        return ["response_or_subgoals_type"]
    issues=[]
    goals=reply["subgoals"]
    if sorted(g["index"] for g in goals if isinstance(g,dict) and type(g.get("index")) is int)!=list(range(1,counts[step]+1)):
        issues.append("subgoal_count_or_index")
    for g in goals:
        if not isinstance(g,dict):
            issues.append("subgoal_type")
            continue
        match=g.get("same_as")
        if match is not None and (not isinstance(match,dict) or type(match.get("step")) is not int or
              type(match.get("subgoal")) is not int or not 0<match["step"]<step or not 1<=match["subgoal"]<=counts.get(match["step"],0)):
            issues.append("same_as_invalid_or_not_earlier")
        previous=g.get("answered_before")
        if previous is not None and (type(previous) is not int or not 0<=previous<step):
            issues.append("answered_before_invalid_or_not_earlier")
        if not {"index","same_as","needed","answered_before","result","reason"}<=g.keys():
            issues.append("subgoal_fields_missing")
        if g.get("result") not in {"找到","否定","只是猜测","没结果"} or g.get("needed") not in {"需要","不需要"}:
            issues.append("subgoal_enum")
        if not isinstance(g.get("reason"),str) or not g["reason"].strip():
            issues.append("subgoal_reason")
    if type(reply.get("established")) is not bool:
        issues.append("established_type")
    elif reply["established"] and (not isinstance(reply.get("answer"),str) or not reply["answer"].strip()):
        issues.append("established_without_answer")
    elif not reply["established"] and ("answer" not in reply or reply["answer"] is not None):
        issues.append("not_established_with_non_null_or_missing_answer")
    if not isinstance(reply.get("established_reason"),str) or not reply["established_reason"].strip():
        issues.append("established_reason")
    basis=reply.get("basis_steps")
    if not isinstance(basis,list) or any(type(t) is not int or not 0<=t<=step for t in basis) or (reply.get("established") and not basis):
        issues.append("basis_steps")
    return sorted(set(issues)) or ["unclassified_validation"]


def audit(root):
    counts_all=Counter()
    records=[]
    for q in {**OLD,**HOLD}:
        tid=q+"__rep1"
        for var,chain in RUNS.items():
            p=root/"READER"/tid/(var+".jsonl")
            if not p.exists():
                continue
            comp=load(root/"COMPACT"/tid/(chain+".json"))
            counts={s["stage"]:len(s["subgoals"] or []) for s in comp["stages"]}
            for row in rows(p):
                t=row["stage"]
                for attempt in row["attempts"]:
                    if attempt["schema_valid"]:
                        continue
                    errors=[attempt["error"]] if attempt["error"] else defects(attempt["parsed"],t,counts)
                    records.append({"query_id":q,"variant":var,"stage":t,"attempt":attempt["attempt"],
                                    "errors":errors,"finally_unjudged":row["result"] is None})
                    counts_all.update(errors)
    put_json(root/"VALIDATION_AUDIT.json",{"records":records,"counts":counts_all})
    print(dict(counts_all))


if __name__=="__main__":
    audit(Path.cwd())
