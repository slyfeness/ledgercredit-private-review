"""Use the completed baseline's step-zero validation on the same initial model."""
import json
import os
from pathlib import Path
import time
from credit_facts import lines,save

ROOT=Path(__file__).resolve().parent

def copy_validation(run,config):
    base=Path(os.environ["GRPO_COMPARE_RUN"])
    finish=Path(os.environ.get("GRPO_CONTINUATION",base))
    if (finish/"TRAIN_DONE").read_text().strip()!="100" or not (finish/"END_UTC").is_file():
        raise ValueError("Baseline training and service teardown receipts are required")
    import yaml
    cfg=yaml.safe_load((base/"RESOLVED_CONFIG.yaml").read_text())
    if cfg["actor_rollout_ref"]["model"]["path"]!=config.actor_rollout_ref.model.path:
        raise ValueError("Initial model differs from recorded GRPO validation")
    locked=Path(cfg["data"]["val_files"]).resolve(strict=True)
    current=Path(config.data.val_files).resolve(strict=True)
    if locked!=current:
        raise ValueError("Validation Parquet differs from recorded GRPO validation")
    val=[r for r in lines(base/"validation.jsonl") if r["step"]==0]
    group=[r for r in lines(base/"groups.jsonl") if r["step"]==0 and r["validation"]]
    if len(val)!=1 or len(group)!=1 or len(group[0]["groups"])!=100 or "pass2" not in val[0]:
        raise ValueError("Invalid baseline step-zero validation")
    observations={}
    for name in ("monitor.jsonl","validation_observations.jsonl"):
        with (base/name).open() as stream:
            entries=[line for line in stream if line.strip() and json.loads(line)["step"]==0]
        if len(entries)!=1:
            raise ValueError(("Expected exactly one baseline step-zero row",name,len(entries)))
        observations[name]=entries[0]
    source=str(base/"validation.jsonl")
    copied=dict(val[0],copied_from=source)
    with (run/"validation.jsonl").open("x") as f:
        f.write(json.dumps(copied,ensure_ascii=False)+"\n")
    with (run/"groups.jsonl").open("x") as f:
        f.write(json.dumps(dict(group[0],copied_from=str(base/"groups.jsonl")),ensure_ascii=False)+"\n")
    for name,line in observations.items():
        with (run/name).open("x") as f:
            f.write(line)
    init=dict(attempt=str(run),validation_seconds=val[0]["seconds"],validation_executed=False,planned_validation_runs=5,
              baseline_validation=source,baseline_monitor_sources={name:str(base/name) for name in observations},
              started_utc=time.strftime("%FT%TZ",time.gmtime()),
              step=0,index_memory=config.actor_rollout_ref.rollout.gpu_memory_utilization,rule=os.environ["CREDIT_RULE"])
    save(run/"INIT.json",init)
    save(run/"STARTED.json",init)
    save(ROOT/"STARTED.json",init)

def record_optimizer_entry(optimizer,args,kwargs):
    """Write the retry boundary before the first optimizer mutation on any actor rank."""
    marker=Path(os.environ["GO2_CASE"])/"UPDATE_STARTED"
    try:
        with marker.open("x") as stream:
            stream.write(time.strftime("%FT%TZ\n",time.gmtime()))
    except FileExistsError:
        pass
