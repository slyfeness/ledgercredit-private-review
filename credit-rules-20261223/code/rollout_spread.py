"""Spread only the synchronous training rollouts across TP1 workers."""
from collections import Counter
import json
import os
from pathlib import Path

import torch


def prompt_keys(prompts):
    return [tuple((m["role"], m["content"]) for m in prompt) for prompt in prompts]


def check_prefixes(expected, returned):
    if len(returned) != len(expected):
        raise ValueError("Rollout row count changed")
    for i, (key, row) in enumerate(zip(expected, returned, strict=True)):
        messages = row["messages"]
        if not key or len(messages) < len(key):
            raise ValueError(f"Missing prompt at row {i}")
        for j, (role, content) in enumerate(key):
            if messages[j]["role"] != role or messages[j]["content"] != content:
                raise ValueError(f"Rollout prompt mismatch at row {i}, message {j}")


def generate_spread(workers, repeated, step):
    n, k = len(repeated), workers.world_size
    if not n or k <= 0 or n % k:
        raise ValueError(f"Cannot spread {n} rows over {k} workers")
    expected = prompt_keys(repeated.non_tensor_batch["raw_prompt"])
    order = torch.arange(n).reshape(-1, k).T.reshape(-1)
    # Keep the caller's tensors and metadata in their original order.
    dispatched = repeated.select_idxs(order)
    ranks = []
    keys = prompt_keys(dispatched.non_tensor_batch["raw_prompt"])
    for rank in range(k):
        counts = Counter(keys[rank * (n // k):(rank + 1) * (n // k)])
        ranks.append(dict(rank=rank, questions=len(counts), per_question=list(counts.values())))
    result = workers.generate_sequences(dispatched)
    if len(result) != n:
        raise ValueError(f"Rollout returned {len(result)} rows instead of {n}")
    # Request IDs are minted on the workers. Derive the expected inverse independently
    # to catch mistakes even when adjacent repetitions carry identical prompts.
    collected = result.non_tensor_batch["request_id"].tolist()
    result.reorder(torch.argsort(order))
    check_prefixes(expected, result.non_tensor_batch["messages"])
    for i, rid in enumerate(result.non_tensor_batch["request_id"]):
        if rid != collected[(i % k) * (n // k) + i // k]:
            raise ValueError(f"Wrong inverse permutation at row {i}")
    with (Path(os.environ["GO2_CASE"]) / "spread.jsonl").open("a") as f:
        f.write(json.dumps(dict(step=step, rows=n, ranks=ranks, verified_rows=n)) + "\n")
    return result

