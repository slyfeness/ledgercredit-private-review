from pathlib import Path
import hashlib,json,re
def sha(b):return hashlib.sha256(b).hexdigest()
def gate(path):
    b=Path(path).read_bytes()
    data=re.findall(rb'"train"\s*:\s*(\[[0-9",\s]*\])',b)
    assert len(data)==1
    train=list(map(str,json.loads(data[0])))
    assert len(train)==len(set(train))==664
    ids='1032 1095 1218 1239 191 289 317 405 528 551 637 669 694 773 78 827 87 92 970 980'.split()
    assert len(set(ids))==20
    missing=sorted(set(ids)-set(train))
    audit=dict(split_file=str(path),sha256=sha(b),train_count=len(train),train_array_sha256=sha(data[0]),checked=ids,found=len(ids)-len(missing),missing=missing,source_commit='5691e5b265e6b0d49d5f58370465f67ce890b96f',source_directory='experiments/browsecomp-plus-100x4-20261202',scope='ID index only, train membership, no trajectory, no test shards')
    print(json.dumps(audit))
    assert sha(b)=='f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67'
    excluded={'BCPNEW20_09':'78','BCPNEW20_16':'92','BCPNEW20_17':'317'}
    allowed=sorted(set(ids)-set(missing))
    assert set(missing)==set(excluded.values()) and len(allowed)==17 and all(i in train for i in allowed)
    audit.update(excluded=excluded,approved_ids=allowed)
    return audit
primary=[f'BCPNEW20_{i:02}' for i in range(1,21) if i not in (9,16,17)]
extra=['BCPNEW20_09','BCPNEW20_16','BCPNEW20_17']
allowed=primary+extra
hashes={'PROMPT_M3_PILOT17.md':'efeab219c755fddf2abb7d5d0aa2c1069e53babfcf7f628bd41b3efcf2bfde42','PROMPT_M3_PILOT14.md':'0354ad04979e04ceee21b3e0e2ab7b12bb092f9f07e8124df536bd04ec97714e'}
pat=re.compile(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')
def validate(d):
    src=(d/'INPUTS_SHA256SUMS.txt').read_bytes().splitlines(keepends=True)
    selected=[l for l in src if l.decode().strip().split('*')[-1] in {k+'.md' for k in allowed}]
    items={l.decode().strip().split('*')[-1]:l[:64].decode() for l in selected}
    assert len(selected)==len(items)==20
    for folder,pairs in ((d/'INPUTS',items),(d,hashes)):
        for name,h in pairs.items():
            p=folder/name
            assert p.is_file() and not p.is_symlink()
            b=p.read_bytes()
            assert sha(b)==h and b.decode(),name
            assert not pat.search(b),name
    return b''.join(selected),items
from pathlib import Path as P
from collections import Counter
import os
os.umask(0o077)
BASE=P('../m3-pilot-17-20261214')
COMMIT='2e9ec6cfb875dff960f537dc0004965a46639448'
sums=(BASE/'SHA256SUMS').read_bytes()
assert sha(sums)=='08a2ce6f7f1c1a503765e520810077f7c680a084b3731be9df693893f37a2f35'
hs={l[66:]:l[:64] for l in sums.decode().splitlines()}
def verified(n):
    b=(BASE/n).read_bytes()
    assert sha(b)==hs[n]
    return b.decode()
def read(p):return json.loads(P(p).read_bytes())
def save(p,v):
    p=P(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def sig(v):return sha(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
groups=('N17-1','N17-2','N14-1','N14-2')
temps=dict.fromkeys(groups,.6)
salts={g:'m3-bcpnew20-20261214-'+g for g in groups}
logs=allowed
def recheck():
    a=gate('../chain-v11-20261124-89561ca1/split.json')
    assert a['sha256']==sha(P('../chain-local-e2e-v13-20261129/PROVENANCE/BCP_SPLIT_INDEX.json').read_bytes())
    lines,items=validate(P('.'))
    assert lines==P('INPUTS_SHA256SUMS.txt').read_bytes() and sha(lines)=='566b18d41fd48b9b1caf12b968be3329854a231aab8716c32fb9307a9a8078e6'
    assert set(items)=={p.name for p in P('INPUTS').iterdir()}
    assert P('PROMPT_M3_PILOT17.md').read_bytes()==verified('PROMPT_M3_PILOT17.md').encode()
    a["outside_train"]=a.pop("excluded")
    a.update(exception="User authorization for this Judge evaluation only",training_files=primary,exception_files=extra,files=items,matched_inputs=20,exclusion_source='User-provided file-to-ID exclusions',index_copy='chain-local-e2e-v13-20261129/PROVENANCE/BCP_SPLIT_INDEX.json')
    return a
def system(g):
    assert g in groups
    return P('PROMPT_M3_PILOT'+g[1:3]+'.md').read_bytes().removesuffix(b'\n').decode()
def prompt(k,g):
    assert k in logs
    return [dict(role='system',content=system(g)),dict(role='user',content=P('INPUTS',k+'.md').read_bytes().decode())]
def route(k,g):
    i=logs.index(k)
    return i%2 if i<16 or 16<i<19 else int(g.startswith('N14'))
def audit(k):
    return dict(messages={g:sig(prompt(k,g)) for g in groups},replica={g:route(k,g) for g in groups},user=sha(prompt(k,groups[0])[1]['content'].encode()))
def payload(k,g,nt):
    assert 0<nt<98304
    return dict(model='Qwen3.8-27B',messages=prompt(k,g),chat_template_kwargs={'enable_thinking':True},temperature=.6,top_p=.95,max_tokens=98304-nt,return_token_ids=True,cache_salt=salts[g])
if __name__=='__main__':
    a=recheck()
    save('SPLIT_AUDIT.json',a)
    seal={k:audit(k) for k in logs}
    assert Counter(route(k,g) for g in groups for k in primary)=={0:34,1:34}
    assert Counter(route(k,g) for g in groups for k in extra)=={0:6,1:6}
    assert len(set(salts.values()))==4
    for k in logs:
        q=[payload(k,g,100) for g in groups]
        for x in q:
            assert x.pop('cache_salt') in salts.values()
            assert sha(x['messages'][1]['content'].encode())==a['files'][k+'.md']
        assert q[0]==q[1] and q[2]==q[3]
        assert dict(q[0],messages=q[2]['messages'])==q[2]
    for name in ('driver.py','build.py','service_backend_m2ind.py'):
        b=P(name).read_bytes()
        compile(b,name,'exec')
        assert not pat.search(b)
    for name in ('batch.sh','serve_sep.sh','smoke_m2ind.py','service_backend_m2ind.py'):
        assert P(name).read_bytes()==(BASE/name).read_bytes()
    assert sha(P('service_backend_m2ind.py').read_bytes())==hs['CODE/service_backend_m2ind.py']
    save('MESSAGE_SEAL.json',seal)
    print('PASS 17 train + 3 authorized, 20 inputs, 2 frozen prompts, 68+12 requests, 34+34 then 6+6, 4 salts, source and secret scan')
