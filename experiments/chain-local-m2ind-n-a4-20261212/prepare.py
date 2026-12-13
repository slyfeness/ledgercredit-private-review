from pathlib import Path
import json,hashlib,shutil,re,sys
R=Path(__file__).resolve().parent
A2=R.parent/'chain-m2ind-n-a2-20261212'
A1=R.parent/'chain-m2ind-n-a1-20261212'
A0=R.parent/'chain-nothink-20261212'/'A'
O=R.parent/'chain-local-m2ind-20261212'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def jobs(p):return [json.loads(s) for s in (p/'JOBS.jsonl').read_text().splitlines()]
A3=R.parent/'chain-m2ind-n-a3-20261212'
def gitblob(f):
    b=f.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def init():
    import runpy
    assert not (R/'runtime').exists()
    counts={}
    for src,blob in [(A2,'db20b68820397a46d62cd0da13d1130139b5c10f'),(A3,'29cadad1975f7664a31b4837cf01680744387872')]:
        assert gitblob(src/'SHA256SUMS')==blob
        rows=(src/'SHA256SUMS').read_text().splitlines()
        for row in rows:
            h,n=row.split('  ',1)
            assert sha(src/n)==h,n
        counts[src.name]=len(rows)
    orig=''.join((R/f'O{i}.sha').read_text() for i in range(4))
    for row in orig.splitlines():
        h,n=row.split('  ',1)
        assert sha(O/n)==h,n
    assert len(orig.splitlines())==347
    print('verified',counts,len(orig.splitlines()),flush=True)
    for name,h in read(A2/'FREEZE.json').items():assert sha(A2/name)==h
    for n in 'm2ind.py narr44.py stage_chain.py c3.py post.py run_m2ind.py service_backend_m2ind.py serve_m2ind.sh batch.sh PROMPT_A2_C3.md'.split():shutil.copyfile(A2/n,R/n)
    for n in 'PROPOSITIONS.json PROTOCOL.md JUDGMENTS.tsv SPOT_PROTOCOL.json SPOT_REVIEW.tsv'.split():shutil.copyfile(A3/n,R/n)
    assert sha(R/'PROMPT_A2_C3.md')=='9f5cf162699d2fc9e19252b7dc2307cd9e57c99eb77e6ff58f5ae5c21ef94899'
    assert sha(R/'PROPOSITIONS.json')=='9f45e32a11cd7444905356bbc57e6f546ccc7b4b5c19afd2476eb08f5286d90e'
    for name in ['request_m2ind.py','smoke_m2ind.py','drive.py']:
        s=(A2/name).read_text().replace("'enable_thinking': False","'enable_thinking': True").replace("'enable_thinking':False","'enable_thinking':True").replace('enable_thinking=False','enable_thinking=True').replace("meta['enable_thinking'] is False","meta['enable_thinking'] is True")
        if name=='drive.py':
            s=s.replace(r'<think>\n\n</think>\n\n',r'<think>\n').replace("return not any((m.get('reasoning_content'),m.get('reasoning'),detail.get('reasoning_tokens'),re.search(r'</?think>',m.get('content') or '')))", "return bool(m.get('reasoning_content') or m.get('reasoning')) and not re.search(r'</?think>',m.get('content') or '')").replace('off(','separated(')
            s=s.replace("print('ready',", """from prepare import A2
for spec in jobs:
    req=read(A2/'C3/RAW_M2IND'/spec['pass']/(spec['job_id']+'.json'))['request']
    obj=Job(spec,None)
    assert obj.payload(counts[obj.id])==dict(req,chat_template_kwargs={'enable_thinking':True},max_tokens=98304-counts[obj.id],cache_salt=spec['salt'])
print('ready',""")
            s=s.replace("assert separated(item['raw_response']) and item['usage']['prompt_tokens']==n","assert item['usage']['prompt_tokens']==n\n                item['separated']=separated(item['raw_response'])")
        (R/name).write_text(s)
    for f in ['c3.py','post.py']:runpy.run_path(f,run_name='__main__')
    from request_m2ind import Job,b
    from post import parse
    fake=b.summarize_response(dict(choices=[dict(message=dict(reasoning='not evidence',content='- [8] test'),finish_reason='stop')],usage={}))
    assert fake['reasoning_content']=='not evidence' and parse(1,fake['content'],['8'])[0][0]['information']=='test'
    assert "suffix='<|im_start|>assistant\\n<think>\\n'" in (R/'drive.py').read_text()
    jobs0=jobs(A2)
    assert len(jobs0)==346
    with open('JOBS.jsonl','w') as fp:
        for j in jobs0:
            old=read(A2/'C3/RAW_M2IND'/j['pass']/(j['job_id']+'.json'))['request']
            a=dict(j,config='A4-C3-Think',salt='a4-'+j['salt'])
            assert a['column']==3 and not a['skip'] and a['messages'][0]['content']==(R/'PROMPT_A2_C3.md').read_text()
            assert Job(a,None).payload(98304-old['max_tokens'])==dict(old,chat_template_kwargs={'enable_thinking':True},cache_salt=a['salt'])
            print(json.dumps(a,ensure_ascii=False),file=fp)
    assert len({j['salt'] for j in jobs(R)})==346
    recs=read(A2/'REUSED.json')
    for name,h in recs.items():
        src=A1/'C4' if name.endswith('_c4') else A0
        assert sha(src/'RAW_M2IND'/(name+'.json'))==h
    for path in (A2/'LEDGERS').glob('*/*.json'):
        a=read(path)
        ref=read(A1/'DERIVED/COMBINED/LEDGERS'/path.parent.name/path.name)
        assert all(a[k]==ref[k] for k in ['cognition','unknowns'])
    print('OK prompt, 346 requests, 1028 reused hashes, skip rules, response isolation and account checks')
    conf=read(A2/'PREPARED.json')
    conf.update(base='fa5e7c02ae2b6f2026f8ae29688d1543b74bd5a8',original='9309ae3046bd79bfaa4293211eebf1056277d351',protocol_from='c86381314f8a7a1cf7bbaefdf8de083aea350270',thinking=True,model=dict(conf['model'],thinking=True,enable_thinking=True),request_seed=None,cache_salt_prefix='a4-')
    write(R/'PREPARED.json',conf)
    files='PREPARED.json prepare.py PROPOSITIONS.json PROTOCOL.md JUDGMENTS.tsv SPOT_PROTOCOL.json SPOT_REVIEW.tsv JOBS.jsonl c3.py post.py m2ind.py narr44.py stage_chain.py request_m2ind.py drive.py run_m2ind.py service_backend_m2ind.py serve_m2ind.sh batch.sh smoke_m2ind.py PROMPT_A2_C3.md O0.sha O1.sha O2.sha O3.sha'.split()
    write(R/'FREEZE.json',{n:sha(R/n) for n in files})
if __name__=='__main__':init()
