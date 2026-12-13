"""Offline protocol->sampler->logits test. No model loading and no completion."""
import os,json,time,hashlib
from types import SimpleNamespace as NS
from pathlib import Path
from importlib.metadata import version,distribution
for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE'):os.environ[key]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
os.environ['NO_PROXY']='*'
for key in ('XDG_CACHE_HOME','HF_HOME','VLLM_CACHE_ROOT','TORCHINDUCTOR_CACHE_DIR','TRITON_CACHE_DIR'):
    os.environ[key]=str(Path.cwd()/'runtime_checks'/key)
import torch
from vllm.entrypoints.openai.chat_completion.protocol import ChatCompletionRequest
from vllm.v1.sample.logits_processor.builtin import ThinkingTokenBudgetLogitsProcessor
from vllm.sampling_params import SamplingParams
v=version('vllm')
assert v=='0.19.1'
lib=Path(distribution('vllm').locate_file('vllm'))
# Runtime-only model directory from the environment.
model=Path(os.environ['MODEL_DIR'])
base=Path('../m3-pilot-07-20261213')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
modules=['entrypoints/openai/chat_completion/protocol.py','sampling_params.py','v1/engine/input_processor.py','v1/sample/logits_processor/builtin.py','reasoning/qwen3_reasoning_parser.py','config/reasoning.py']
model_files=['generation_config.json','config.json','tokenizer_config.json','chat_template.jinja']
for name in model_files:
    text=(model/name).read_text()
    assert not any(kw in text for kw in ['thinking_token_budget','thinking_budget','max_thinking_tokens','reasoning_budget'])
    if name=='generation_config.json':
        gen=json.loads(text)
        assert not set(gen).intersection(['max_tokens','max_new_tokens','max_length','forced_eos_token_id'])
        assert 248069 not in gen['eos_token_id']
assert ChatCompletionRequest.model_fields['thinking_token_budget'].default is None
assert SamplingParams().thinking_token_budget is None
config=NS(reasoning_config=NS(reasoning_start_token_ids=[248068],reasoning_end_token_ids=[248069,271]),scheduler_config=NS(max_num_seqs=1))
proc=ThinkingTokenBudgetLogitsProcessor(config,torch.device('cpu'),False)
assert proc.is_enabled
def add(q):
    r=ChatCompletionRequest(**q)
    sp=r.to_sampling_params(max_tokens=q['max_tokens'],default_sampling_params={})
    assert sp.max_tokens==q['max_tokens']
    proc.update_state(NS(added=[(0,sp,[248068,198],[])],removed=[],moved=[]))
    return r,sp
by_id={}
for f in sorted((base/'RAW').glob('*.json')):
    q=json.loads(f.read_bytes())['request']
    old,s=add(q)
    assert s.thinking_token_budget==8192 and proc._state[0]['thinking_token_budget']==8192
    del q['thinking_token_budget']
    r,s=add(q)
    assert r.thinking_token_budget is None and s.thinking_token_budget is None
    assert not proc._state
    before=torch.arange(248100,dtype=torch.float32).reshape(1,-1)
    assert torch.equal(proc.apply(before.clone()),before)
    by_id[f.stem]=dict(baseline=8192,request=r.thinking_token_budget,sampling=s.thinking_token_budget,max_tokens=s.max_tokens,budget_states=len(proc._state),logits_unchanged=True)
assert len(by_id)==9
result=dict(timestamp=time.time(),vllm=v,source_sha256={f:sha(lib/f) for f in modules},model_sha256={f:sha(model/f) for f in model_files},eos=gen['eos_token_id'],probe=by_id,completions=0)
Path('BUDGET_PROBE.json').write_text(json.dumps(result,indent=2)+'\n')
print('No forced close: 9/9 offline comparisons, generation count 0')

