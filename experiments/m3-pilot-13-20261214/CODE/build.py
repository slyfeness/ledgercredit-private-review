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
DIAG=P('../m3-diag-01-20261213')
diag_hash='1b7fb2a86f3a11839e6b8b434326fc43a9048f4d433352010e087d5e769627d1'
def read(p):return json.loads(P(p).read_bytes())
def ref(n):return json.loads(verified(n))
logs=ref('LOCATIONS.json')
cfg=ref('CONFIG.json')
groups=('T06-1','T06-2','T03-1','T03-2')
temps=dict(zip(groups,[.6,.6,.3,.3]))
P12=P('../m3-pilot-12-20261214')
prev=('P12-1','P12-2')
src12='ecbb97a601bebca8968f8ad4352cfe1e1674595d'
m12=(P12/'SHA256SUMS').read_bytes()
assert sha(m12)=='cf4965767002055396d47537ac86d181f4cfc74006ad78949d0aa8396d1aa4b2'
h12={l[66:]:l[:64] for l in m12.decode().splitlines()}
def orig12(n):
    b=(P12/n).read_bytes()
    assert sha(b)==h12[n],n
    return b
rawsys=P('PROMPT_M3_PILOT13.md').read_bytes()
assert sha(rawsys)=='d7bf6eb14016bbf39056ec7b7ec5fb07144204cd6300ce1e1ad0aae7fbe7e14e'
assert rawsys.endswith(b'\n') and not rawsys.endswith(b'\n\n')
system=rawsys[:-1].decode()
salts={g:'m3-pilot-13-20261214-'+g for g in groups}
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
    assert q['temperature']==(.6 if g.startswith('T06') else .3) and q['top_p']==.95 and q['return_token_ids'] and 'seed' not in q and 'thinking_token_budget' not in q
    assert 0<nt<98304
    return q
pat=re.compile(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')
def main():
    assert sha((DIAG/'STATS.json').read_bytes())==diag_hash
    assert len(logs)==20 and sum(v['steps'] for v in logs.values())==173
    import difflib
    p=orig12('PROMPT_M3_PILOT12.md')
    extra1='同一取证路径已经反复失败后，此后每一次缺乏合理新依据的重复尝试都分别记录为一条 W，写在各自实际发生的位置，不合并为一条。'
    extra2='每条记录只写一个发生位置，写法如“S3 第二列”，终局写“终局”。同一行为涉及多个位置时，按位置分开记录。'
    before='判断搜索是否属于浪费，需要理解当前行动与历史取证经历的实际关系。'
    after='发生位置引用原思维链的行号及列号，或者真实终局位置。第四列使用其原展示位置。'
    assert rawsys==p.decode().replace(before,extra1+'\n\n'+before).replace(after,after+'\n\n'+extra2).encode()
    a,b=p.splitlines(True),rawsys.splitlines(True)
    changes=[z for z in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if z[0]!='equal']
    assert len(changes)==2 and all(o=='insert' and l-k==2 for o,i,j,k,l in changes)
    dump(P('PROMPT_AUDIT.json'),dict(parent=src12,old=sha(p),new=sha(rawsys),system=sha(system.encode()),changes=changes,insertions=[extra1,extra2]))
    for n in ['parse_simple.py','test_simple.py']:
        shutil.copyfile(P12/n,n)
        assert sha(P(n).read_bytes())==h12['CODE/'+n]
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
