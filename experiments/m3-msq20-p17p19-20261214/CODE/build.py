import hashlib,re,json,os
from pathlib import Path as P
from collections import Counter
os.umask(0o077)
def sha(b):return hashlib.sha256(b).hexdigest()
pat=re.compile(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')
files={'PROMPT_M3_PILOT17.md':'efeab219c755fddf2abb7d5d0aa2c1069e53babfcf7f628bd41b3efcf2bfde42','PROMPT_M3_PILOT19.md':'d1d973ed79affe169a2df461b68aad2f344822f762213827896f9b550853bc64','INPUTS_SHA256SUMS.txt':'499e442b5440fccac573ac47abc1082a67b2bc01c97abde755d555ce292e41a4'}
def read(p):return json.loads(P(p).read_bytes())
def save(p,v):
    p=P(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def sig(v):return sha(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
BASE=P('../m3-pilot-19-20261214')
COMMIT='a3a882b6bc6ef1528a63a129514d1d9245a0b29e'
sources={'Pilot19':COMMIT,'MSQ20':'44ca3bf63ae2f64b7727ef04c5ae8d1bc691bea9'}
def verified(n):
    assert n=='CONFIG.json'
    b=(BASE/n).read_bytes()
    assert sha(b)=='223a8c243bf2a9dcc8b1215a38dcf95b1f2154551e7215e7cbe7684897fac39d'
    return b.decode()
groups=('M17-1','M17-2','M19-1','M19-2')
temps=dict.fromkeys(groups,.6)
salts={g:'m3-msq20-p17p19-20261214-'+g for g in groups}
logs=[f'MSQ20_{i:02}' for i in range(1,21)]
def keys(g):return logs
def arms(k):return groups
def system(g):
    n='PROMPT_M3_PILOT'+g[1:3]+'.md'
    b=P(n).read_bytes()
    assert sha(b)==files[n]
    return b.removesuffix(b'\n').decode()
def user(k):
    assert k in logs
    return P('INPUTS',k+'.md').read_bytes().decode()
def prompt(k,g):
    return [dict(role='system',content=system(g)),dict(role='user',content=user(k))]
def route(k,g):
    return logs.index(k)%2 ^ int(g.endswith('-2'))
def audit(k):
    return dict(user=sha(user(k).encode()),messages={g:sig(prompt(k,g)) for g in groups},replica={g:route(k,g) for g in groups})
def payload(k,g,nt):
    assert 0<nt<98304
    return dict(model='Qwen3.8-27B',messages=prompt(k,g),chat_template_kwargs={'enable_thinking':True},temperature=.6,top_p=.95,max_tokens=98304-nt,return_token_ids=True,cache_salt=salts[g])
def recheck():
    for n,h in files.items():
        b=P(n).read_bytes()
        assert sha(b)==h and not pat.search(b)
    sums=P('INPUTS_SHA256SUMS.txt').read_bytes()
    items={s.split('*')[1]:s[:64] for s in sums.decode().splitlines()}
    assert set(items)=={k+'.md' for k in logs} and len(sums.splitlines())==20
    for k in logs:
        v=user(k).encode()
        assert v and not pat.search(v) and sha(v)==items[k+'.md']
    code={'driver.py':'45a02c943ffdcace2a1a27ff5800694d46933501a978b80f4259ae972285a1a7','parse.py':'88aa041bd2961294aba7a935c08392a26a603f3f57ceb4f09f73ff29129825fa','service_backend_m2ind.py':'8190912d2ad5eb0b6c2e85b8f86beeb88487a61c3cae66511515e3383b767916'}
    for n,h in code.items():assert sha(P(n).read_bytes())==h,n
    for n in ['batch.sh','serve_sep.sh','smoke_m2ind.py']:
        assert (BASE/n).read_bytes()==P(n).read_bytes()
    return dict(sources=sources,files=files,system_sha256={g:sha(system(g).encode()) for g in groups},code=code,inputs=items)
if __name__=='__main__':
    a=recheck()
    assert len(set(salts.values()))==4 and Counter(route(k,g) for g in groups for k in logs)=={0:40,1:40}
    seal={k:audit(k) for k in logs}
    for k in logs:
        for pair in [groups[:2],groups[2:]]:
            x,y=[payload(k,g,100) for g in pair]
            assert x.pop('cache_salt')!=y.pop('cache_salt') and x==y
            assert not pat.search(json.dumps(x,ensure_ascii=False).encode())
    for n in P('.').glob('*.py'):
        b=n.read_bytes()
        compile(b,n.name,'exec')
        assert not pat.search(b)
    save('MESSAGE_SEAL.json',seal)
    save('INPUT_AUDIT.json',a)
    print('PASS 20 inputs, 2 prompts, 80 requests, 4 salts, 40/40, parser, driver and launcher, secrets zero')

