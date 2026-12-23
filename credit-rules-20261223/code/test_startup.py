"""Verify startup metadata and the first successful optimizer call on CPU."""
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace as NS

import torch
import yaml
import credit_startup
from credit_startup import copy_validation, record_optimizer_entry
from verl.workers.actor import dp_actor

root=Path(os.environ["W"])
base=Path(os.environ["BASE_RUN"])
assert Path(dp_actor.__file__).resolve()==root/"verl/workers/actor/dp_actor.py"
cfg=yaml.safe_load((base/"RESOLVED_CONFIG.yaml").read_text())
with tempfile.TemporaryDirectory(dir=root/"tmp") as directory:
    test=Path(directory)
    fake=test/"baseline"
    fake.mkdir()
    for name in ("RESOLVED_CONFIG.yaml","validation.jsonl","groups.jsonl","monitor.jsonl","validation_observations.jsonl"):
        (fake/name).symlink_to(base/name)
    (fake/"TRAIN_DONE").write_text("100\n")
    (fake/"END_UTC").write_text("fixture only\n")
    new=test/"credit"
    new.mkdir()
    os.environ.update(GRPO_COMPARE_RUN=str(fake),CREDIT_RULE="winrate",GO2_CASE=str(new))
    credit_startup.ROOT=test
    os.chdir(new)
    copy_validation(new,NS(data=NS(val_files=str(root/"val.parquet")),actor_rollout_ref=NS(
        model=NS(path=cfg["actor_rollout_ref"]["model"]["path"]),rollout=NS(gpu_memory_utilization=.60))))
    assert json.loads((new/"validation.jsonl").read_text())["step"]==0
    assert not json.loads((new/"STARTED.json").read_text())["validation_executed"]
    assert (test/"STARTED.json").read_bytes()==(new/"STARTED.json").read_bytes()
    for name in ("monitor.jsonl","validation_observations.jsonl"):
        assert (new/name).read_text()=="".join(line for line in (base/name).read_text().splitlines(keepends=True) if json.loads(line)["step"]==0)
    marker=new/"UPDATE_STARTED"
    param=torch.nn.Parameter(torch.tensor(1.))
    opt=torch.optim.SGD([param],lr=.1)
    opt.register_step_pre_hook(record_optimizer_entry)
    param.square().backward()
    assert not marker.exists()
    opt.step()
    assert marker.stat().st_size>0 and param.item()<1.
    os.chdir(root)
print("Startup CPU fixture passed: step-zero provenance and real optimizer pre-hook")
