import os,sys,json,hashlib,importlib.metadata as m
from pathlib import Path
import torch
print('torch',torch.__version__,flush=True)
from transformers import AutoConfig,AutoTokenizer,AutoModelForImageTextToText
base=Path(os.environ['b'])/'models'
stats={}
for n in ['4B','9B']:
 path=next(base.glob('Qwen3.5-'+n+'*'))
 cfg=AutoConfig.from_pretrained(path,local_files_only=True)
 tok=AutoTokenizer.from_pretrained(path,local_files_only=True)
 text=cfg.text_config
 model=AutoModelForImageTextToText._model_mapping[type(cfg)]
 assert model.__name__=='Qwen3_5ForConditionalGeneration'
 shards=set(json.loads((path/'model.safetensors.index.json').read_bytes())['weight_map'].values())
 assert all((path/s).is_file() for s in shards)
 template=tok.apply_chat_template([dict(role='user',content='Can you search?')],tools=[dict(type='function',function=dict(name='search',description='search',parameters=dict(type='object',properties=dict(query_list=dict(type='array',items=dict(type='string'))))))],add_generation_prompt=True,tokenize=False)
 stats[n]=dict(path=str(path),shards=len(shards),bytes=sum((path/s).stat().st_size for s in shards),config=type(cfg).__name__,cls=model.__name__,tokenizer=type(tok).__name__,linear=text.layer_types.count('linear_attention'),full=text.layer_types.count('full_attention'),template_search='<function=' in template and '<parameter=' in template,sha256=hashlib.sha256((path/'config.json').read_bytes()).hexdigest())
 print(stats[n],flush=True)
assert not torch.cuda.is_initialized()
result=dict(models=stats,versions={n:m.version(n) for n in ('torch','transformers','vllm')},job=os.environ['SLURM_JOB_ID'])
Path('deliver/ENV/'+sys.argv[1]+'-models.json').write_text(json.dumps(result,indent=2)+'\n')
