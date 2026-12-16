"""Replay the captured CW-only batch through the unmodified manager and estimator."""
import json,os,sys
from pathlib import Path
import numpy as np
import torch
from omegaconf import OmegaConf
from transformers import AutoTokenizer
from wire_hook import capture, observe_judge
from verl.trainer.ppo.ray_trainer import compute_advantage
from verl.trainer.ppo.core_algos import AdvantageEstimator
from verl.workers.reward_manager.cw_grpo import CWGRPORewardManager

out=Path(os.environ["WIRE_ATTEMPT"])
snap=torch.load(out/"cw-private.pt",map_location="cpu",weights_only=False)
batch=snap["data"]
scores=iter(snap["scores"])
config=OmegaConf.load(out/"GPU_CONFIG.json")
assert config.algorithm.adv_estimator=="cw-grpo"
tokenizer=AutoTokenizer.from_pretrained(config.actor_rollout_ref.model.path,local_files_only=True)
def score_cached(**_):
    return next(scores)
manager=CWGRPORewardManager(tokenizer,num_examine=0,compute_score=score_cached,
    max_llm_judge_workers=config.reward_model.reward_kwargs.max_llm_judge_workers)
observe_judge()
result=manager(batch,return_dict=True)
for key,values in result["reward_extra_info"].items():
    a=np.empty(len(values),dtype=object)
    a[:]=values
    batch.non_tensor_batch[key]=a
batch.batch["token_level_scores"]=result["reward_tensor"]
batch.batch["token_level_rewards"]=result["reward_tensor"].clone()
batch=compute_advantage(batch,adv_estimator=AdvantageEstimator.CW_GRPO,gamma=config.algorithm.gamma,
                       lam=config.algorithm.lam,num_repeat=config.actor_rollout_ref.rollout.n,
                       norm_adv_by_std_in_grpo=config.algorithm.get("norm_adv_by_std_in_grpo",True),config=config.algorithm)
capture(batch,config,"CW-offline",tokenizer)
assert next(scores,None) is None
print("CW_OFFLINE_DUMP_COMPLETE",len(batch))
