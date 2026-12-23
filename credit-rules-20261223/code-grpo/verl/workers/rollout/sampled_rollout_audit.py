"""Sampling-time and training logprob diagnostics for Qwen3.5 text rollout."""
import json
import logging

import torch


def read_sampled_logprobs(output, ids):
    rows = output["meta_info"].get("output_token_logprobs")
    if rows is None or tuple(row[1] for row in rows) != tuple(ids):
        raise ValueError("SGLang sampled logprob IDs differ from output_ids")
    return tuple(float(row[0]) for row in rows)


def logprob_diagnostics(batch):
    if "sampled_inference_log_probs" not in batch.batch.keys():
        return {}
    data = batch.batch
    mask = data["response_mask"].bool()
    sampled = data["sampled_inference_log_probs"]
    training = data["old_log_probs"]
    if sampled.shape != mask.shape or training.shape != mask.shape:
        raise ValueError("Sampled and training logprobs do not align with response mask")
    rows = batch.non_tensor_batch["sampled_rollout_audit"].tolist()
    rounds = [turn for row in rows for turn in row["rounds"]]
    tools = [chunk for row in rows for chunk in row["tool_segments"]]
    tokens = sum(turn["sampled"] for turn in rounds)
    matched = sum(turn["matched"] for turn in rounds)
    if tokens != matched or tokens != int(mask.sum()):
        raise ValueError("Training mask and sampled token ID audit totals disagree")
    result = {
        "sample_audit/rounds": len(rounds), "sample_audit/sampled_tokens": tokens,
        "sample_audit/matched_tokens": matched,
        "sample_audit/tool_tokens_rendered": sum(chunk["rendered"] for chunk in tools),
        "sample_audit/tool_tokens_retained": sum(chunk["retained"] for chunk in tools),
    }
    if tokens:
        gaps = (sampled[mask].double() - training[mask].double()).abs()
        if not gaps.isfinite().all():
            raise ValueError("Non-finite sampled/training logprob discrepancy")
        result.update({
            "sample_audit/id_match_rate": matched / tokens,
            "sample_audit/abs_logprob_diff_mean": gaps.mean().item(),
            "sample_audit/abs_logprob_diff_p95": gaps.quantile(0.95).item(),
            "sample_audit/abs_logprob_diff_max": gaps.max().item(),
        })
    logging.getLogger(__name__).warning(
        "QWEN35_SAMPLED_ROLLOUT_AUDIT %s",
        json.dumps({"metrics": result, "requests": rows}, separators=(",", ":")),
    )
    return result
