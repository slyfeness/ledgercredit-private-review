"""Capture the microbatch location when the existing backward call OOMs."""
import torch

from go2_measure import jappend


def record(model_inputs, actor):
    batch_ids=model_inputs.get("go2_batch_row")
    prompt_width=model_inputs["input_ids"].shape[-1]-model_inputs["responses"].shape[-1]
    attention=model_inputs["attention_mask"]
    generated=model_inputs["response_mask"].bool()
    rows=[]
    for index, keep in enumerate(attention):
        effective=int(keep.sum())
        prompt=int(keep[:prompt_width].sum())
        sampled=int(generated[index].sum())
        rows.append(dict(batch_row=int(batch_ids[index]) if batch_ids is not None else None,
                         effective_tokens=effective,prompt_tokens=prompt,response_tokens=sampled,
                         tool_and_boundary_tokens=effective-prompt-sampled,
                         dense_width=keep.numel(),bf16_vocab_matrix_estimate_gib=effective*248320*2/2**30))
    jappend("CW_BACKWARD_OOM.jsonl",dict(rank=torch.distributed.get_rank(), rows=rows))
