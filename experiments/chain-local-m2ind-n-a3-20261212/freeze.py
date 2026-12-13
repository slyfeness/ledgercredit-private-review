from prepare import *
import os,datetime,runpy
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
assert not (R/'runtime').exists()
assert sha(R/'PROPOSITIONS.json')=='9f45e32a11cd7444905356bbc57e6f546ccc7b4b5c19afd2476eb08f5286d90e'
runpy.run_path('post.py',run_name='__main__')
for f in ['m2ind.py','c3.py','post.py','serve_m2ind.sh','run_m2ind.py','PROMPT_A2_C3.md']:assert sha(A2/f)==sha(R/f)
shutil.copyfile(A2/'batch.sh',R/'batch.sh')
(R/'request_m2ind.py').write_text((A2/'request_m2ind.py').read_text().replace('temperature=0.6',"temperature=self.spec['temperature']"))
(R/'smoke_m2ind.py').write_text((A2/'smoke_m2ind.py').read_text().replace('temperature=.6','temperatures=[.2,0.]'))
drive=(A2/'drive.py').read_text().replace("root/'JOBS.jsonl'","root/'Low/JOBS.jsonl'").replace("for column in (3,):\n    key=f'C{column}'\n    dst=root/key", """assert budgets==read(root/'BASE_BUDGETS.json')
for key,temp in [('Low',.2),('Greedy',0.)]:
    column=3
    jobs=[r.json.loads(x) for x in (root/key/'JOBS.jsonl').read_text().splitlines()]
    dst=root/key/'C3'""").replace("assert a['request']['max_tokens']", "assert a['request']['temperature']==temp and a['request']['top_p']==.95\n        assert a['request']['max_tokens']")
assert 'Greedy' in drive
(R/'drive.py').write_text(drive)
shutil.copyfile(A2/'BUDGETS.json',R/'BASE_BUDGETS.json')
from request_m2ind import Job
from vllm.entrypoints.openai.chat_completion.protocol import ChatCompletionRequest
from importlib.metadata import version
assert version('vllm')=='0.19.1'
seen=set()
base=jobs(A2)
assert len(base)==346
sp={}
for key,temp in [('Low',.2),('Greedy',0.)]:
    dst=R/key
    dst.mkdir(exist_ok=True)
    with (dst/'JOBS.jsonl').open('w') as out:
        for j in base:
            assert not j['skip'] and j['messages'][0]['content']==(R/'PROMPT_A2_C3.md').read_text()
            old=read(A2/'C3/RAW_M2IND'/j['pass']/(j['job_id']+'.json'))['request']
            spec=dict(j,salt='a3-'+key+'-'+j['salt'],temperature=temp,config='A3-C3-'+key)
            data=Job(spec,None).payload(98304-old['max_tokens'])
            assert old['temperature']==.6 and data==dict(old,temperature=temp,cache_salt=spec['salt'])
            assert not data['chat_template_kwargs']['enable_thinking'] and data['top_p']==.95 and 'seed' not in data
            assert spec['salt'] not in seen
            seen.add(spec['salt'])
            s=ChatCompletionRequest.model_validate(data).to_sampling_params(max_tokens=data['max_tokens'],default_sampling_params={})
            assert s.sampling_type.name==('GREEDY' if not temp else 'RANDOM') and s.temperature==temp
            sp[key]=dict(requests=346,type=s.sampling_type.name,temperature=s.temperature,top_p=s.top_p,top_k=s.top_k,seed=s.seed)
            print(json.dumps(spec,ensure_ascii=False),file=out)
p=read(A2/'PREPARED.json')
write(R/'PREPARED.json',dict(base='fa5e7c02ae2b6f2026f8ae29688d1543b74bd5a8',calls=len(seen),vllm=version('vllm'),effective=sp,model=dict(p['model'],temperature=[.2,0.]),max_tokens=p['max_tokens'],reuse=p['reuse'],prompt_sha256=p['prompt_sha256'],frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
files='prepare.py freeze_probes.py targets.txt PROPOSITIONS.json PROTOCOL.md freeze.py run_m2ind.py drive.py request_m2ind.py service_backend_m2ind.py batch.sh serve_m2ind.sh smoke_m2ind.py m2ind.py stage_chain.py narr44.py c3.py post.py BASE_BUDGETS.json PROMPT_A2_C3.md PREPARED.json Low/JOBS.jsonl Greedy/JOBS.jsonl'.split()
write(R/'FREEZE.json',{n:sha(R/n) for n in files})
print('PASS',len(seen),sp)
