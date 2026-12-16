"""Read existing rollout receipts and replay the frozen projection on captured actions."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import importlib.util
import json
import os
import re
import sys

from go2_thinking_boundary import action_after_thinking

root=Path(os.environ["j"])
workspace=root.parent
gi=root/"work/verl-agent"
projection=gi/"agent_system/environments/env_package/search/projection.py"
spec=importlib.util.spec_from_file_location("audit_search_projection",projection)
native=importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)

def outsplit(text):
    opening=re.search(r"<think>",text,re.I)
    close=re.search(r"</think>",text,re.I)
    if close:
        return text[:close.start()],text[close.end():],"explicit_close"
    if opening:
        return text[opening.end():],"","open_without_close"
    return None,text,"unmarked"

def chosen_position(text):
    trimmed=native._postprocess_action(text)
    for kind in ("search","answer"):
        match=re.search(rf"<{kind}>.*?</{kind}>",trimmed,re.I|re.S)
        if match:
            return match.start()
    return None

fixture=workspace/"wiring227951/private/GiGPO-2"
fixture_rows=[]
for path in sorted(fixture.glob("trajectory-*.json")):
    obj=json.loads(path.read_text())
    for row in obj["rows"]:
        fixture_rows.append((path,row))
projection_stats=Counter()
for path,row in fixture_rows:
    text=row["messages"][1]["content"]
    reasoning,post,boundary=outsplit(text)
    _, observed=native.search_projection([text])
    _, outside=native.search_projection([post])
    valid=int(observed[0])
    projection_stats["rows"]+=1
    projection_stats["valid"]+=valid
    projection_stats["logged_valid"]+=int(row["action_valid"])
    revised_action,revised_valid=native.search_projection([action_after_thinking(text)])
    original_action,_=native.search_projection([text])
    projection_stats["guard_valid"]+=int(revised_valid[0])
    projection_stats["guard_changed_extracted_action"]+=int(revised_action!=original_action)
    projection_stats["guard_changed_validity"]+=int(revised_valid[0]!=valid)
    projection_stats["old_valid_without_explicit_close"]+=int(boundary!="explicit_close" and valid)
    projection_stats["unmarked_at_512_native_generated"]+=int(boundary=="unmarked" and sum(row["tensors"]["response_mask"])==512)
    projection_stats["replay_matches_logged"]+=int(valid==int(row["action_valid"]))
    projection_stats[boundary]+=1
    if reasoning is not None:
        projection_stats["thinking_has_action_open_tag"]+=int(bool(re.search(r"<(?:search|answer)>",reasoning,re.I)))
        projection_stats["invalid_becomes_valid_if_thought_omitted"]+=int(not valid and outside[0])
        cut=len(reasoning) if boundary=="explicit_close" else len(text)
        loc=chosen_position(text)
        projection_stats["chosen_start_in_thinking"]+=int(loc is not None and loc<cut)

def measure_case(name,attempt="attempt-1"):
    case=root/"cases"/name/attempt
    raw=case/"train.raw"
    contents=raw.read_text(errors="replace")
    records=[json.loads(line) for line in (case/"rollout-receipts.jsonl").read_text().splitlines()]
    delta=case/"delta-1.json"
    info=dict(case=str(case.relative_to(root)),rollout_receipts=records,
              raw_sha256=sha256(raw.read_bytes()).hexdigest(),
              saved_parser_kwargs=[m.group(0) for m in re.finditer(r"\breasoning_parser=(?:None|'[^']*')",contents)],
              saved_tool_warn_lines=len(re.findall("Generated tool name is unavailable",contents)),
              raw_think_markers=len(re.findall(r"</?think>",contents)),
              complete_parser_input_linkage=False)
    if delta.exists():
        packet=json.loads(delta.read_text())
        info.update(named=packet["named"], unknown=packet["unknown"])
    return info

# Inspect only the specified variable in our workers on our existing allocation.
# No complete environment or command lines are emitted.
def runtime_env_samples():
    found=[]
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            if proc.stat().st_uid != os.getuid():
                continue
            args=(proc/"cmdline").read_bytes()
            if b"ray::WorkerDict" not in args and b"verl.trainer.main_ppo" not in args and b"ray::TaskRunner" not in args:
                continue
            env=(proc/"environ").read_bytes().split(b"\0")
            value=next((item.split(b"=",1)[1].decode(errors="replace") for item in env if item.startswith(b"CUDA_LAUNCH_BLOCKING=")), None)
            if not any(item in env for item in (b"SLURM_JOB_ID=227951",b"SLURM_JOBID=227951")):
                continue
            step=next((item.split(b"=",1)[1].decode(errors="replace") for item in env if item.startswith(b"SLURM_STEP_ID=")),None)
            found.append({"pid":int(proc.name),"step":step,"CUDA_LAUNCH_BLOCKING":value})
        except (PermissionError,FileNotFoundError,ProcessLookupError):
            continue
    return found

obj={"GiGPO_default_4B":measure_case("GiGPO-4B"),
     "GiGPO_WIRING_DUMP_V1_replay":{"path":str(fixture.relative_to(workspace)),"metrics":dict(projection_stats)},
     "CW_default_4B":measure_case("CW-GRPO-base-4B"),
     "CW_default_9B":measure_case("CW-GRPO-base-9B"),
     "CUDA_LAUNCH_BLOCKING_snapshot":runtime_env_samples()}
print(json.dumps(obj,ensure_ascii=False,indent=2))
