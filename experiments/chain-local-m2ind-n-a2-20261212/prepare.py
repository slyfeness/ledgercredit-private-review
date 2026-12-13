from pathlib import Path
import hashlib,shutil,json,sys
from c3 import test
R=Path.cwd()
A1=R.parent/'chain-m2ind-n-a1-20261212'
A0=R.parent/'chain-nothink-20261212'/'A'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def jobs(p):return [json.loads(s) for s in (p/'JOBS.jsonl').read_text().splitlines()]
def prepare():
    test()
    for base,expected in [(A1,'96fb1c619bb17a74fa0eee88e3e004128606dcd826f8eae0f227e43dae533c07'),(A0,'7da2ad164fb67a878e21928ae32007f97d3a943c168576412cbe2bb230d319c3')]:
        assert sha(base/'SHA256SUMS')==expected,sha(base/'SHA256SUMS')
        for l in (base/'SHA256SUMS').read_text().splitlines():
            h,n=l.split('  ',1)
            assert sha(base/n)==h,n
    for n,h in read(A1/'FREEZE.json').items():assert sha(A1/n)==h,n
    for n in 'serve_m2ind.sh smoke_m2ind.py request_m2ind.py service_backend_m2ind.py run_m2ind.py m2ind.py narr44.py stage_chain.py'.split():
        shutil.copyfile(A1/n,R/n)
    sys.path.insert(0,str(A1))
    import m2ind as m
    sys.path.pop(0)
    base=jobs(A0)
    assert base==m.all_specs(A1/'inputs',A1/'NEEDS_REF',['pass1','pass2'])
    prompt=(R/'prompt_src.md').read_text().removesuffix('\n')
    p=R/'PROMPT_A2_C3.md'
    p.write_text(prompt)
    assert not any(x in prompt for x in ('涉及对象：','对应原文片段：','需求归属：','最多','至少','材料实际表达的具体事实：'))
    batch=[]
    for j in jobs(A1):
        if j['column']!=3:continue
        ref=read(A1/'C3'/'RAW_M2IND'/j['pass']/(j['job_id']+'.json'))
        assert ref['request']['messages']==j['messages'] and len(j['messages'])==2
        a0=next(x for x in base if (x['pass'],x['job_id'])==(j['pass'],j['job_id']))
        assert a0['messages'][1]==j['messages'][1]
        j.update(config='A2-C3',salt='a2-'+j['salt'])
        j['messages'][0]=dict(role='system',content=prompt)
        batch.append(j)
    assert len(batch)==len({x['salt'] for x in batch})==346 and len({x['job_id'] for x in batch})==173
    assert all(a['messages']==b['messages'] for a,b in zip(batch[:173],batch[173:]))
    (R/'JOBS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in batch))
    src=(A1/'drive_a1.py').read_text().replace('from design import','from prepare import')
    src=src[:src.index('if not (root/')] + src[src.index("print('ready'"):]
    src=src.replace('for column in (3,4):','for column in (3,):').replace('suffix=',"""assert len(jobs)==346 and all(j['column']==3 and j['messages'][0]==dict(role='system',content=(root/'PROMPT_A2_C3.md').read_text()) for j in jobs)
suffix=""")
    (R/'drive.py').write_text(src)
    (R/'batch.sh').write_text((A1/'batch_a1.sh').read_text().replace('drive_a1.py','drive.py'))
    req=R/'request_m2ind.py'
    req.write_text(req.read_text().replace('range(1, 5)','range(1, 2)').replace('attempt == 4','attempt == 1'))
    import request_m2ind as reqmod
    for j in batch:
        pp=reqmod.Job(j,None).payload(1000)
        assert pp['messages'][0]['content']==prompt and pp['chat_template_kwargs']=={'enable_thinking':False} and pp['max_tokens']==97304
    write(R/'PREPARED.json',dict(base='0ca9c51d228d8b502abd293ec119116b4c8c8cb6',source_manifests=[sha(x/'SHA256SUMS') for x in (A1,A0)],calls=346,user_identical=346,model=read(A1/'PREPARED.json')['model'],temperature=.6,top_p=.95,thinking=False,concurrency_per_replica=16,replicas=2,tp=2,mtp=2,cuda_graph=512,max_tokens='98304 - prompt_tokens',retry=0,prompt_sha256=sha(p),reuse={'C1':'A0','C2':'A0','C4':'A1-C4'}))
    write(R/'FREEZE.json',{p.name:sha(p) for p in R.iterdir() if p.is_file() and p.suffix in ('.md','.py','.sh','.json','.jsonl') and p.name!='FREEZE.json'})
    print('ALL TESTS PASSED',len(batch),sha(p))
if __name__=='__main__':prepare()
