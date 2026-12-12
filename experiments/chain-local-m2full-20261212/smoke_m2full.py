"""Check loopback model metadata before the single Narr44 completion smoke."""
import json, os, sys
from pathlib import Path
from urllib.request import build_opener, ProxyHandler

root=Path(sys.argv[1])
urls=sys.argv[2:]
assert len(urls)==2
opener=build_opener(ProxyHandler({}))
replicas=[]
for address in urls:
    with opener.open(address+'/v1/models',timeout=10) as r:
        assert any(x['id']=='Qwen3.8-27B' and x['max_model_len']==98304 for x in json.load(r)['data'])
    replicas.append(dict(url=address+'/v1',context=98304,model='Qwen3.8-27B',models_ready=True))
path=root/'READY_MODELS_M2FULL.json'
part=path.with_suffix('.part')
part.write_text(json.dumps(dict(job=os.environ['SLURM_JOB_ID'],step=os.environ.get('SLURM_STEP_ID','batch'),
    tp=2,enable_thinking=True,temperature=.6,top_p=.95,replicas=replicas),indent=2)+'\n',encoding='utf-8')
part.replace(path)
print('Narr44 model metadata ready 2/2',flush=True)

