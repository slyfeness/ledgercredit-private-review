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
groups=('P16-1','P16-2')
recent=('P15-1','P15-2')
prev=('P14-1','P14-2')
P14=P('../m3-pilot-14-20261214')
src14='d8d99f5b7d1838894af2a022461adb4d87e3950a'
m14=(P14/'SHA256SUMS').read_bytes()
assert sha(m14)=='25dc9dae26fa78e5bac6af30972c793b1815c7e080c1bac493fa2f9142196fa7'
h14={l[66:]:l[:64] for l in m14.decode().splitlines()}
def orig14(n):
    b=(P14/(P(n).name if n.startswith('CODE/') and not (P14/n).exists() else n)).read_bytes()
    assert sha(b)==h14[n],n
    return b
r14=json.loads(orig14('STATS.json'))
P15=P('../m3-pilot-15-20261214')
src15='df971c4b6aef19aa77812cf7c0db8a32b9c467a2'
m15=(P15/'SHA256SUMS').read_bytes()
assert sha(m15)=='f97b8512c97086ef1c67f86b9b08916eee056d70a43ce712be3a14945dbdfed2'
h15={l[66:]:l[:64] for l in m15.decode().splitlines()}
def orig15(n):
    b=(P15/(P(n).name if n.startswith('CODE/') and not (P15/n).exists() else n)).read_bytes()
    assert sha(b)==h15[n],n
    return b
r15=json.loads(orig15('STATS.json'))
temps=dict.fromkeys(groups,.6)
rawsys=P('PROMPT_M3_PILOT16.md').read_bytes()
assert sha(rawsys)=='05348dd64224ca7ed40b0962c8a6588ff599dff2d1817b1769494cd39fc4e129'
assert rawsys.endswith(b'\n') and not rawsys.endswith(b'\n\n')
system=rawsys[:-1].decode()
salts={g:'m3-pilot-16-20261214-'+g for g in groups}
def prompt(k):
    return [dict(role='system',content=system),dict(role='user',content=verified('INPUTS/'+k+'.md'))]
def audit(k):
    orig=ref('RAW/'+k+'.json')
    q=orig['request'];m=prompt(k)
    assert q['messages'][1]==m[1] and sha(m[1]['content'].encode())==logs[k]['input_sha']
    assert q['messages'][0]['content']==verified('PROMPT_M3.md')
    assert orig['replica']==cfg['requests'][k]['replica']
    assert cfg['requests'][k]['fixed']=={n:x for n,x in q.items() if n not in ['messages','max_tokens']}
    assert sig(q)==ref('REQUEST_SEAL.json')['sha256']['11'][k]
    assert set(q)==set('model messages chat_template_kwargs top_p temperature max_tokens return_token_ids cache_salt'.split())
    return dict(user=logs[k]['input_sha'],system=sha(m[0]['content'].encode()),messages=sig(m),replica=orig['replica'],pilot11_request=sig(q))
def payload(k,g,nt):
    q=dict(cfg['requests'][k]['fixed'],temperature=temps[g],cache_salt=salts[g],messages=prompt(k),max_tokens=98304-nt)
    assert q['model']=='Qwen3.8-27B' and q['chat_template_kwargs']==dict(enable_thinking=True)
    assert q['temperature']==.6 and q['top_p']==.95 and q['return_token_ids'] and 'seed' not in q and 'thinking_token_budget' not in q
    assert 0<nt<98304
    return q
pat=re.compile(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')
def main():
    assert len(logs)==20 and sum(v['steps'] for v in logs.values())==173
    import subprocess
    checks={}
    for ver,origin,sha_diff in [(14,orig14,'ca0e26265998a6d9d886d3e7cbf8981acc0efc02e807b8201dbcf270530b97d1'),(15,orig15,'3cb5a3feefcd54015a044ab2c0e7c3c527c82f6b3161800e492b72e370cef3b4')]:
        diff=P(f'PROMPT_DIFF_P{ver}_P16.txt').read_bytes()
        assert sha(diff)==sha_diff and not pat.search(diff+rawsys)
        before=origin(f'PROMPT_M3_PILOT{ver}.md')
        check=subprocess.run(['diff','-','PROMPT_M3_PILOT16.md'],input=before,stdout=subprocess.PIPE)
        checks[ver]=dict(old=sha(before),diff=sha(diff),match=check.returncode==1 and check.stdout==diff)
    dump(P('PROMPT_AUDIT.json'),dict(new=sha(rawsys),system=sha(system.encode()),checks=checks,diff_matches=all(x['match'] for x in checks.values())))
    shutil.copyfile(P15/'batch.sh','batch.sh')
    for n in ['parse_simple.py','test_simple.py','test_positions.py','driver.py']:
        P(n).write_bytes(orig14('CODE/'+n))
    seal={k:audit(k) for k in sorted(logs,key=lambda k:-logs[k]['steps'])}
    assert Counter(a['replica'] for a in seal.values())=={0:10,1:10}
    for k in seal:
        assert not pat.search(json.dumps(prompt(k),ensure_ascii=False).encode())
        ref(f'MAPPED_OUTPUTS/{k}.json')
    for n in ['mapping.py','service_backend_m2ind.py','smoke_m2ind.py','serve_sep.sh']:
        src=BASE/n
        assert sha(src.read_bytes())==hs.get('CODE/'+n,ref('SEAL.json')['ops'].get(n))
        shutil.copyfile(src,n)
    shutil.copyfile(BASE/'LOCATIONS.json','LOCATIONS.json')
    dump(P('MESSAGE_SEAL.json'),seal)
    print('Pilot-11 verified, 20/20 user messages unchanged, 10+10, 173 rows. System:',sha(system.encode()))
if __name__=='__main__':main()
