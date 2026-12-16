from pathlib import Path
import json,re,hashlib,shutil,os
root=Path.cwd()
out=root/'delivery/SPEED_V2/GPU_GO2_DIAG'
def cp(src,dest):
    dest=out/dest
    dest.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(src,dest)
def save(file,obj):
    (out/file).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def load(file):
    return json.loads(Path(file).read_text())
for path in Path('code').iterdir():
    if path.name=='hf'+'_score.py':continue
    if path.suffix in ['.sh','.py','.yaml']:cp(path,Path('CODE')/path.name)
for name in ['DIAGNOSTIC.patch','TEACHER.patch','POOL.patch','HASHES.md','ALIGNMENT.json','ENV/search.sha256','ENV/31a3512e.sha256']:
    cp('proof/'+name,name)
for name in ['allocation.txt','progress','idle.txt']:
    cp('log/'+name,'LOGS/'+name)
cp('data/selection.json','selection.json')
for name in ['D-dtypes.json','E-dtypes.json']:
    cp('data/'+name,'CONFIG/'+name)
sel=load('data/selection.json')
for k in sel['selected']:
    for suffix in ['pt','audit.json','B_on.pt','B_off.pt','D.pt','E.pt']:
        path=Path(f'data/{k}.{suffix}')
        cp(path,Path('TENSORS')/path.name)
for nr in [0,1]:
    cp(f'cases/C/runtime-rank{nr}.json',f'CONFIG/C-runtime-rank{nr}.json')
fields='random_seed context_length load_format dtype mem_fraction_static max_running_requests tp_size page_size kv_cache_dtype attention_backend mamba_backend mamba_ssm_dtype mamba_scheduler_strategy mamba_track_interval mamba_full_memory_ratio disable_overlap_schedule max_mamba_cache_size linear_attn_backend linear_attn_decode_backend linear_attn_prefill_backend disable_radix_cache chunked_prefill_size cuda_graph_max_bs sampling_backend'.split()
def args(log):
    result=[]
    for line in log.open(errors='replace'):
        if 'server_args=ServerArgs(' not in line:continue
        r={}
        for field in fields:
            match=re.search(r'\b'+field+r'=([^, ]+)',line)
            if match:r[field]=match[1].strip("'")
        result.append(r)
    return sorted(result,key=lambda r:int(r['random_seed']))
prev=Path(os.environ['a'])
cfg={'before':args(prev/'train.raw')}
for case in ['A01','A23','C','B']:
    here=Path('cases')/case
    cp(here/'RESOLVED_CONFIG.yaml',f'CONFIG/{case}.yaml')
    cp(here/'input-check.json',f'CONFIG/{case}-input.json')
    latest=max(here.glob('train-*.log'),key=lambda x:x.stat().st_mtime)
    cfg[case]=args(latest)
    assert len(cfg[case])==2
assert sorted(x['random_seed'] for x in cfg['before'])==sorted(x['random_seed'] for tag in ['A01','A23'] for x in cfg[tag])
assert set(x['disable_radix_cache'] for x in cfg['B'])=={'True','False'}
for tag in cfg:
    for r in cfg[tag]:
        assert {k:v for k,v in r.items() if k not in ('disable_radix_cache','random_seed','max_mamba_cache_size')}=={k:v for k,v in cfg['before'][0].items() if k not in ('disable_radix_cache','random_seed','max_mamba_cache_size')}
assert all(x['max_mamba_cache_size']==('93' if x['disable_radix_cache']=='True' else 'None') for x in cfg['B'])
save('CONFIG/engine.json',cfg)
print('SETUP_OK')
