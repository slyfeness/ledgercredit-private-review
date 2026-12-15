"""Isolated CPU checks, no optimizer, no sampled trajectory and no evaluation data."""
from pathlib import Path
import os,json,sys,time,traceback,gc
import torch
from transformers import AutoModelForCausalLM,AutoModel,AutoTokenizer
import pyarrow as pa,pyarrow.parquet as pq
from types import SimpleNamespace as NS
import faiss,numpy as np
assert not torch.cuda.is_available()
b=Path(os.environ['b'])
base=Path(os.environ['base'])
root=b/'data/searchr1_wiki18_e5'
result=dict(job=os.environ['SLURM_JOB_ID'],device='cpu')
model=json.loads((base/'deliver/CHECKS/compat.json').read_bytes())['model']
def policy():
    tok=AutoTokenizer.from_pretrained(model,local_files_only=True)
    with torch.inference_mode():
        t=time.monotonic()
        net=AutoModelForCausalLM.from_pretrained(model,local_files_only=True,dtype='auto',trust_remote_code=False).eval()
        result['cpu_policy_load_seconds']=time.monotonic()-t
        result['policy_class']=type(net).__name__
        result['policy_dtype']=str(next(net.parameters()).dtype)
        result['policy_parameters']=sum(x.numel() for x in net.parameters())
        for name in ('CW-GRPO','verl-agent','Search-R1-for-DeepRAG'):
            # Prompt field only
            batch=next(pq.ParquetFile(base/'private'/name/'train.parquet').iter_batches(batch_size=32,columns=['prompt']))
            assert batch.num_rows==32
            ids=[tok.apply_chat_template(x['prompt'],add_generation_prompt=True,tokenize=True,return_dict=False) for x in batch.to_pylist()]
            result[name]={'n':len(ids),'max_tokens':max(map(len,ids))}
            x=torch.tensor([ids[0]])
            y=net(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False,logits_to_keep=1)
            assert torch.isfinite(y.logits).all()
            result[name]['finite_forward']=True
def retrieve():
    # A train-only column projection. No question, hit or identifier in log.
    import pyarrow.json as pj
    schema=pa.schema([('question',pa.string())])
    queries=pj.read_json(b/'data/musique_ans_v1.0/musique_ans_v1.0_train.jsonl',parse_options=pj.ParseOptions(explicit_schema=schema,unexpected_field_behavior='ignore'))['question'][:32].to_pylist()
    enc=AutoModel.from_pretrained(root/'e5-base-v2',local_files_only=True).eval()
    tok=AutoTokenizer.from_pretrained(root/'e5-base-v2',local_files_only=True)
    inp=tok(['query: '+q for q in queries],padding=True,truncation=True,max_length=256,return_tensors='pt')
    with torch.inference_mode():
        h=enc(**inp).last_hidden_state
        mask=inp['attention_mask']
        v=torch.nn.functional.normalize(h.masked_fill(~mask[...,None].bool(),0.).sum(1)/mask.sum(1)[:,None],dim=-1)
    vec=v.cpu().numpy().astype('float32',order='C')
    faiss.omp_set_num_threads(4)
    t=time.monotonic()
    index=faiss.read_index(str(root/'e5_Flat.index'))
    result['cpu_index_load_seconds']=time.monotonic()-t
    meta=json.loads((root/'CORPUS_CACHE_READY.json').read_bytes())
    assert index.d==vec.shape[1] and index.ntotal==meta['documents']
    t=time.monotonic()
    scores,idx=index.search(vec,3)
    result['cpu_search_seconds']=time.monotonic()-t
    assert np.isfinite(scores).all() and idx.shape==(32,3) and idx.min()>=0
    docs={}
    offset=0
    for part in meta['cache_files']:
        path=Path(part['filename'])
        assert path.is_relative_to(root/'cache') and path.suffix=='.arrow'
        with pa.memory_map(str(path),'r') as data:
            table=pa.ipc.open_stream(data).read_all()
            for i in set(idx.flatten().tolist()):
                if offset<=i<offset+len(table):
                    doc=table.slice(i-offset,1).to_pylist()[0]
                    assert doc['contents'].strip() and str(doc['id'])
                    docs[i]=doc
            offset+=len(table)
    assert offset==index.ntotal
    reply=[[dict(document=docs[int(i)],score=float(s)) for i,s in zip(row,sr)] for row,sr in zip(idx,scores)]
    sys.path.insert(0,str(base/'deliver/CODE'))
    from wiki18 import Wiki18
    obj=Wiki18('http://127.0.0.1:8000/retrieve')
    obj.fetch=lambda q,k:dict(result=reply)
    _,texts=obj.retrieve(queries,topk=3)
    assert texts.shape==(32,3)
    result.update(index_size=index.ntotal,dimensions=index.d,returned=texts.size,queries=len(queries),topk=3)
for fn in (policy,retrieve):
    try:
        fn()
        result[fn.__name__]='pass'
    except Exception:
        result[fn.__name__]='failed'
        traceback.print_exc()
    gc.collect()
    Path('LOGS/assets.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result,flush=True)
if 'failed' in result.values():sys.exit(1)
