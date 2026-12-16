"""Exercise the real Hydra and GiGPO observation preprocessing paths (CPU only)."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

from hydra import compose, initialize_config_dir
from transformers import AutoTokenizer

root=Path(os.environ["FIX_ROOT"])/"work"
mode=sys.argv[1]
model=sys.argv[2]
repo=root/("CW-GRPO" if mode=="cw" else "verl-agent")
config_dir=str(repo/"verl/trainer/config")
tokenizer=AutoTokenizer.from_pretrained(model,local_files_only=True)
model_type=__import__("json").loads((Path(model)/"config.json").read_text())["model_type"]
assert model_type=="qwen3_5",model_type
for thinking in (True,False):
    override=f"+data.apply_chat_template_kwargs.enable_thinking={str(thinking).lower()}"
    kwargs={"enable_thinking":thinking}
    raw=[{"role":"user","content":"Find which synthetic counter is greater."}]
    text=tokenizer.apply_chat_template(raw,tokenize=False,add_generation_prompt=True,**kwargs)
    assert ("</think>" not in text) == thinking
    if mode=="cw":
        for method in ("grpo","cw_grpo","eg_grpo"):
            with initialize_config_dir(config_dir=config_dir,version_base=None):
                cfg=compose(config_name="ppo_trainer",overrides=[override,f"algorithm.adv_estimator={method}"])
            assert cfg.actor_rollout_ref.rollout.multi_turn.enable_thinking is thinking
            assert cfg.data.apply_chat_template_kwargs.enable_thinking is thinking
            print(method,thinking,"Hydra dataset and SGLang agree",flush=True)
    else:
        from agent_system.multi_turn_rollout.rollout_loop import TrajectoryCollector
        from omegaconf import OmegaConf
        cfg=OmegaConf.create({"data":{"apply_chat_template_kwargs":kwargs,
                                     "max_prompt_length":128,"truncation":"error"}})
        batch=SimpleNamespace(non_tensor_batch={"raw_prompt":[raw],"data_source":["fixture"]})
        row=TrajectoryCollector(cfg,tokenizer).preprocess_single_sample(0,batch,{"text":[raw[0]["content"]]})
        actual=row["input_ids"][row["attention_mask"].bool()].tolist()
        expected=tokenizer.apply_chat_template(raw,tokenize=True,add_generation_prompt=True,return_dict=False,**kwargs)
        assert actual == expected,(actual,expected)
        print("GiGPO",thinking,len(actual),"native observation preprocessing matches tokenizer",flush=True)
