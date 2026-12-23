"""Write failure-only token coordinates for the existing GiGPO gate."""
import torch

from go2_measure import jappend


def record(batch, tokenizer, step):
    data = batch.batch
    mask = data["response_mask"].bool()
    left = data["rollout_log_probs"]
    right = data["old_log_probs"]
    coords = mask.nonzero()
    delta = (left[mask].double()-right[mask].double()).abs()
    prompt_width = data["input_ids"].shape[-1]-mask.shape[-1]
    picked=[]
    for i in torch.topk(delta,min(delta.numel(),20)).indices.tolist():
        row, offset = coords[i].tolist()
        token = int(data["responses"][row,offset])
        traj = str(batch.non_tensor_batch["traj_uid"][row])
        keep=data["attention_mask"][row]
        position=prompt_width+offset
        picked.append(dict(batch_row=row,trajectory=traj,response_offset=offset,region="response",
                           model_input_position=position,effective_position=int(keep[:position].sum()),
                           prompt_tokens=int(keep[:prompt_width].sum()),token_id=token,
                           token_text=tokenizer.decode([token],skip_special_tokens=False),
                           sampled_logprob=float(left[row,offset]),old_logprob=float(right[row,offset]),
                           delta=float(delta[i])))
    jappend("GI_NUMERIC_FAILURE.jsonl",dict(step=int(step),targets=int(delta.numel()),
            count_over_p95_threshold=int((delta>.15).sum()),top20=picked))
