from pathlib import Path
import importlib.util
import json
import os
import time
import traceback

OUT=Path(os.environ['CREDIT_SMOKE_ROOT'])
OUT.mkdir(parents=True,exist_ok=True)
result={'modules':{},'job_id':os.environ.get('SLURM_JOB_ID'),'started_unix':time.time(),'online_requests':0}
for name in ['torch','transformers','tokenizers','pytest']:
    try:
        module=__import__(name)
        result['modules'][name]={'available':True,'version':getattr(module,'__version__',None)}
    except Exception as exc:
        result['modules'][name]={'available':False,'error':type(exc).__name__+': '+str(exc)}
try:
    import torch
    from transformers import AutoConfig,AutoTokenizer
    torch.set_num_threads(int(os.environ.get('SLURM_CPUS_PER_TASK','4')))
    model_path=os.environ['CREDIT_TOKENIZER']
    tokenizer=AutoTokenizer.from_pretrained(model_path,local_files_only=True,trust_remote_code=False)
    result['tokenizer']={'vocab_size':len(tokenizer),'class':type(tokenizer).__name__,'chat_template':bool(tokenizer.chat_template)}
    config=AutoConfig.from_pretrained(model_path,local_files_only=True,trust_remote_code=False)
    text_config=config.get_text_config()
    result['source_config']={'class':type(text_config).__name__,'model_type':text_config.model_type,'vocab_size':text_config.vocab_size}
    import transformers
    model_class=getattr(transformers,'Qwen3_5ForCausalLM',None)
    if model_class is None:
        raise RuntimeError('Qwen3_5ForCausalLM is unavailable in existing transformers')
    for key,value in {'num_hidden_layers':2,'hidden_size':256,'intermediate_size':512,'num_attention_heads':4,'num_key_value_heads':2,'head_dim':64,'linear_num_key_heads':4,'linear_num_value_heads':4,'linear_key_head_dim':64,'linear_value_head_dim':64,'layer_types':['linear_attention','full_attention'],'max_position_embeddings':65536,'use_cache':False,'tie_word_embeddings':True}.items():
        setattr(text_config,key,value)
    model=model_class(text_config).float().cpu()
    ids=torch.tensor([tokenizer.encode('A synthetic CPU preflight.',add_special_tokens=False)],dtype=torch.long)
    began=time.monotonic()
    output=model(ids,labels=ids,use_cache=False)
    output.loss.backward()
    result['tiny_qwen35']={'passed':True,'loss':float(output.loss.detach()),'seconds':time.monotonic()-began,'parameters':sum(p.numel() for p in model.parameters()),'config':text_config.to_dict()}
except Exception as exc:
    result['tiny_qwen35']={'passed':False,'error':type(exc).__name__+': '+str(exc),'traceback':traceback.format_exc()}
result['finished_unix']=time.time()
(OUT/'cpu_preflight.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({key:value for key,value in result.items() if key!='tiny_qwen35'}),flush=True)
print(json.dumps({'tiny_qwen35':{key:value for key,value in result['tiny_qwen35'].items() if key not in ('config','traceback')}}),flush=True)
