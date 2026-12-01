"""Verify a short real completion on each temporary R46 endpoint."""
import json, os, re, sys
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request

root=Path(sys.argv[1])
urls=sys.argv[2:]
assert len(urls)==2
opener=build_opener(ProxyHandler({}))
replicas=[]
for address in urls:
    with opener.open(address+'/v1/models',timeout=10) as r:
        assert any(x['id']=='Qwen3.8-27B' and x['max_model_len']==98304 for x in json.load(r)['data'])
    payload=dict(model='Qwen3.8-27B',messages=[dict(role='user',content='Return only the JSON object {"ok":true}.')],
        temperature=.6,top_p=.95,max_tokens=1024,chat_template_kwargs={'enable_thinking':True},
        cache_salt='r46-service-health')
    req=Request(address+'/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with opener.open(req,timeout=120) as r:
        out=json.load(r)
    result=out['choices'][0]
    assert result['finish_reason']=='stop' and json.loads(re.search(r'\{[\s\S]*\}',result['message']['content'])[0])=={'ok':True}
    replicas.append(dict(url=address+'/v1',context=98304,model=out['model'],finish_reason='stop'))
path=root/'RESIDENT_READY_R46.json'
part=path.with_suffix('.part')
part.write_text(json.dumps(dict(job=os.environ['SLURM_JOB_ID'],step=os.environ['SLURM_STEP_ID'],
    tp=2,enable_thinking=True,temperature=.6,top_p=.95,replicas=replicas),indent=2)+'\n',encoding='utf-8')
part.replace(path)
print('R46 endpoint completion smoke 2/2',flush=True)

