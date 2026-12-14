from pathlib import Path as P
import re,hashlib,json,os
from collections import Counter
os.umask(0o077)
BASE=P('../m3-pilot-11-20261213')
COMMIT='174db31b429ee2ab0ce4b1c1f21b0de2b0a4a4c1'
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,r):p.write_bytes((json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode())
def sig(v):return sha(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
sums=(BASE/'SHA256SUMS').read_bytes()
assert sha(sums)=='31e758d6c6d95a6fdb319c6f6c827bf3e1d0106956b0b57d63e6ce52196e39d0'
hs={l[66:]:l[:64] for l in sums.decode().splitlines()}
def verified(n):
    b=(BASE/n).read_bytes()
    assert sha(b)==hs[n],n
    return b.decode()
import shutil
def read(p):return json.loads(P(p).read_bytes())
def ref(n):return json.loads(verified(n))
logs=ref('LOCATIONS.json')
cfg=ref('CONFIG.json')
groups=('P17-1','P17-2','P11R-1','P11R-2')
p16=P('../m3-pilot-16-20261214')
src16='a2a68ac91944262a1ce048aff30573cc944a30fd'
manifest=(p16/'SHA256SUMS').read_bytes()
assert sha(manifest)=='5149fd2ed2568612b0d887ba9f159e1ec7c9c81a2c3b88b701406e4ba4c4a67a'
h16={l[66:]:l[:64] for l in manifest.decode().splitlines()}
def prior(n):
    b=(p16/n).read_bytes()
    assert sha(b)==h16[n]
    return json.loads(b)
temps=dict.fromkeys(groups,.6)
raw11=P('PROMPT_M3_PILOT11_ORIGINAL.md').read_bytes()
raw17=P('PROMPT_M3_PILOT17.md').read_bytes()
diff=P('PROMPT_DIFF_P11_P17.txt').read_bytes()
assert sha(raw11)=='65de259ed4f3b200daa763a1e81ad683f722f00cc8d88cf1d6b87fecf36390c0'
assert sha(raw17)=='efeab219c755fddf2abb7d5d0aa2c1069e53babfcf7f628bd41b3efcf2bfde42'
assert sha(diff)=='871db1545cdd9199d9eaf965f08e073e678c4a703bf235753fdf52ee15da6295'
assert raw11==verified('PROMPT_M3.md').encode()
def system(label):
    assert label in groups
    return (raw11 if label in groups[2:] else raw17).removesuffix(b'\n').decode()
salts={g:'m3-pilot-17-20261214-'+g for g in groups}
def prompt(k,label):
    return [dict(role='system',content=system(label)),dict(role='user',content=verified('INPUTS/'+k+'.md'))]
def audit(k):
    orig=ref('RAW/'+k+'.json')
    q=orig['request'];m=prompt(k,groups[2])
    assert q['messages']==m and sha(m[1]['content'].encode())==logs[k]['input_sha']
    assert orig['replica']==cfg['requests'][k]['replica']
    assert cfg['requests'][k]['fixed']=={n:x for n,x in q.items() if n not in ['messages','max_tokens']}
    assert sig(q)==ref('REQUEST_SEAL.json')['sha256']['11'][k]
    assert set(q)==set('model messages chat_template_kwargs top_p temperature max_tokens return_token_ids cache_salt'.split())
    return dict(user=logs[k]['input_sha'],system={g:sha(system(g).encode()) for g in groups},messages={g:sig(prompt(k,g)) for g in groups},replica=orig['replica'],pilot11_request=sig(q))
def payload(k,g,nt):
    q=dict(cfg['requests'][k]['fixed'],temperature=temps[g],cache_salt=salts[g],messages=prompt(k,g),max_tokens=98304-nt)
    assert q['model']=='Qwen3.8-27B' and q['chat_template_kwargs']==dict(enable_thinking=True)
    assert q['temperature']==.6 and q['top_p']==.95 and q['return_token_ids'] and 'seed' not in q and 'thinking_token_budget' not in q
    assert 0<nt<98304
    return q
pat=re.compile(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')
def main():
    import subprocess
    assert len(logs)==20 and sum(v['steps'] for v in logs.values())==173
    seal={k:audit(k) for k in sorted(logs,key=lambda k:-logs[k]['steps'])}
    print('Pilot-11 sent system + user byte-exact 20/20; SHA',sha(system(groups[2]).encode()))
    assert Counter(a['replica'] for a in seal.values())=={0:10,1:10}
    assert not pat.search(raw11+raw17+diff)
    check=subprocess.run(['diff','PROMPT_M3_PILOT11_ORIGINAL.md','PROMPT_M3_PILOT17.md'],stdout=subprocess.PIPE)
    dump(P('PROMPT_AUDIT.json'),dict(original=sha(raw11),new=sha(raw17),diff=sha(diff),diff_matches=check.stdout==diff,system={g:sha(system(g).encode()) for g in groups},verified_against=COMMIT,exact_original=20))
    for k in seal:
        for g in groups:
            assert not pat.search(json.dumps(prompt(k,g),ensure_ascii=False).encode())
        ref(f'MAPPED_OUTPUTS/{k}.json')
    for n in ['mapping.py','split.py','stage.py','final_stage.py','test_stage.py','test_split.py','test_mapping.py','test_final_stage.py','service_backend_m2ind.py','smoke_m2ind.py','serve_sep.sh']:
        src=BASE/n
        assert sha(src.read_bytes())==hs.get('CODE/'+n,ref('SEAL.json')['ops'].get(n)),n
        shutil.copyfile(src,n)
    shutil.copyfile(p16/'batch.sh','batch.sh')
    shutil.copyfile(BASE/'LOCATIONS.json','LOCATIONS.json')
    dump(P('MESSAGE_SEAL.json'),seal)
    print('Diff byte match:',check.stdout==diff)
if __name__=='__main__':main()
