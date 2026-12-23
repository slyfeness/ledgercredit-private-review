"""Persist a fixed set of native rollout tensors for the MTP target-score check."""
from pathlib import Path
import os
import torch


def capture(data,step):
    if int(step)!=2:
        return
    required=("input_ids","attention_mask","position_ids","response_mask",
              "responses","sampled_inference_log_probs")
    ids=[84,108,52,112,9,57,26,98]
    prefix=Path(os.environ["GO2_CASE"])
    for i in ids:
        row={field:data[field][i].detach().cpu().contiguous() for field in required}
        target=prefix/f"mtp-example-{i}.pt"
        torch.save(row,target.with_suffix(".tmp"))
        target.with_suffix(".tmp").replace(target)
