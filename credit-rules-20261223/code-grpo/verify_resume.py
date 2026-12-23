import collections
import json
import re
from pathlib import Path

ROOT=Path.cwd()
original=ROOT/"ckpt-smoke"
repeat=ROOT/"ckpt-smoke-reload"
detail=json.loads((repeat/"RELOAD_DIAG.json").read_bytes())
for step in (original,repeat):
    log=(step/"train.raw").read_text()
    loaded=collections.Counter(re.findall(r"\[Rank ([0-3])\] Loaded (model|optimizer|rng|lr_scheduler) from",log))
    assert all(loaded[(str(i),part)] for i in range(4) for part in ("model","optimizer","rng","lr_scheduler"))
    assert "Setting global step to 1" in log
    assert "Warning: No dataloader state" not in log
    assert all(len((step/f"gpumem-{rank}.jsonl").read_bytes().splitlines())>=4 for rank in range(4))
    assert "update_actor():" not in log
    assert "ModuleNotFoundError" not in log
saved=original/"global_step_1"
complete=json.loads((saved/"RESUME_READY.json").read_bytes())
assert all((saved/n).stat().st_size==length>0 for n,length in complete["bytes"].items())
assert all(r["before_equal"] for r in detail["state"])
assert all(r["before_scheduler_equal"] for r in detail["state"])
assert detail["before_equal"] and detail["tokens"]==1343
from math import isfinite
first=detail["first_grad_norm"][0][0]
second=detail["second_grad_norm"][0][0]
assert isfinite(first) and isfinite(second) and first>0 and second>0
summary=dict(
    weights_restored=True, optimizer_lrs_rng_and_dataloader_loaded=True,
    preupdate_model_outputs_equal=detail["tokens"],
    resume_sampled_weights_and_optimizer_state_equal=True,
    warm_restart_grad_norm=[first,second],
    grad_norm_relative_difference=abs(first-second)/first,
    same_state_postupdate_logprob_difference={"mean":detail["mean_update_delta"],"max":detail["max_update_delta"]},
    observation="Both tests successfully updated, saved or read the checkpoint, and restored forward outputs exactly. Gradient variation on replay is present even when both updates begin after loading the same checkpoint. Exact post-update reproducibility is not used as the resume success condition.",
)
(ROOT/"CHECKPOINT_VERIFIED.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(summary,ensure_ascii=False,indent=2))
