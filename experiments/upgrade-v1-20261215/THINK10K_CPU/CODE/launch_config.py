"""Compose the exact four launch profiles from the original entrypoint plus THINK10K overrides."""
import argparse
import json
import re
import shlex
import sys
from pathlib import Path

from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf

CONTEXT = 65536
CALL_TOKENS = 10000
COMMON = {"+data.apply_chat_template_kwargs.enable_thinking":"true",
          "actor_rollout_ref.rollout.max_model_len":str(CONTEXT)}
CW = {**COMMON, "data.max_response_length":str(CONTEXT),
      "actor_rollout_ref.rollout.multi_turn.max_assistant_new_tokens":str(CALL_TOKENS)}
GI = {**COMMON, "data.max_response_length":str(CALL_TOKENS),
      "data.max_prompt_length":str(CONTEXT-CALL_TOKENS), "data.truncation":"error",
      "actor_rollout_ref.rollout.enable_chunked_prefill":"true",
      "actor_rollout_ref.rollout.max_num_batched_tokens":str(CONTEXT)}
ENTRIES = {
    "GRPO":("CW-GRPO","examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_grpo.sh"),
    "CW-GRPO":("CW-GRPO","examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_cw-grpo.sh"),
    "EG-GRPO":("CW-GRPO","eg_recipe.sh"),
    "GiGPO":("verl-agent","examples/gigpo_trainer/run_search.sh"),
}
R = "actor_rollout_ref.rollout."
SAMPLING = ("temperature","top_p","top_k","do_sample","ignore_eos","repetition_penalty",
            "presence_penalty","frequency_penalty","val_kwargs")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("entry",choices=ENTRIES)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--model",default="/cpu-fixture/policy")
    p.add_argument("--train",default="/cpu-fixture/train.parquet")
    p.add_argument("--val",default="/cpu-fixture/inactive-validation.parquet")
    p.add_argument("--tools",default="/cpu-fixture/search_tool.yaml")
    p.add_argument("--output",default="/cpu-fixture/output")
    p.add_argument("--save",type=Path,required=True)
    args=p.parse_args()
    repo,path=ENTRIES[args.entry]
    origin=args.work.resolve()/repo
    config=origin/"verl/trainer/config"
    values={
        "TRAIN_DATA":args.train,"VAL_DATA":args.val,"TOOL_CONFIG":args.tools,
        "CONFIG_PATH":str(config),"base_model_path":args.model,"model_save_path":args.output,
        "wandb_project_name":"searchqa","wandb_experiment_name":args.entry,
        "ENGINE":"vllm","group_size":"5","train_data_size":"256","val_data_size":"512",
        "mode":"mean_std_norm","enable_similarity":"True","similarity_thresh":"0.9",
        "EG_GPUS_PER_NODE":"4","EG_NNODES":"1",
    }
    text=(origin/path).read_text()
    c=text.split("python3 -m verl.trainer.main_ppo ",1)[1].split("2>&1",1)[0]
    c=c.replace("\\\n"," ").replace("$@","")
    def expand(m):
        word=next(g for g in m.groups() if g is not None)
        return values[word]
    c=re.sub(r"\$\{([a-zA-Z_]\w*):\?\}|\$([a-zA-Z_]\w*)",expand,c)
    original={}
    for arg in shlex.split(c):
        if arg.startswith("--config-path="):
            continue
        key,val=arg.split("=",1)
        assert key not in original,key
        original[key]=val
    cw=repo=="CW-GRPO"
    if not cw:
        # The upstream entry has a placeholder. Both old and new comparisons use the same caller-supplied path.
        original["actor_rollout_ref.model.path"]=args.model
    updates=CW if cw else GI
    launch={**original,**updates}

    def merge(items):
        with initialize_config_dir(config_dir=str(config),version_base=None):
            return compose(config_name="ppo_trainer",overrides=[f"{k}={v}" for k,v in items.items()])

    old=merge(original)
    new=merge(launch)
    pick=lambda c,key:OmegaConf.select(c,key.lstrip("+"),default=None)
    evidence=dict(
        entry=args.entry,source=f"{repo}/{path}",
        changed={key.lstrip("+"):[pick(old,key),pick(new,key)] for key in updates},
        dependencies={key:[pick(old,key),pick(new,key)] for key in (
            R+"prompt_length",R+"response_length",R+"multi_turn.enable_thinking",
        )},
        sampling={key:OmegaConf.to_container(value,resolve=True) if OmegaConf.is_config(value) else value
                  for key in SAMPLING if (value:=pick(old,R+key)) is not None},
    )
    for key in SAMPLING:
        assert pick(old,R+key)==pick(new,R+key),key
    assert pick(new,"data.apply_chat_template_kwargs.enable_thinking") is True
    assert pick(new,R+"max_model_len")==CONTEXT
    if cw:
        assert pick(new,R+"name")=="sglang"
        assert pick(new,R+"multi_turn.enable") is True
        assert pick(new,R+"multi_turn.enable_thinking") is True
        assert pick(new,R+"multi_turn.max_assistant_new_tokens")==CALL_TOKENS
        assert pick(old,R+"multi_turn.max_assistant_turns")==pick(new,R+"multi_turn.max_assistant_turns")==10
        assert pick(new,R+"response_length")==CONTEXT
    else:
        assert pick(new,R+"name")=="vllm"
        assert pick(old,"env.max_steps")==pick(new,"env.max_steps")==4
        assert pick(old,"env.history_length")==pick(new,"env.history_length")==4
        assert pick(new,R+"prompt_length")+pick(new,R+"response_length")==CONTEXT
        assert pick(new,R+"response_length")==CALL_TOKENS
        assert pick(new,"data.truncation")=="error"
    evidence["round_limit"]=10 if cw else 4
    args.save.mkdir(parents=True,exist_ok=True)
    stem=args.save/args.entry
    stem.with_suffix(".yaml").write_text(OmegaConf.to_yaml(new,resolve=True))
    stem.with_suffix(".json").write_text(json.dumps(evidence,indent=2,ensure_ascii=False,default=str)+"\n")
    stem.with_suffix(".argv").write_text("\n".join(f"{k}={v}" for k,v in launch.items())+"\n")
    print(json.dumps(evidence,indent=2,ensure_ascii=False,default=str))
    print("HYDRA_OK",args.entry)

if __name__=="__main__":
    main()
