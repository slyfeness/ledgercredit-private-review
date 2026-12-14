import hashlib,re,json,os,subprocess
from pathlib import Path as P
from collections import Counter
os.umask(0o077)
def sha(b):return hashlib.sha256(b).hexdigest()
pat=re.compile(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')
files={'PROMPT_M3_PILOT20.md':'31dedfbd1a64742a43317b6a0c498c8e53828e55ac87a8d66640ab63cb7aba9a','PROMPT_DIFF_P19_P20.txt':'758a9310f7206e00488cb6f89c36b0aed41d7b1f8093146653c87683aa13dfb5'}
def read(p):return json.loads(P(p).read_bytes())
def save(p,v):
    p=P(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def sig(v):return sha(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
BASE=P('../m3-pilot-19-20261214')
BC=P('../m3-bcpnew20-20261214')
C=P('../m3-pilot-11-20261213')
COMMIT='a3a882b6bc6ef1528a63a129514d1d9245a0b29e'
sources={'Pilot19':COMMIT,'Pilot11':'174db31b429ee2ab0ce4b1c1f21b0de2b0a4a4c1','BCPNEW20':'ecc010cdd0d69e56c5803bfa853bc933739362e7'}
manifest={BASE:'d26ac644c4b7a10339fec67b1a40caf97f0a6e6fead1ab6532708295edafce60',C:'31e758d6c6d95a6fdb319c6f6c827bf3e1d0106956b0b57d63e6ce52196e39d0',BC:'4778b799dc6ad846c69be7eaee38e0d658d9532ed51306d63ff367e14cf5bcb6'}
hs={}
for d,h in manifest.items():
    b=(d/'SHA256SUMS').read_bytes()
    assert sha(b)==h
    hs[d]={r[66:]:r[:64] for r in b.decode().splitlines()}
def verified(n,d=BASE):
    b=(d/n).read_bytes()
    assert sha(b)==hs[d][n],n
    return b.decode()
groups=('B20-1','B20-2','C20-1','C20-2')
temps=dict.fromkeys(groups,.6)
salts={g:'m3-pilot-20-20261214-'+g for g in groups}
bkeys=[f'BCPNEW20_{i:02}' for i in range(1,21)]
ckeys=[f'new20c_{i:02}' for i in range(1,21)]
logs=bkeys+ckeys
def keys(g):return bkeys if g[0]=='B' else ckeys
def arms(k):return groups[:2] if k in bkeys else groups[2:]
def system():
    b=P('PROMPT_M3_PILOT20.md').read_bytes()
    assert sha(b)==files['PROMPT_M3_PILOT20.md']
    return b.removesuffix(b'\n').decode()
def user(k):
    assert k in logs
    n='INPUTS/'+k+'.md'
    return P(n).read_bytes().decode() if k in bkeys else verified(n,C)
def prompt(k,g):
    assert k in keys(g)
    return [dict(role='system',content=system()),dict(role='user',content=user(k))]
def route(k,g):
    return keys(g).index(k)%2 ^ int(g.endswith('-2'))
def audit(k):
    return dict(user=sha(user(k).encode()),messages={g:sig(prompt(k,g)) for g in arms(k)},replica={g:route(k,g) for g in arms(k)})
def payload(k,g,nt):
    assert 0<nt<98304
    return dict(model='Qwen3.8-27B',messages=prompt(k,g),chat_template_kwargs={'enable_thinking':True},temperature=.6,top_p=.95,max_tokens=98304-nt,return_token_ids=True,cache_salt=salts[g])
def recheck():
    for n,h in files.items():
        b=P(n).read_bytes()
        assert sha(b)==h and not pat.search(b)
    old=verified('PROMPT_M3_PILOT19.md')
    assert sha(old.encode())=='d1d973ed79affe169a2df461b68aad2f344822f762213827896f9b550853bc64'
    diff=subprocess.run(['diff',str(BASE/'PROMPT_M3_PILOT19.md'),'PROMPT_M3_PILOT20.md'],stdout=subprocess.PIPE)
    assert diff.returncode==1 and diff.stdout==P('PROMPT_DIFF_P19_P20.txt').read_bytes()
    sums=P('INPUTS_SHA256SUMS.txt').read_bytes()
    assert sums==verified('INPUTS_SHA256SUMS.txt',BC).encode()
    items={s.split('*')[1]:s[:64] for s in sums.decode().splitlines()}
    assert set(items)=={k+'.md' for k in bkeys}
    loc=json.loads(verified('LOCATIONS.json',C))
    assert set(loc)==set(ckeys)
    assert P('LOCATIONS.json').read_bytes()==verified('LOCATIONS.json',C).encode()
    for k in logs:
        v=user(k).encode()
        assert len(v) and not pat.search(v)
        if k in bkeys:
            assert sha(v)==items[k+'.md'] and v==verified('INPUTS/'+k+'.md',BC).encode()
            origin,prev=BASE,['B19-1','B19-2']
        else:
            assert sha(v)==loc[k]['input_sha']
            origin,prev=BASE,['C19-1','C19-2']
        for g in prev:
            q=json.loads(verified(f'REQUESTS/{g}/{k}.json',origin))
            assert q['messages'][0]==dict(role='system',content=old.removesuffix('\n'))
            assert len(q['messages'])==2 and q['messages'][1]==dict(role='user',content=v.decode())
            assert q['messages'][1]['content'].encode()==v
            assert dict(q,messages=prompt(k,arms(k)[0]),cache_salt=salts[arms(k)[0]])==payload(k,arms(k)[0],98304-q['max_tokens'])
    code={}
    for n in ['stage.py','mapping.py','final_stage.py','split.py','parse.py','service_backend_m2ind.py','driver.py','verify.py']:
        code[n]=sha(P(n).read_bytes())
        assert code[n]==hs[BASE]['CODE/'+n]
    for n in ['batch.sh','serve_sep.sh','smoke_m2ind.py']:
        assert (BASE/n).read_bytes()==P(n).read_bytes()
    return dict(sources=sources,files=files,system_sha256=sha(system().encode()),diff_exact=True,code=code,B19_user_matches=40,C19_user_matches=40,
        BCPNEW20_judge_only_outside_train={'BCPNEW20_09':78,'BCPNEW20_16':92,'BCPNEW20_17':317},locations_sha256=hs[C]['LOCATIONS.json'])
if __name__=='__main__':
    a=recheck()
    assert len(set(salts.values()))==4 and Counter(route(k,g) for g in groups for k in keys(g))=={0:40,1:40}
    seal={k:audit(k) for k in logs}
    for k in logs:
        x,y=[payload(k,g,100) for g in arms(k)]
        assert x.pop('cache_salt')!=y.pop('cache_salt') and x==y
        assert not pat.search(json.dumps(x,ensure_ascii=False).encode())
    for n in P('.').glob('*.py'):
        b=n.read_bytes()
        compile(b,n.name,'exec')
        assert not pat.search(b)
    save('MESSAGE_SEAL.json',seal)
    save('INPUT_AUDIT.json',a)
    print('PASS 2 x 20 inputs, 80 prior messages, prompt and diff, 80 planned requests, 4 salts, 40/40, parser hashes, secrets zero')

