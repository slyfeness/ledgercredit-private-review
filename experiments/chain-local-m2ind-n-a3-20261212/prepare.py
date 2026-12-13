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
def init():
    assert sha(A2/'SHA256SUMS')=='2119ebbd8feb16ece2fa33061bc1d803333d396ab450274fb72c46d9a714890d'
    for l in (A2/'SHA256SUMS').read_text().splitlines():
        h,n=l.split('  ',1)
        assert sha(A2/n)==h,n
    for n,h in read(A2/'FREEZE.json').items():
        assert sha(A2/n)==h,n
    assert sha(A2/'PROMPT_A2_C3.md')=='9f5cf162699d2fc9e19252b7dc2307cd9e57c99eb77e6ff58f5ae5c21ef94899'
    for n in 'm2ind.py narr44.py stage_chain.py c3.py post.py run_m2ind.py service_backend_m2ind.py serve_m2ind.sh smoke_m2ind.py PROMPT_A2_C3.md'.split():shutil.copyfile(A2/n,R/n)
    write(R/'SOURCE_INDEX.local.json',{f"{j['tid'][-2:]}.{j['stage_n']}":j['messages'][1]['content'] for j in jobs(A2) if j['pass']=='pass1'})
    print('A2 OK',len(read(R/'SOURCE_INDEX.local.json')))
if __name__=='__main__':init()
