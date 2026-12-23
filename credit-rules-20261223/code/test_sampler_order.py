"""Run the production verl dataset, sampler, and DataLoader without GPUs."""
from itertools import islice
import json
import os
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory

import ray

from omegaconf import OmegaConf
from verl.trainer.main_ppo import create_rl_dataset, create_rl_sampler
from verl.trainer.ppo.ray_trainer import RayPPOTrainer
from verl.utils import hf_processor, hf_tokenizer
from verl.utils.dataset.rl_dataset import collate_fn

ROOT=Path(os.environ["W"])
BASE=Path(os.environ["BASE_RUN"])
STEPS=26

def create_datasets(cfg):
    model=cfg.actor_rollout_ref.model.path
    trust=cfg.data.get("trust_remote_code",False)
    tokenizer=hf_tokenizer(model,trust_remote_code=trust)
    processor=hf_processor(model,trust_remote_code=trust,use_fast=True)
    train=create_rl_dataset(cfg.data.train_files,cfg.data,tokenizer,processor,is_train=True,
                            max_samples=cfg.data.get("train_max_samples",-1))
    val=create_rl_dataset(cfg.data.val_files,cfg.data,tokenizer,processor,is_train=False,
                          max_samples=cfg.data.get("val_max_samples",-1))
    if cfg.data.get("tool_config_path") and (not train.tool_schemas or not val.tool_schemas):
        raise ValueError("Dataset entered tool-schema fallback instead of the production prompt path")
    return train,val,tokenizer,processor

def sample(cfg,datasets):
    train,val,tokenizer,processor=datasets
    sampler=create_rl_sampler(cfg.data,train)
    receiver=SimpleNamespace(config=cfg,tokenizer=tokenizer,processor=processor)
    RayPPOTrainer._create_dataloader(receiver,train,val,collate_fn,sampler)
    actual=[[str(row["index"]) for row in batch["extra_info"]]
            for batch in islice(receiver.train_dataloader,STEPS)]
    assert len(actual)==STEPS and all(len(set(ids))==len(ids)==16 for ids in actual)
    return actual,dict(total_train_questions=len(train),dataloader_workers=cfg.data.dataloader_num_workers,
                       device="cpu",balance_batch=cfg.trainer.balance_batch,sampler=type(sampler).__name__)

def main():
    # In production Ray is initialized before dataset construction. Use a short node-local
    # socket path and CPU-only resources here, keeping the data and loader settings identical.
    with TemporaryDirectory(prefix="wr-ray-",dir="/tmp") as scratch:
        ray.init(_temp_dir=scratch,num_cpus=6,num_gpus=0,include_dashboard=False,
                 object_store_memory=128*1024*1024)
        try:
            prepared=OmegaConf.load(ROOT/"tmp/config/RESOLVED_CONFIG.yaml")
            original=OmegaConf.load(BASE/"RESOLVED_CONFIG.yaml")
            pending=OmegaConf.to_container(prepared.data,resolve=True)
            recorded=OmegaConf.to_container(original.data,resolve=True)
            for key in ("train_files","val_files","tool_config_path"):
                p,b=Path(pending.pop(key)),Path(recorded.pop(key))
                if key=="tool_config_path":
                    assert p.read_bytes()==b.read_bytes(),key
                else:
                    assert p.resolve(strict=True)==b.resolve(strict=True),key
            assert pending==recorded
            datasets=create_datasets(prepared)
            actual,details=sample(prepared,datasets)
            baseline,basis=sample(original,datasets)
        finally:
            ray.shutdown()
    recorded={}
    with (BASE/"groups.jsonl").open() as stream:
        for line in stream:
            row=json.loads(line)
            if 1<=row["step"]<=STEPS and not row["validation"]:
                assert row["step"] not in recorded
                recorded[row["step"]]=[g["qid"] for g in row["groups"]]
    assert set(recorded)==set(range(1,STEPS+1))
    steps=[]
    for step,(live,reference) in enumerate(zip(actual,baseline,strict=True),1):
        logged=recorded[step]
        steps.append(dict(step=step,prepared_sampler=live,baseline_sampler=reference,recorded_groups=logged,
                          exact_sampler_order=live==reference,recorded_group_membership=set(live)==set(logged),
                          exact_order_after_balance=live==logged))
    result=dict(prepared_config=details,baseline_config=basis,
                matching_sample_order=sum(r["exact_sampler_order"] for r in steps),
                matching_recorded_group_membership=sum(r["recorded_group_membership"] for r in steps),
                matching_recorded_group_order=sum(r["exact_order_after_balance"] for r in steps),steps=steps)
    (ROOT/"SAMPLER_ORDER_CPU.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    assert result["matching_sample_order"]==result["matching_recorded_group_membership"]==STEPS
    print("Sampler order verified",len(steps),"recorded membership",result["matching_recorded_group_membership"],
          "post-balance exact order",result["matching_recorded_group_order"],flush=True)

if __name__=="__main__":
    main()
