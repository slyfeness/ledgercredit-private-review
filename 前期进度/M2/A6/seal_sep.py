from prepare import *
from request_m2ind import Job
from importlib.metadata import version
from pathlib import Path
v=Path(sys.executable).parents[1]/'lib/python3.11/site-packages/vllm'
import os
template=Path(os.environ['QWEN_MODEL_DIR'])/'chat_template.jinja'
for n in ['post.py','c3.py']:shutil.copyfile(A4/n,R/n)
for n in ['attach.py']:shutil.copyfile(A5/n,R/n)
flist=['entrypoints/openai/chat_completion/protocol.py','config/reasoning.py','config/vllm.py','v1/engine/input_processor.py','v1/sample/rejection_sampler.py','v1/sample/logits_processor/builtin.py','sampling_params.py','reasoning/qwen3_reasoning_parser.py']
protocol=(v/flist[0]).read_text()
assert 'thinking_token_budget: int | None' in protocol and 'thinking_token_budget=self.thinking_token_budget' in protocol
assert all('ReasoningConfig(' in (R/f'runtime/replica-{i}/server.log').read_text(errors='replace') for i in [0,1])
cfg=dict(vllm=version('vllm'),source_sha256={n:sha(v/n) for n in flist},template=sha(template),reasoning_config=dict(reasoning_start_str='<think>',reasoning_end_str='</think>\n\n'),reasoning_parser='qwen3',temperature=.6,top_p=.95,seed=None,enable_thinking=True,concurrency=[16,16],prefix_cache=True,gpu_memory_utilization=.90,graph=512,max_len=98304,max_tokens='98304 - input_tokens',tp=[2,2],mtp_pre=2,model='Qwen3.8-27B',formal_mode='base',compatibility='sep',mtpspec=None,budget_field='thinking_token_budget',salt='a6-{group}-{prior_salt}',return_token_ids=True)
assert cfg['vllm']=='0.19.1'
write(R/'CONFIG.json',cfg)
ids=set()
for c in (3,4):
    for j in group(c):
        uid=Job(j,None).id
        assert uid not in ids
        ids.add(uid)
        n=read(R/'HISTORY.json')[uid][0]
        for bud in ((4096,2048) if c==3 else (2048,1024)):
            d=Job(dict(j,budget=bud),None).payload(n)
            assert d['max_tokens']==98304-n and d['thinking_token_budget']==bud and d['chat_template_kwargs']=={'enable_thinking':True}
assert len(ids)==682 and len([j for j in jobs(orig[4]) if j['skip']])==10
files='prepare.py driver_sep.py seal_sep.py sep.py request_m2ind.py run_m2ind.py service_backend_m2ind.py drive6.py CONFIG.json HISTORY.json seal.py post.py c3.py parse5.py attach.py m2ind.py narr44.py stage_chain.py PROMPT_A2_C3.md PROMPT_C4.md'.split()
write(R/'FREEZE.json',{str(n):sha(R/n) for n in files+[p.relative_to(R) for p in R.glob('FROZEN_C*/*')]})
print('PASS',len(ids),cfg['formal_mode'])
