import json
import math
import collections

import torch
import os
import sys
from pathlib import Path

sys.path.insert(0, os.environ["OUTCOME"])
from answer_extract import candidate_answer

root = Path(os.environ["GO2_CASE"]).parent / "trace"

def receive(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()] if path.exists() else []

def receipt(uid):
    mark = root / uid
    intervals = receive(mark.with_suffix(".jsonl"))
    checks = [c for t in receive(mark.with_suffix(".checks")) for c in t["checks"] if c["success"]]
    timing = json.loads(mark.with_suffix(".time").read_bytes())
    missing = sum(not c["ok"] for c in checks)
    return {
        "search_wait": sum(t["end"] - t["start"] for t in intervals),
        "executed_seconds": timing[1] - timing[0],
        "received": len(checks),
        "over256": sum(c["tokens"] > 256 for c in checks),
        "max_tool_tokens": max([c["tokens"] for c in checks], default=0),
        "missing_tool_text": missing,
        "tool_errors": sum(ev["metrics"].get("status") != "success"
                           for turn in intervals for ev in turn["events"]),
    }

def check_reward(row, mask, count, decision, penalty):
    value = (0.25 if penalty else 1.0) if decision["label"] else 0.0
    # GRPO sums the entire reward row, then applies the generation mask to advantages.
    assert float(row.sum()) == value and float(row[count - 1]) == value


def check_advantage(data, uids, normalized=True, epsilon=1e-6):
    mask = data['response_mask'].bool()
    rewards = data['token_level_rewards']
    assert mask.shape == rewards.shape
    groups = collections.defaultdict(list)
    for row, uid in enumerate(uids):
        groups[uid].append(row)
    assert len(uids) == mask.shape[0] and all(len(group) == 8 for group in groups.values())
    scores = rewards.double().sum(dim=-1).tolist()
    expected = [0.0] * len(scores)
    for indices in groups.values():
        group = [scores[row] for row in indices]
        mean = math.fsum(group) / len(group)
        sd = math.sqrt(math.fsum((x-mean)**2 for x in group)/(len(group)-1))
        for row in indices:
            expected[row] = (scores[row] - mean) / (sd + epsilon if normalized else 1)
    diagnostics = {}
    for key in ('advantages','returns'):
        tensor = data[key]
        assert tensor.shape == mask.shape
        assert torch.isfinite(tensor).all()
        assert not torch.any(tensor[~mask] != 0), key + ' must vanish outside response_mask'
        max_error = 0.0
        for row, value in enumerate(expected):
            present = tensor[row][mask[row]]
            assert not present.numel() or bool((present == present[0]).all()), (key, row)
            if present.numel():
                max_error = max(max_error, abs(float(present[0]) - value))
                assert math.isclose(float(present[0]), value, rel_tol=1e-5, abs_tol=1e-6), (key,row,float(present[0]),value)
        diagnostics[key+'_max_abs'] = max_error
    return diagnostics
