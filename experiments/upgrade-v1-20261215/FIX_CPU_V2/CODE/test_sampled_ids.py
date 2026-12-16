"""CPU-only rollout regression with real Qwen3.5-4B and synthetic engine responses."""
import ast
import asyncio
from copy import deepcopy
from json import JSONDecodeError
import hashlib
import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import torch
from transformers import AutoProcessor, AutoTokenizer

from verl.tools.schemas import OpenAIFunctionCallSchema, OpenAIFunctionParsedSchema
from verl.workers.rollout.schemas import (
    AsyncRolloutRequest, AsyncRolloutRequestStateEnum, FinishReasonTypeEnum,
    OpenAIFunctionToolCall, OpenAIFunctionToolSchema, ToolResponse,
)
from verl.workers.rollout.sampled_rollout_audit import logprob_diagnostics, read_sampled_logprobs

root=Path(os.environ["FIX_ROOT"])
model=next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
tokenizer=AutoTokenizer.from_pretrained(model,local_files_only=True)
processor=AutoProcessor.from_pretrained(model,local_files_only=True)
template_hash=hashlib.sha256((model/"chat_template.jinja").read_bytes()).hexdigest()
tool=OpenAIFunctionToolSchema.model_validate({
    "type":"function",
    "function":{"name":"search","description":"Synthetic fixture.","parameters":{"type":"object",
        "properties":{"query_list":{"type":"array"}},"required":["query_list"]}},
})
chat=[{"role":"system","content":"Use sources."},{"role":"user","content":"Find the fictional result."}]
end_id=tokenizer.convert_tokens_to_ids("<|im_end|>")
tool_opening=tokenizer.convert_tokens_to_ids("<tool_response>")
start_id=tokenizer.convert_tokens_to_ids("<|im_start|>")
frozen=[tool.model_dump()]

def encode(text):
    return tokenizer.encode(text, add_special_tokens=False)

def render(messages,thinking,generation=False):
    return tokenizer.apply_chat_template(
        messages, tools=frozen, enable_thinking=thinking,
        tokenize=False, add_generation_prompt=generation,
    )

def request(thinking,worker_processor=processor):
    return AsyncRolloutRequest(
        request_id="synthetic",state="pending",messages=chat,tool_schemas=[tool],
        reward_scores={},max_prompt_len=2048,max_response_len=512,max_model_len=4096,
        use_inference_chat_template=True,tokenization_sanity_check_mode="strict",
        processing_class=worker_processor,base_conv_wo_gen_prompt_end_pos=0,base_conv_with_gen_prompt_end_pos=0,
        canonical_qwen35=True,chat_template_kwargs={"enable_thinking":thinking},qwen_audit=True,
    )

def payload(thinking,case):
    reasoning="Consider the fixture.</think>\n\n" if thinking else ""
    if case=="split":
        pieces=[reasoning+"un", "bel", "ievable result."]
        text="".join(pieces)
        ids=[token for piece in pieces for token in encode(piece)]
        assert ids!=encode(text)
        assert tokenizer.decode(ids,skip_special_tokens=False)==text
        return text,ids
    text=reasoning+"\n  <tool_call>\n<function=search>\n<parameter=query_list>\n[\"x\",\"y\"]  \n</parameter>\n</function>\n</tool_call>"
    return text,encode(text)+[end_id]

def as_tensor(ids):
    return torch.tensor([ids],dtype=torch.long)

def check(req, expected, mask):
    assert req.input_ids.tolist()==[expected]
    assert req.loss_mask.bool().tolist()==[mask]
    assert req.input_ids.shape[-1]==req.attention_mask.shape[-1]==req.position_ids.shape[-1]
    assert req.attention_mask.bool().all()
    assert req.position_ids[0].tolist()==list(range(len(expected)))

def direct(thinking,case,proc):
    req=request(thinking,proc)
    initial=encode(render(chat,thinking,True))
    assert req.get_generation_prompt_ids(proc)==initial
    assert req.get_generation_prompt_ids(proc)==initial
    source, ids=payload(thinking,case)
    logprobs=tuple(-0.5 for _ in ids)
    parsed=OpenAIFunctionToolCall(id="0",function={"name":"search","arguments":{"query_list":["x","y"]}})
    req.add_assistant_message(proc,content=source if case=="split" else "",content_ids=as_tensor(ids),
                              tool_calls=[parsed],sampled_logprobs=logprobs)
    prefix=initial+ids
    mask=[False]*len(initial)+[True]*len(ids)
    check(req,prefix,mask)
    messages=[m.model_dump(exclude_none=True) for m in req.messages]
    normalized=render(messages,thinking)
    if case=="tool_format":
        assert '["x", "y"]' in normalized and '["x","y"]' in source
    assert encode(normalized)[:len(prefix)]!=prefix
    if case=="split":
        # The old split changes even when the same text is decoded.
        assert encode(source)!=ids

    checkpoint=req.input_ids.clone()
    try:
        req.add_user_message(proc,"New human instruction")
    except ValueError as e:
        assert "new user message" in str(e)
    else:
        raise AssertionError("Unexpected new-user support")
    assert torch.equal(checkpoint,req.input_ids) and len(req.messages)==len(messages)

    first={"role":"tool","content":"First synthetic tool payload."}
    second={"role":"tool","content":"Second synthetic tool payload."}
    qwen_end=encode("<|im_end|>\n")
    canon=encode(normalized)
    one=encode(render(messages+[first],thinking))
    two=encode(render(messages+[first,second],thinking))
    opened=encode(render(messages+[first,second],thinking,True))
    assert one[:len(canon)]==canon and two[:len(one)-len(qwen_end)]==one[:-len(qwen_end)]
    expected_delta=two[len(canon):]
    assert expected_delta.count(start_id)==1 and expected_delta.count(tool_opening)==2

    req.add_tool_response_messages(proc,[ToolResponse(text=first["content"])])
    prefix+=qwen_end[1 if ids[-1]==end_id else 0:]+one[len(canon):-len(qwen_end)]
    mask.extend([False]*(len(prefix)-len(mask)))
    check(req,prefix,mask)
    req.add_tool_response_messages(proc,[ToolResponse(text=second["content"])])
    prefix+=two[len(one)-len(qwen_end):-len(qwen_end)]
    mask.extend([False]*(len(prefix)-len(mask)))
    check(req,prefix,mask)
    prefix+=opened[len(two)-len(qwen_end):]
    mask.extend([False]*(len(prefix)-len(mask)))
    assert req.get_generation_prompt_ids(proc)==prefix
    check(req,prefix,mask)

    last=encode("Final synthetic answer.")
    req.add_assistant_message(proc,content="Final synthetic answer.",content_ids=as_tensor(last),
                              sampled_logprobs=(-0.5,)*len(last))
    prefix+=last
    mask.extend([True]*len(last))
    req.finalize(proc,{},FinishReasonTypeEnum.LENGTH)
    check(req,prefix,mask)
    assert req.response_ids[req.response_loss_mask.bool()].tolist()==ids+last
    assert (req.qwen_inference_logprobs[req.response_loss_mask.bool()]==-0.5).all()
    assert req.qwen_audit_record["rounds"]==[{"sampled":len(ids),"matched":len(ids)},
                                             {"sampled":len(last),"matched":len(last)}]
    assert [r["rendered"] for r in req.qwen_audit_record["tool_segments"]]==[
        len(one)-len(qwen_end)-len(canon),len(two)-len(one)]
    return {"mode":thinking,"case":case,"processor":type(proc).__name__,
            "sampled_ids_round_1":ids,"encoded_normalized_turn":encode(normalized)[len(initial):],
            "sampled_ids_round_2":last,"final_loss_token_count":sum(mask),
            "tool_deltas":req.qwen_audit_record["tool_segments"],"response_token_count":req.response_ids.shape[-1]}

def load_engine_methods():
    # Compile the installed rollout methods without loading GPU backends. Only the engine call is mocked.
    path=root/"work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py"
    tree=ast.parse(path.read_text())
    methods=[
        node for node in ast.walk(tree) if isinstance(node,ast.AsyncFunctionDef) and node.name in (
            "_async_rollout_a_request","_handle_pending_state","_handle_engine_call","_handle_engine_generate")
    ]
    assert len(methods)==4
    names=dict(globals(),BaseTool=object,Optional=object,Any=object,logger=__import__("logging").getLogger("fixture"))
    for node in methods:
        # Their type annotations refer to engine-only types with no bearing on execution.
        node.returns=None
        for arg in node.args.args+node.args.kwonlyargs:
            arg.annotation=None
    exec(compile(ast.Module(body=methods,type_ignores=[]),str(path),"exec"),names)
    return type("RolloutFixture",(),{node.name:names[node.name] for node in methods})

async def live_wiring(thinking):
    cls=load_engine_methods()
    runner=cls()
    req=request(thinking)
    # First request uses its real pending tool setup. These ready tools return empty creation results.
    class Search:
        name="search"
        tool_schema=tool
        async def create(self,*_args,**_kwargs):
            return ("fixture",ToolResponse(text=""))
        async def execute(self,*_args,**_kwargs):
            return ToolResponse(text="Synthetic result."),0.0,{}
        async def calc_reward(self,*_args,**_kwargs):
            return 0.0
        async def release(self,*_args,**_kwargs):
            return None

    req.tools_kwargs={"search":{}}
    runner._tool_map={"search":Search()}
    runner._tp_rank=0
    runner.sampling_params={"temperature":0.6}
    runner.processing_class=processor
    runner.interaction_map={}
    runner.config=SimpleNamespace(skip_tokenizer_init=True,max_model_len=2048,response_length=512,
                                  calculate_log_probs=False,
                                  multi_turn=SimpleNamespace(max_assistant_turns=3,max_user_turns=0))
    text,ids=payload(thinking,"tool_format")
    call=SimpleNamespace(name="search",parameters='{"query_list":["x","y"]}',tool_index=0)
    runner._function_call_parser=SimpleNamespace(has_tool_call=lambda message:"<tool_call>" in message,
                                                 parse_non_stream=lambda message:("",[call]))
    final=encode("Finished.")
    outputs=iter([(ids,"stop"),(final,"length")])
    sent=[]
    async def async_generate(input_ids,sampling_params,return_logprob,image_data):
        assert return_logprob is True
        sent.append((list(input_ids),sampling_params["max_new_tokens"]))
        values,reason=next(outputs)
        return {"output_ids":values,"meta_info":{"finish_reason":{"type":reason},
                "output_token_logprobs":[(-0.75,item,None) for item in values]}}
    runner._engine=SimpleNamespace(async_generate=async_generate)
    done=await runner._async_rollout_a_request(req)
    assert len(sent)==2 and sent[0][1]>sent[1][1]
    assert done.messages[1].role=="user"
    assert done.messages[2].tool_calls[0].function.arguments=={"query_list":["x","y"]}
    assert sent[1][0][:len(sent[0][0])+len(ids)]==sent[0][0]+ids
    assert done.response_ids[done.response_loss_mask.bool()].tolist()==ids+final
    assert torch.all(done.qwen_inference_logprobs[done.response_loss_mask.bool()]==-0.75)
    return done

def fail_closed():
    req=request(True)
    req.get_generation_prompt_ids(processor)
    before=req.input_ids.clone()
    try:
        req.add_assistant_message(processor,"No native IDs")
    except ValueError as exc:
        assert "original SGLang sampled token IDs" in str(exc)
    else:
        raise AssertionError("Missing sampled IDs accepted")
    assert torch.equal(req.input_ids,before)
    ids=encode("probe.")
    req.add_assistant_message(processor,"probe.",as_tensor(ids),sampled_logprobs=(-0.5,)*len(ids))
    frozen_inputs=req.input_ids.clone()
    real=AsyncRolloutRequest._qwen_template_ids
    def changed(self,proc,messages,add_generation_prompt=False):
        result=real(self,proc,messages,add_generation_prompt)
        if messages[-1].role=="tool":
            result[0,0]+=1
        return result
    with patch.object(AsyncRolloutRequest,"_qwen_template_ids",changed):
        try:
            req.add_tool_response_messages(processor,[ToolResponse(text="probe")])
        except ValueError as exc:
            assert "tool return prefix" in str(exc)
        else:
            raise AssertionError("Changed template prefix accepted")
    assert torch.equal(req.input_ids,frozen_inputs)
    assert req.messages[-1].role=="assistant"

    # With no room after the sampled span, non-sampled tool tokens alone can be discarded.
    req.max_response_len=len(ids)+3
    req.add_tool_response_messages(processor,[ToolResponse(text="more tokens than available in this tool return")])
    req.finalize(processor,{})
    assert req.response_ids[req.response_loss_mask.bool()].tolist()==ids
    assert req.qwen_audit_record["tool_segments"][0]["retained"]==1

    # Empty members of a parallel tool batch remain in their original position.
    req=request(False)
    req.get_generation_prompt_ids(processor)
    req.add_assistant_message(processor,"probe.",as_tensor(ids),sampled_logprobs=(-0.5,)*len(ids))
    req.add_tool_response_messages(processor,[ToolResponse(text="ok"),ToolResponse(text="")])
    assert [msg.content for msg in req.messages[-2:]]==["ok",""]
    assert req.get_generation_prompt_ids(processor).count(tool_opening)==2
    req.finalize(processor,{})
    assert req.response_ids[req.response_loss_mask.bool()].tolist()==ids

def diagnostics():
    req=asyncio.run(live_wiring(True))
    mask=req.response_loss_mask.bool()
    sampling=req.qwen_inference_logprobs
    training=sampling.clone()
    training[~mask]=float("nan")  # Untrained positions must be entirely ignored.
    training[mask]-=0.25
    blob=SimpleNamespace(batch={"response_mask":mask,"sampled_inference_log_probs":sampling,
                                "old_log_probs":training},
                         non_tensor_batch={"sampled_rollout_audit":np.array([req.qwen_audit_record],dtype=object)})
    stats=logprob_diagnostics(blob)
    assert stats["sample_audit/id_match_rate"]==1.0
    for key in ("mean","p95","max"):
        assert stats[f"sample_audit/abs_logprob_diff_{key}"]==0.25
    try:
        read_sampled_logprobs({"meta_info":{"output_token_logprobs":[(-1.,40,None)]}},[41])
    except ValueError:
        pass
    else:
        raise AssertionError("Wrong logprob token accepted")
    return stats

if __name__=="__main__":
    cases=[direct(thinking,case,proc) for thinking in (False,True)
           for case in ("split","tool_format") for proc in (processor,tokenizer)]
    for thinking in (False,True):
        asyncio.run(live_wiring(thinking))
    fail_closed()
    stats=diagnostics()
    (root/"evidence/CPU_TESTS.json").write_text(json.dumps({
        "template_sha256":template_hash,"cases":cases,"mock_engine_runs":3,"mock_logprobs":stats,
    },indent=2)+"\n")
    print("V2_SAMPLE_AUDIT_OK",len(cases),"direct cases, 3 real rollout control flow calls with mocked engine")
