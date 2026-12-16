"""Replay all eight FIX_CPU_V2 CPU cases with actual THINK10K Hydra values."""
import ast
import asyncio
import json
import os
from pathlib import Path
from types import SimpleNamespace

from omegaconf import OmegaConf

root=Path(os.environ["FIX_ROOT"])
w=Path(os.environ["w"])
cfgfile=root/"evidence/CONFIG/GRPO.yaml"
cfg=OmegaConf.load(cfgfile)
roll=cfg.actor_rollout_ref.rollout
data=cfg.data

# Load the exact old fixture with only its launch/budget anchors replaced.
source=(w/"fix-cpu-v2/code/test_sampled_ids.py").read_text()
changes={
    "max_prompt_len=2048,max_response_len=512,max_model_len=4096":"max_prompt_len=1024,max_response_len=65536,max_model_len=65536",
    "max_model_len=2048,response_length=512,":"max_model_len=65536,response_length=65536,",
    "max_assistant_turns=3,max_user_turns=0":"max_assistant_turns=10,max_user_turns=0,max_assistant_new_tokens=10000",
    "assert len(sent)==2 and sent[0][1]>sent[1][1]":"assert len(sent)==2 and [v for _,v in sent]==[10000,10000]",
}
for old,new in changes.items():
    assert source.count(old)==1,old
    source=source.replace(old,new)
assert (data.max_prompt_length,data.max_response_length,roll.max_model_len,
        roll.multi_turn.max_assistant_turns,roll.multi_turn.max_assistant_new_tokens)==(1024,65536,65536,10,10000)
space={"__name__":"__main__"}
exec(compile(source,"FIX_CPU_V2_fixture_with_THINK10K","exec"),space)

async def bounded_rollout():
    fake=space["load_engine_methods"]()()
    fake.config=roll
    caps=[]
    async def generate(input_ids,sampling_params,return_logprob,image_data):
        caps.append(sampling_params["max_new_tokens"])
    fake._engine=SimpleNamespace(async_generate=generate)
    for length in (1000,55535,55536,60000,65534):
        await fake._handle_engine_generate([10]*length,{},max_total_tokens=65536)
    assert caps==[10000,10000,9999,5535,1],caps
    return caps

# Evaluate the installed validation function without loading the GPU engine.
file=root/"work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py"
nodes=[item for item in ast.walk(ast.parse(file.read_text()))
       if isinstance(item,ast.FunctionDef) and item.name=="_verify_config"]
assert len(nodes)==1
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(file),"exec"),space)
assert 'args["context_length"] = self.config.max_model_len' in file.read_text()
tokenizer=space["tokenizer"]
for entry in ("GRPO","CW-GRPO","EG-GRPO"):
    c=OmegaConf.load(root/f"evidence/CONFIG/{entry}.yaml")
    mt=c.actor_rollout_ref.rollout
    space["_verify_config"](SimpleNamespace(config=mt),SimpleNamespace(text_config=SimpleNamespace(max_position_embeddings=262144)))
    prompt=tokenizer.apply_chat_template(space["chat"],tools=space["frozen"],
        add_generation_prompt=True,tokenize=False,**dict(c.data.apply_chat_template_kwargs))
    assert prompt.endswith("<think>\n"),entry
    print("THINKING_SUFFIX_OK",entry,repr(prompt[-len("<think>\n"):]))
caps=asyncio.run(bounded_rollout())
print("SGLANG_CALL_CAPS_OK",caps)
