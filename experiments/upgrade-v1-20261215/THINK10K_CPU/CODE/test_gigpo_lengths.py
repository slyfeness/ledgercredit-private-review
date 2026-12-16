"""Bound GiGPO's full-history prompts using its actual history and observation paths."""
import ast
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pyarrow.parquet as pq
from omegaconf import OmegaConf
from transformers import AutoTokenizer

from agent_system.environments.env_package.search.projection import search_projection
from agent_system.environments.prompts.search import SEARCH_TEMPLATE, SEARCH_TEMPLATE_NO_HIS
from agent_system.memory.memory import SearchMemory
from agent_system.multi_turn_rollout.rollout_loop import TrajectoryCollector

root=Path(os.environ["FIX_ROOT"])
cfg=OmegaConf.load(root/"evidence/CONFIG/GiGPO.yaml")
w=root/"work/verl-agent"
model=next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
t=AutoTokenizer.from_pretrained(model,local_files_only=True)
namespace=dict(List=list,SEARCH_TEMPLATE=SEARCH_TEMPLATE,SEARCH_TEMPLATE_NO_HIS=SEARCH_TEMPLATE_NO_HIS)
tree=ast.parse((w/"agent_system/environments/env_manager.py").read_text())
manager=next(node for node in tree.body if isinstance(node,ast.ClassDef) and node.name=="SearchEnvironmentManager")
build=next(node for node in manager.body if isinstance(node,ast.FunctionDef) and node.name=="build_text_obs")
exec(compile(ast.Module(body=[build],type_ignores=[]),"actual_search_observations","exec"),namespace)
build=namespace["build_text_obs"]

def token_count(text):
    return len(t.encode(text,add_special_tokens=False))

def as_prompt(observation,thinking=True):
    return t.apply_chat_template([{"role":"user","content":observation}],
                                 add_generation_prompt=True,tokenize=False,enable_thinking=thinking)

def sized(prefix,suffix,count):
    initial=token_count(prefix+suffix)
    result=prefix+" x"*(count-initial)+suffix
    for _ in range(3):
        diff=count-token_count(result)
        if diff==0:
            return result
        result=prefix+" x"*(count-initial+diff)+suffix
        initial-=diff
    raise AssertionError(f"Unable to produce {count} tokens")

# Only read training question prompts, excluding rewards or target fields.
training=Path(os.environ["w"])/"speed227951/train-verl-agent.parquet"
train=pq.ParquetFile(training)
# The fixture retains just the text at the user message. No training question text is exported.
rows=train.read(columns=["env_kwargs.question"]).to_pylist()
questions=[row["env_kwargs"]["question"] for row in rows]
question=max(questions,key=token_count)

history=SearchMemory()
history.reset(batch_size=1)
env=SimpleNamespace(config=cfg,tasks=[question],memory=history)
action=sized("<search>start","</search>",10000)
projected,_=search_projection([action])
assert token_count(projected[0])==10000
assert cfg.env.max_steps==cfg.env.history_length==4
cap=cfg.actor_rollout_ref.rollout.response_length
assert cfg.data.max_prompt_length+cap==cfg.actor_rollout_ref.rollout.max_model_len==65536
vllm=(w/"verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py").read_text()
assert "max_tokens=config.response_length" in vllm
assert cfg.actor_rollout_ref.rollout.max_num_batched_tokens>=cfg.actor_rollout_ref.rollout.max_model_len

def steps(tool_tokens):
    history.reset(batch_size=1)
    result=[]
    for step in range(1,5):
        obs=build(env,[""],init=step==1)[0]
        rendered=as_prompt(obs,**{"thinking":cfg.data.apply_chat_template_kwargs.enable_thinking})
        assert rendered.endswith("<think>\n")
        assert as_prompt(obs,False).endswith("<think>\n\n</think>\n\n")
        n=token_count(rendered)
        model_batch=SimpleNamespace(non_tensor_batch={"raw_prompt":[[{"role":"user","content":question}]],"data_source":["fixture"]})
        collector=TrajectoryCollector(cfg,t)
        try:
            row=collector.preprocess_single_sample(0,model_batch,{"text":[obs]})
        except (RuntimeError,ValueError,NotImplementedError) as exc:
            assert n>cfg.data.max_prompt_length and ("long" in str(exc).lower() or "length" in str(exc).lower()),str(exc)
            accepted=False
        else:
            assert row["attention_mask"].sum().item()==n and n<=cfg.data.max_prompt_length
            accepted=True
        result.append(dict(step=step,prior_returns=step-1,prompt_tokens=n,response_cap=cap,
                           total_if_full=n+cap,gap=max(0,n+cap-65536),accepted_without_truncation=accepted))
        if step<4:
            history.store({"search":projected,"information":[sized("<information>","</information>",tool_tokens)]})
    return result
sets={str(n):steps(n) for n in (256,8000,9000)}
assert sets["9000"][-1]["gap"]>0 and not sets["9000"][-1]["accepted_without_truncation"]
assert sets["8000"][-1]["accepted_without_truncation"]
details={"training_question_count":len(questions),"largest_training_question_tokens":token_count(question),
         "generated_calls_per_episode":cfg.env.max_steps,"per_call_response_cap":cap,
         "episode_sampled_cap":cfg.env.max_steps*cap,"prompt_cap":cfg.data.max_prompt_length,
         "history_action_tokens":token_count(projected[0]),"tool_result_scenarios":sets,
         "suffix_true":"<think>\n","suffix_false":"<think>\n\n</think>\n\n"}
(root/"evidence/GIGPO_LENGTHS.json").write_text(json.dumps(details,indent=2)+"\n")
print(json.dumps(details,ensure_ascii=False))
print("GIGPO_FOUR_STEP_BUDGET_OK")
