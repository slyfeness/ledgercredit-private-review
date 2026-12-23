"""Small hooks used by FAST_FINAL to export real batches and route a test provider."""
import json
import os
from pathlib import Path
import time

import numpy as np
import torch


def set_judge_step(step):
    os.environ["GO2_WIRE_JUDGE_STEP"] = str(step)


def eg_placeholder(batch, scores):
    """Generate only synthetic support. Outcome comes from the local Appendix F judge."""
    annotations = []
    for idx, uid in enumerate(batch.non_tensor_batch["uid"]):
        mask = batch.batch["response_mask"][idx].bool()
        starts = mask & ~torch.cat([mask.new_zeros(1), mask[:-1]])
        turns = int(starts.sum())
        audit = batch.non_tensor_batch["sampled_rollout_audit"][idx]
        first_tool = next(iter(audit["tool_segments"]), None)
        support = None
        if first_tool is not None:
            support = next((n for n, turn in enumerate(audit["rounds"],1)
                        if turn["offset"] >= first_tool["end"]), None)
        annotations.append({"qid": uid, "K": 2, "turns": turns,
                            "claim_ids": ["PLACEHOLDER_A", "PLACEHOLDER_B"],
                            "provider": "PLACEHOLDER", "first": [support, None],
                            "outcome": float(scores[idx].sum()),
                            "malformed": False})
    batch.non_tensor_batch["eg_annotation"] = np.array(annotations, dtype=object)


def capture_first_batch(batch, config, step, tokenizer):
    mode = os.environ.get("GO2_FAST_EXPORT")
    if mode=="Three9":
        from three_dump import dump
        dump(batch,config,step)
        return
    if mode=="GiB":
        from b_export import record
        record(batch,step)
        return
    if mode and step == 1:
        from wire_hook import capture
        capture(batch, config, mode, tokenizer)


def record_vllm_speculative_metrics(engine):
    accessor = getattr(engine, "get_metrics", None)
    if not accessor:
        return
    metrics = accessor()
    counters = {metric.name:float(metric.value) for metric in metrics
                if "spec_decode" in metric.name and hasattr(metric,"value")}
    if not counters:
        return
    path = Path(os.environ["GO2_CASE"]) / f"mtp-vllm-{torch.distributed.get_rank()}.jsonl"
    with path.open("a") as out:
        out.write(json.dumps({"epoch":time.time(),"counters":counters},allow_nan=False)+"\n")
