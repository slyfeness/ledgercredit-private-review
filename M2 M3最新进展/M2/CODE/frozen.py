"""Offline bindings for the frozen M2 implementation. No server imports are executed."""
import os, sys, uuid, json, hashlib
from pathlib import Path
from collections import Counter
from types import ModuleType
import m2ind as m
from request_m2ind import Job
from service_backend_m2ind import read,digest
from rules import schedule,assemble,structure_all
CODE=Path(__file__).resolve().parent
HOME=CODE.parent
FIX=HOME/'FIXTURE'
def load(name): return read(FIX/name)
def canon(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def no_salt(q):return {k:v for k,v in q.items() if k!='cache_salt'}
def systems():
    cols=read(HOME/'CONFIG_M2_V1.json')['columns']
    return {int(k[1]):(HOME/'PROMPTS'/v['prompt']).read_bytes().decode() for k,v in cols.items()}
def build(ps,salt):
    lengths=load('LENGTHS.json')
    prompts=systems()
    jobs={};skips={};tr={}
    for tid in m.CASES:
        traj=m.load_traj(FIX/'inputs',tid)
        tr[tid]=traj
        needs=m.load_needs(FIX/'NEEDS_REF',tid)
        for k in range(1,len(traj['stages'])+1):
            for c in range(1,5):
                j=m.make_spec(prompts,traj,needs,ps,c,k)
                key=j['job_id']
                if j['skip']:
                    assert c==4
                    skips[ps+'/'+key]=j
                    continue
                if c!=3:
                    raw,x=m.fragment(traj,c,k)
                    user=m.HEAD.format(question=traj['question'],needs=m.N.needs_text(needs),where=x['where'],text=raw)
                    assert j['messages'][1]['content']==user+m.ASK[c]
                    j['messages'][1]['content']=user
                j.update(think=c>=3,salt=salt,budget={3:4096,4:1024}.get(c))
                job=(Job if c>=3 else A5Job)(j,None)
                t=lengths[job.id]
                request=job.payload(t)
                jobs[key]=dict(job_id=key,pass_id=ps,rows=j['rows'],tid=tid,input_tokens=t,request=request,messages_sha256=m.messages_sha(request['messages']))
    assert len(skips)==5 and len(jobs)==687
    return jobs,skips,tr
from a5_request import Job as A5Job
def order(jobs):
    return [a['job_id'] for a in sorted(jobs.values(),key=schedule)]
def verify(ps,jobs):
    target=load('REQUEST_HASHES.json')[ps]
    assert set(target)==set(jobs)
    counts=Counter()
    for key,a in jobs.items():
        q=a['request'];c=int(key[-1])
        assert a['messages_sha256']==target[key]['messages_sha256'],(ps,key,'messages mismatch')
        assert canon(no_salt(q))==target[key]['payload_except_salt'],(ps,key,'field mismatch')
        assert 'seed' not in q and q['temperature']==.6 and q['top_p']==.95
        assert q['max_tokens']==98304-a['input_tokens']
        assert q['chat_template_kwargs']=={'enable_thinking':c>=3}
        assert q.get('thinking_token_budget')=={3:4096,4:1024}.get(c)
        assert q['model']=='Qwen3.8-27B'
        if ps=='pass1':
            raw=FIX/target[key]['path']
            assert digest(raw)==target[key]['raw_sha256']
            row=read(raw)
            assert no_salt(q)==no_salt(row['request']) and row['usage']['prompt_tokens']==a['input_tokens']
        counts['C'+str(c)]+=1
    assert len({x['request']['cache_salt'] for x in jobs.values()})==1
    assert counts==dict(C1=173,C2=173,C3=173,C4=168)
    return counts
