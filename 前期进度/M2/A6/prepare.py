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
A5=R.parent/'chain-m2ind-n-a5-20261212'
orig={3:A4/'C3',4:A5/'C4-Think'}
prompts={3:'PROMPT_A2_C3.md',4:'PROMPT_C4.md'}
def group(c):return [dict(j,think=True) for j in jobs(A4 if c==3 else orig[c]) if not j['skip']]
def init():
    for a,h in [(A4,'b0abc400142aa66b6273a3354bd4d45a4b377917fb85c759ac3a02c5660100f5'),(A5,'4906ea83f2e4c72690d8ac02a2aefe4ec39ea1605d87c5b1789ea8d29d7dcda7')]:
        assert sha(a/'SHA256SUMS')==h
        lines=(a/'SHA256SUMS').read_text().splitlines()
        for line in lines:
            dig,n=line.split('  ',1)
            assert sha(a/n)==dig,n
        print(a.name,len(lines),'OK',flush=True)
    for n,h in read(A5/'SEAL.json').items():assert sha(A5/n)==h,n
    for n in 'm2ind.py narr44.py stage_chain.py run_m2ind.py service_backend_m2ind.py smoke_m2ind.py parse5.py'.split():shutil.copyfile(A5/n,R/n)
    f=(A5/'request_m2ind.py').read_text().replace("cache_salt=self.spec['salt'])","cache_salt=self.spec['salt'], return_token_ids=True, **({'thinking_token_budget':self.spec['budget']} if self.spec.get('budget') else {}))")
    (R/'request_m2ind.py').write_text(f)
    (R/'serve_m2ind.sh').write_text((A5/'serve_m2ind.sh').read_text().replace('--reasoning-parser qwen3',"""--reasoning-parser qwen3 --reasoning-config '{"reasoning_start_str":"<think>","reasoning_end_str":"</think>"}'"""))
    from request_m2ind import Job
    info={}
    for c,a,h in [(3,A4,'9f5cf162699d2fc9e19252b7dc2307cd9e57c99eb77e6ff58f5ae5c21ef94899'),(4,A5,'c4e029d701d5bed27fbb19bef4ad5c541e4356518d40d0ab22d2ef769c72292f')]:
        p=prompts[c]
        assert sha(a/p)==h
        shutil.copyfile(a/p,R/p)
        g=group(c)
        assert len(g)=={3:346,4:336}[c]
        rt={t['call_id']:t['reasoning_tokens'] for t in read(orig[c]/'TOKENS.json')}
        for j in g:
            job=Job(j,None)
            row=read(orig[c]/'RAW_M2IND'/(job.id+'.json'))
            assert j['messages'][0]['content']==(R/p).read_text()
            x=job.payload(row['input_tokens']); x.pop('return_token_ids')
            assert x==row['request'],(job.id,x.keys(),row['request'].keys())
            info[job.id]=[row['input_tokens'],rt[job.id]]
        print(c,sorted([(v,k) for k,v in info.items() if k.endswith('c%d'%c)],key=lambda x:-x[0][1])[:6])
    write(R/'HISTORY.json',info)
    assert sha(A4/'PROPOSITIONS.json')=='9f45e32a11cd7444905356bbc57e6f546ccc7b4b5c19afd2476eb08f5286d90e'
    for c,a,files in [(3,A4,'PROPOSITIONS.json PROTOCOL.md JUDGMENTS_A4.tsv SPOT_PROTOCOL.json'),(4,A5,'PROBES.json PROTOCOL.md C14_REVIEW.tsv SEAL.json')]:
        d=R/f'FROZEN_C{c}';d.mkdir(exist_ok=True)
        for n in files.split():shutil.copyfile(a/n,d/n)
    print('PASS')
if __name__=='__main__':init()
