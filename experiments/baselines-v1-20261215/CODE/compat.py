import os,json,hashlib,sys
from pathlib import Path
from importlib.metadata import version,PackageNotFoundError
root=Path(os.environ['b'])
model=root/'models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a'
assert os.environ['CUDA_VISIBLE_DEVICES']==''
import torch
assert not torch.cuda.is_available()
info={'job':os.getenv('SLURM_JOB_ID'),'model':str(model),'versions':{},'python':sys.version.split()[0]}
for p in 'torch transformers accelerate pyarrow datasets pandas vllm sglang ray omegaconf tensordict numpy hydra-core faiss-cpu'.split():
 try:info['versions'][p]=version(p)
 except PackageNotFoundError:info['versions'][p]=None
from transformers import AutoConfig,AutoTokenizer
c=AutoConfig.from_pretrained(model,local_files_only=True,trust_remote_code=False)
t=AutoTokenizer.from_pretrained(model,local_files_only=True,trust_remote_code=False)
msg=[dict(role='system',content='test'),dict(role='user',content='Q?')]
tool={'type':'function','function':dict(name='search',description='search',parameters={'type':'object','properties':{'query_list':{'type':'array','items':{'type':'string'}}}})}
messages=msg+[dict(role='assistant',content='',tool_calls=[dict(type='function',function=dict(name='search',arguments={'query_list':['synthetic']}))]),dict(role='tool',content='doc')]
a=t.apply_chat_template(messages,tools=[tool],tokenize=False,add_generation_prompt=True)
info.update(config=type(c).__name__,model_type=c.model_type,architectures=c.architectures,tokenizer=type(t).__name__,template=hashlib.sha256(t.chat_template.encode()).hexdigest(),tool_format={k:k in a for k in ['<tool_call>','<function=search>','<parameter=query_list>','<tool_response>','synthetic']},plain_tokens=len(t.encode(t.apply_chat_template(msg,tokenize=False,add_generation_prompt=True))),model_bytes=json.loads((model/'model.safetensors.index.json').read_bytes())['metadata']['total_size'])
v=root/'data/searchr1_wiki18_e5'
info['assets']={f:(v/f).stat().st_size for f in ['e5_Flat.index','wiki-18.jsonl','e5-base-v2/config.json']}
print(json.dumps(info,indent=2))
Path('CHECKS/compat.json').write_text(json.dumps(info,indent=2)+'\n')
