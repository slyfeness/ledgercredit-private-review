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
A4=R.parent/'chain-m2ind-n-a4-20261212'
arms={'C1':1,'C2':2,'C4':4,'C4-Think':4}
def traj(tid):
    import m2ind as m
    return m.load_traj(A1/'inputs',tid)
def init():
    assert not (R/'runtime').exists()
    assert gitblob(A4/'SHA256SUMS')=='c01ce0b4ffeea1355fc421ee3e0a5862ae6d0e4c'
    for row in (A4/'SHA256SUMS').read_text().splitlines():
        h,n=row.split('  ',1)
        assert sha(A4/n)==h,n
    for name,h in read(A4/'FREEZE.json').items():assert sha(A4/name)==h
    for n in 'm2ind.py narr44.py stage_chain.py run_m2ind.py service_backend_m2ind.py serve_m2ind.sh batch.sh smoke_m2ind.py'.split():shutil.copyfile(A4/n,R/n)
    client=(A4/'request_m2ind.py').read_text().replace("'enable_thinking': True","'enable_thinking': self.spec['think']",1).replace('def tokenize(relay, replica, messages):','def tokenize(relay, replica, messages, think):').replace("'enable_thinking': True","'enable_thinking': think").replace('replica, job.messages)','replica, job.messages, job.spec["think"])')
    (R/'request_m2ind.py').write_text(client)
    import m2ind as m
    from request_m2ind import Job
    spec=(R/'INSTRUCTION.md').read_text()
    parts=re.split(r'(?m)^### [0-3]\. [^\n]*\n\n',spec.split('——以上为完整指定 Prompt——')[0])[1:]
    assert len(parts)==4
    prompts={}
    for i,c in enumerate([1,2,4],1):
        prompts[c]=parts[0].strip()+'\n\n'+parts[i].strip()
        (R/f'PROMPT_C{c}.md').write_text(prompts[c])
    orig={(j['pass'],j['job_id']):j for p in (A0,A1) for j in jobs(p)}
    reuse=read(A4/'REUSED.json')
    for n,h in reuse.items():
        src=A1/'C4' if n.endswith('_c4') else A0
        assert sha(src/'RAW_M2IND'/(n+'.json'))==h
    assert len(reuse)==1028
    seen=set()
    baseline={}
    for arm,c in arms.items():
        d=R/arm
        d.mkdir(exist_ok=True)
        calls=[]
        for ps in ['pass1','pass2']:
            for tid in m.CASES:
                tr=traj(tid)
                needs=m.load_needs(A1/'NEEDS_REF',tid)
                for k,stage in enumerate(tr['stages'],1):
                    j=m.make_spec(prompts,tr,needs,ps,c,k)
                    o=orig[ps,j['job_id']]
                    assert o['skip']==j['skip']
                    if j['skip']:
                        assert c==4
                    else:
                        raw,x=m.fragment(tr,c,k)
                        user=m.HEAD.format(question=tr['question'],needs=m.N.needs_text(needs),where=x['where'],text=raw)
                        assert j['messages'][1]['content']==user+m.ASK[c]==o['messages'][1]['content']
                        j['messages'][1]['content']=user
                        j.update(think=arm=='C4-Think',config='A5-'+arm,salt='a5-'+arm+'-'+j['salt'])
                        assert j['salt'] not in seen
                        seen.add(j['salt'])
                        payload=Job(j,None).payload(1000)
                        assert payload['messages'][0]['content']==prompts[c] and payload['chat_template_kwargs']['enable_thinking']==j['think']
                        if c==4:
                            if j['think']:assert j['messages']==baseline[ps,j['job_id']]
                            else:baseline[ps,j['job_id']]=j['messages']
                    calls.append(j)
        assert len(calls)==346 and sum(j['skip'] for j in calls)==(10 if c==4 else 0)
        (d/'JOBS.jsonl').write_text(''.join(json.dumps(j,ensure_ascii=False)+'\n' for j in calls))
    assert len(seen)==1364
    conf=read(A4/'PREPARED.json')
    write(R/'PREPARED.json',dict(base='fbfe515ccbd4521647b0e599a58a777be48fda5e',base_manifest=sha(A4/'SHA256SUMS'),reuse='A4-C3-Think',calls=len(seen),arms={a:dict(conf['model'],thinking=a.endswith('Think'),enable_thinking=a.endswith('Think'),calls=336 if c==4 else 346) for a,c in arms.items()},request_seed=None,salt='independent arm and pass',retry=0,budget='98304 - rendered tokens',system='verbatim common body + blank line + column body',user='unchanged question, needs, position, fragment, no legacy ASK'))
    print('Base manifest verified. Prompts and input boundaries verified. 1364 requests. 10 skips per C4. Independent salts.')
if __name__=='__main__':init()
