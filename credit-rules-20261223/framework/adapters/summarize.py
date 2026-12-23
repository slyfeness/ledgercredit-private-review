"""Summarize only measurements that reached their actual collection hooks."""
import csv
import json
import re
from pathlib import Path
import sys

root=Path(sys.argv[1])
case_names=("CW-GRPO-base-4B","CW-GRPO-base-9B","GiGPO-4B","GiGPO-9B",
            "WIRE-GRPO-4B","WIRE-CW-GRPO-4B")

def read_json(path):
    return json.loads(path.read_text()) if path.exists() else None

def lines(path):
    return [json.loads(row) for row in path.read_text().splitlines()] if path.exists() else []

def sampling(row):
    result=dict(row)
    calls=row["call_count"]
    episodes=row["trajectories"]
    result.update(capped_fraction=row["cap_count"]/calls if calls else None,
                  valid_fraction=row["valid_action_count"]/calls if calls else None,
                  nonzero_fraction=row["nonzero_rewards"]/episodes if episodes else None,
                  matched_fraction=row["matched_ids"]/row["total_ids"] if row["total_ids"] else None)
    return result

def judge_stats(path):
    if not path.exists():
        return None
    result={"rounds":0,"requests":0,"request_failures":0,"parser_failures":0,"fallback_zero":0}
    for row in lines(path):
        result["rounds"]+=1
        result["requests"]+=len(row["attempts"])
        result["request_failures"]+=sum("request_exception_type" in a for a in row["attempts"])
        result["fallback_zero"]+=row["fallback_zero"]
        result["parser_failures"]+=sum(not ok for ok in row["parse_success"])
    return result

def peak(path):
    values={}
    if path.exists():
        for row in csv.reader(path.read_text(errors="replace").splitlines()):
            if len(row)==3:
                _,device,used=row
                values[device.strip()]=max(values.get(device.strip(),0),int(used))
    return values

def sync_stats(attempt, rows):
    result={}
    for file in sorted(attempt.glob("sync-*.jsonl")):
        for reading in lines(file):
            end=reading["epoch"]
            for index, row in enumerate(rows):
                if end<=row["epoch"]:
                    key=f'step_{row["step"]}_{reading["phase"]}'
                    by_rank=result.setdefault(key,{})
                    rank=str(reading["rank"])
                    by_rank[rank]=by_rank.get(rank,0)+reading["seconds"]
                    break
    return {key:{"per_rank_seconds":value,"max_rank_seconds":max(value.values())}
            for key,value in result.items()}

def evidence(path):
    raw=path/"train.raw"
    if not raw.exists():
        return []
    keep=[]
    text=raw.read_text(errors="replace")
    for line in text.splitlines():
        glyphs=re.sub(r"\x1b\[[0-9;]*m","",line)
        if "Golden answers:" in glyphs or "Solution string:" in glyphs or "policy prompt" in glyphs:
            continue
        if re.search(r"(?:\b(?:ModuleNotFoundError|ImportError|OSError|RuntimeError|AssertionError|ValueError|"
                     r"AttributeError|TypeError|FloatingPointError|KeyError):|CUDA out of memory|"
                     r"step:[0-9]+|killed by|Error executing job)",glyphs):
            if "step:" not in glyphs[:850] and len(glyphs)>1000:
                continue
            keep.append(glyphs[:2000])
    return list(dict.fromkeys(keep))[-28:]

overall={}
for name in case_names:
    cases=[]
    for attempt in sorted((root/"cases"/name).glob("attempt-*")):
        detail=read_json(attempt/"STATUS.json")
        if not detail:
            continue
        rows=lines(attempt/"metrics.jsonl")
        cases.append({**detail,"attempt":attempt.name,"metrics":[sampling(row) for row in rows],
                      "rollout_receipts":lines(attempt/"rollout-receipts.jsonl"),
                      "peak_mib":peak(attempt/"gpu.csv"),"sync":sync_stats(attempt,rows),
                      "judge":judge_stats(attempt/"judge-events.jsonl"),"log_extract":evidence(attempt)})
    overall[name]=cases
print(json.dumps(overall,ensure_ascii=False,indent=2))
