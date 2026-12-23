"""Compare prompt-only logits on one deterministic row per actor rank."""
import json
import os
from pathlib import Path
import time

import torch

from fast_pad_ops import batch_layout, pack_positions, unpad_input

MAX_PROMPT_TOKENS = 1024
MAX_LEFT_PADDING = 32


@torch.no_grad()
def record(actor, data, step):
    rank = torch.distributed.get_rank()
    device = torch.device("cuda", torch.cuda.current_device())
    torch.distributed.barrier()
    start = time.perf_counter()
    batch = data.batch
    prompt_width = batch["input_ids"].shape[-1] - batch["responses"].shape[-1]
    mask = batch["attention_mask"][:1, :prompt_width].to(device)
    valid = mask[0].nonzero().flatten()
    actual = valid.numel()
    if not actual:
        raise ValueError("Prompt comparison requires at least one effective token")
    first = int(valid[0])
    length = min(actual, MAX_PROMPT_TOKENS)
    padding = min(first, MAX_LEFT_PADDING)
    region = slice(first-padding, first+length)
    input_ids = batch["input_ids"][:1, region].to(device)
    mask = mask[:, region]
    position_ids = batch["position_ids"][:1, ..., region].to(device)
    if position_ids.ndim == 3:
        position_ids = position_ids.transpose(0, 1)
    packed_ids, selected, cu_seqlens, *_ = unpad_input(input_ids.unsqueeze(-1), mask)
    packed_positions = pack_positions(position_ids, selected)
    layout = batch_layout(mask, packed_positions, cu_seqlens)
    with torch.autocast("cuda", dtype=getattr(actor, "param_dtype", torch.bfloat16)):
        padded = actor.actor_module(input_ids=input_ids, attention_mask=mask,
                                   position_ids=position_ids, use_cache=False).logits[0, padding:].cpu()
        packed = actor.actor_module(input_ids=packed_ids.T, attention_mask=None,
                                   position_ids=packed_positions, packed_layout=layout,
                                   use_cache=False).logits[0].cpu()
    assert padded.shape == packed.shape
    maximum = 0.0
    for padded_tile, packed_tile in zip(padded.split(32), packed.split(32)):
        maximum = max(maximum, float((packed_tile.float() - padded_tile.float()).abs().max()))
    torch.distributed.barrier()
    measurement = dict(step=step, rank=rank, prompt_tokens=actual, compared_tokens=length,
                       physical_left_padding=first, compared_left_padding=padding,
                       vocabulary=packed.shape[-1], max_abs_logit_delta=maximum,
                       seconds=time.perf_counter()-start)
    path = Path(os.environ["GO2_CASE"]) / f"prompt-logits-rank-{rank}.jsonl"
    with path.open("a") as stream:
        stream.write(json.dumps(measurement, allow_nan=False) + "\n")
