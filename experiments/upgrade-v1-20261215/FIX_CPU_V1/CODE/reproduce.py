"""Exercise the frozen AsyncRolloutRequest methods with the actual Qwen3.5 processor."""
import difflib
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

import torch
from transformers import AutoProcessor, AutoTokenizer

root=Path(os.environ["FIX_ROOT"])
f=Path(os.environ["w"])/"work/CW-GRPO/verl/workers/rollout/schemas.py"
model=next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
processor=AutoProcessor.from_pretrained(model,local_files_only=True)
tokenizer=AutoTokenizer.from_pretrained(model,local_files_only=True)
base=f.read_text()
fixed_path=root/"work/CW-GRPO/verl/workers/rollout/schemas.py"
TOOL={"type":"function","function":{"name":"search","description":"Search the fixture.","parameters":{"type":"object","properties":{"query_list":{"type":"array"}},"required":["query_list"]}}}
SEED=[{"role":"system","content":"Use sources."},{"role":"user","content":"What is the fictional result?"}]
def load(code,name):
    spec=importlib.util.spec_from_loader(name,loader=None)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    module.__file__=str(f)
    exec(compile(code,str(f),"exec"),module.__dict__)
    return module
def render(messages,on,prompt,tools):
    return tokenizer.apply_chat_template(messages,tools=tools,tokenize=False,add_generation_prompt=prompt,enable_thinking=on)
def fold(messages,on,prompt,tools):
    return tokenizer(render(messages,on,prompt,tools),add_special_tokens=False)["input_ids"]
def packed(mod,processing=None,seed=None,**extra):
    return mod.AsyncRolloutRequest(request_id="fixture",state="pending",messages=SEED if seed is None else seed,tool_schemas=[mod.OpenAIFunctionToolSchema.model_validate(TOOL)],reward_scores={},max_prompt_len=2048,
        use_inference_chat_template=False,tokenization_sanity_check_mode="disable",processing_class=processing or processor,
        base_conv_wo_gen_prompt_end_pos=0,base_conv_with_gen_prompt_end_pos=0,**extra)
def diagnostic(got,expected):
    code=difflib.SequenceMatcher(None,got,expected,autojunk=False)
    result=[]
    for op,l,r,x,y in code.get_opcodes():
        if op!="equal":
            result.append(dict(operation=op,incremental_at=[l,r],full_at=[x,y],incremental_ids=got[l:r],full_ids=expected[x:y],
                incremental_text=tokenizer.decode(got[l:r],skip_special_tokens=False),full_text=tokenizer.decode(expected[x:y],skip_special_tokens=False)))
    return result
def assistant_content(on, text):
    return "<think>\nCheck the synthetic clue.\n</think>\n\n"+text if on else text
def run(mod,on,kind,fixed=False,tokenizer_only=False):
    processing=tokenizer if tokenizer_only else processor
    if fixed:
        req=packed(mod,processing=processing,chat_template_kwargs={"enable_thinking":on},canonical_qwen35=True)
    else:
        req=packed(mod,processing=processing)
    tools=[tool.model_dump() for tool in req.tool_schemas]
    result={}
    def snapshot(label,prompt=False):
        messages=[m.model_dump(exclude_none=True) for m in req.messages]
        expected=fold(messages,on,prompt,tools)
        actual=req.get_generation_prompt_ids(processing) if prompt else req.input_ids[0].tolist()
        diff=diagnostic(actual,expected)
        assert len(req.input_ids[0])==len(req.loss_mask[0])==len(req.attention_mask[0])==req.position_ids.shape[-1]
        result[label]=dict(incremental_count=len(actual),full_count=len(expected),differences=diff)
        if fixed:
            assert not diff,(label,on,kind,diff)
            if req.generation_prompt_ids is not None and prompt:
                assert not any(req.loss_mask[0][-req.generation_prompt_ids.shape[-1]:].tolist())
    snapshot("initial_generation",True)
    req.add_assistant_message(processing,assistant_content(on,"I will check."),tool_calls=[
        mod.OpenAIFunctionToolCall(id="1",function={"name":"search","arguments":{"query_list":["synthetic lookup"]}})])
    snapshot("assistant_with_call")
    req.add_tool_response_messages(processing,[mod.ToolResponse(text="First test document.   ")])
    snapshot("first_tool")
    if kind=="consecutive_tools":
        req.add_tool_response_messages(processing,[mod.ToolResponse(text="Second test document.")])
        snapshot("second_consecutive_tool")
    if kind=="new_user":
        req.add_user_message(processing,"Clarify the result.")
        snapshot("new_user")
    snapshot("next_generation",True)
    latest=assistant_content(on,"Final answer.")
    full=fold([m.model_dump(exclude_none=True) for m in req.messages]+[{"role":"assistant","content":latest}],on,False,tools)
    generated_prefix=fold([m.model_dump(exclude_none=True) for m in req.messages],on,True,tools)
    prefix_len=len(generated_prefix)
    # Engine-style raw samples start after the generation prompt.
    raw=full[prefix_len:]
    req.add_assistant_message(processing,latest,content_ids=torch.tensor([raw]))
    snapshot("final_assistant")
    req.finalize(processing,{})
    snapshot("finalized")
    if fixed:
        ids=req.input_ids[0].tolist()
        assert req.response_ids[0].tolist()==ids[req.prompt_ids.shape[-1]:]
        assert req.prompt_ids[0].tolist()==ids[:req.prompt_ids.shape[-1]]
        mask=req.loss_mask[0].tolist()
        ans=tokenizer.decode([i for i,k in zip(ids,mask) if k],skip_special_tokens=False)
        assert "First test document." not in ans and "Clarify the result." not in ans
        assert "Final answer." in ans and "synthetic lookup" in ans
        if on and kind=="new_user":
            assert ans.count("Check the synthetic clue.")==1
    return result
mode=sys.argv[1]
evidence=dict(template_sha256=hashlib.sha256((model/"chat_template.jinja").read_bytes()).hexdigest(),tests={})
if mode=="before":
    original=load(base,"frozen_original")
    try:
        req=packed(original)
        req.add_assistant_message(processor,"Synthetic response.",tool_calls=[
            original.OpenAIFunctionToolCall(id="0",function={"name":"search","arguments":{"query_list":["probe"]}})])
        raise AssertionError("Original expected to reject a Message object")
    except AttributeError as exc:
        assert "'Message' object has no attribute 'get'" in str(exc)
        evidence["message_error"]=str(exc)
    a='        raw_prompt = processing_class.apply_chat_template(\n            messages, tools=tools, add_generation_prompt=add_generation_prompt, tokenize=False\n        )'
    b='        opts = {"enable_thinking": CURRENT_THINKING}\n        compat = [m.model_dump(exclude_none=True) if hasattr(m,"model_dump") else m for m in messages]\n        raw_prompt = processing_class.apply_chat_template(\n            compat, tools=tools, add_generation_prompt=add_generation_prompt, tokenize=False, **opts\n        )'
    assert base.count(a)==1
    model_compat=base.replace(a,b)
    typ=load(model_compat,"mapping_only")
    typ.CURRENT_THINKING=True
    padded_seed=[dict(m) for m in SEED]
    padded_seed[-1]["content"]+=" x"*542
    tool_text="First test document.   "+" x"*549
    req=packed(typ,seed=padded_seed)
    req.add_assistant_message(processor,assistant_content(True,"Probe."),tool_calls=[
        typ.OpenAIFunctionToolCall(id="0",function={"name":"search","arguments":{"query_list":["probe"]}})])
    raw=req.multi_modal_inputs
    evidence["initial_aux_shapes"]={k:list(v.shape) for k,v in raw.items()}
    raw_tools=[t.model_dump() for t in req.tool_schemas]
    evidence["tool_aux_shapes"]={k:list(v.shape) for k,v in typ.AsyncRolloutRequest._handle_apply_chat_template(processor,[*typ.BASE_CHAT_HISTORY,{"role":"tool","content":tool_text}],{},tools=raw_tools,tokenize=True,return_dict=True).items() if k not in ("input_ids","attention_mask")}
    try:
        req.add_tool_response_messages(processor,[typ.ToolResponse(text=tool_text)])
        raise AssertionError("Original expected to concatenate mismatched auxiliary tensors")
    except RuntimeError as exc:
        evidence["tensor_error"]=str(exc)
        assert "Sizes of tensors must match" in str(exc)
        assert "size 832 but got size 850" in str(exc), evidence
    norm=model_compat.replace("        model_inputs = dict(model_inputs)\n","        model_inputs = {k:v for k,v in model_inputs.items() if k in ('input_ids','attention_mask')}\n")
    typ=load(norm,"mapping_and_aux_only")
    for on in (False,True):
        typ.CURRENT_THINKING=on
        for kind in ("single_tool","consecutive_tools","new_user"):
            evidence["tests"][f"{on}/{kind}"]=run(typ,on,kind)
    assert any(case["finalized"]["differences"] for case in evidence["tests"].values())
else:
    mod=load(fixed_path.read_text(),"fixed_rollout")
    for on in (False,True):
        for kind in ("single_tool","consecutive_tools","new_user"):
            for tokenizer_only in (False,True):
                name=f"{on}/{kind}/{'tokenizer' if tokenizer_only else 'processor'}"
                evidence["tests"][name]=run(mod,on,kind,True,tokenizer_only)
    assert not torch.cuda.is_initialized()
(root/"evidence"/(mode+".json")).write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+"\n")
print("FIX_CPU",mode,"CASES",len(evidence["tests"]), "COMPARISONS",sum(len(x) for x in evidence["tests"].values()))
