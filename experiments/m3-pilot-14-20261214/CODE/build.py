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
groups=('P14-1','P14-2')
P13=P('../m3-pilot-13-20261214')
src13='ad75eace945cc5d919263acbcb30b069459c197e'
m13=(P13/'SHA256SUMS').read_bytes()
assert sha(m13)=='e450c8de300e08fc4f7d1328d0cfbb0c3fe25752885c23e280acd33dfdd2bfdf'
h13={l[66:]:l[:64] for l in m13.decode().splitlines()}
def orig13(n):
    b=(P13/(P(n).name if n.startswith('CODE/') and not (P13/n).exists() else n)).read_bytes()
    assert sha(b)==h13[n],n
    return b
r13=json.loads(orig13('STATS.json'))
def decision():
    perf=r13['jaccard']
    vals=[perf[t+'-1 vs '+t+'-2']['overall']['p'] for t in ('T06','T03')]
    def issues(t):
        return sum(any([x['context_limit'],x['truncated'],x['empty'],x['marker_anomaly']]) for g,z in r13['costs'].items() if g.startswith(t) for x in z['issues'])
    flags=list(map(issues,('T06','T03')))
    selected=.6 if (vals[1]-vals[0]<.03 or (flags[1] and not flags[0])) else .3
    return dict(temperature=selected,T06=vals[0],T03=vals[1],abnormal_attempts=flags)
choice=decision()
temps=dict.fromkeys(groups,choice['temperature'])
hist=tuple(('T06' if choice['temperature']==.6 else 'T03')+'-'+str(i) for i in (1,2))
P12=P('../m3-position-replay-20261214/m3-pilot-12-20261214')
prev=('P12-1','P12-2')
src12='d80a764225f2d5e4ab53577c44db88cac2d0fef0'
m12=(P12/'SHA256SUMS').read_bytes()
assert sha(m12)=='4746fa395175acf34db9465d05338117b338e26e5abc7cf60bfb20e6de5c92cc'
h12={l[66:]:l[:64] for l in m12.decode().splitlines()}
def orig12(n):
    b=(P12/n).read_bytes()
    assert sha(b)==h12[n],n
    return b
rawsys=P('PROMPT_M3_PILOT14.md').read_bytes()
assert sha(rawsys)=='0354ad04979e04ceee21b3e0e2ab7b12bb092f9f07e8124df536bd04ec97714e'
assert rawsys.endswith(b'\n') and not rawsys.endswith(b'\n\n')
system=rawsys[:-1].decode()
salts={g:'m3-pilot-14-20261214-'+g for g in groups}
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
    assert q['temperature']==choice['temperature'] and q['top_p']==.95 and q['return_token_ids'] and 'seed' not in q and 'thinking_token_budget' not in q
    assert 0<nt<98304
    return q
pat=re.compile(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----')
def main():
    assert sha((DIAG/'STATS.json').read_bytes())==diag_hash
    assert len(logs)==20 and sum(v['steps'] for v in logs.values())==173
    import difflib
    p=P('PROMPT_M3_P14_USER_ORIGINAL.md').read_bytes()
    assert sha(p)=='ff61f3763dab30d2f41d0ae2eadaba116d41a3c791a0dc31575290b63f4e0ff9'
    a,b=p.decode().splitlines(True),rawsys.decode().splitlines(True)
    changes=[z for z in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if z[0]!='equal']
    expected=[
        (1,51,51,'','材料表达的关系必须就是该需求所要求的关系。同一对象的其他属性，或者其他类型的时间、地点关联，即使看起来相近，也不能替代需求所要求的关系。\n\n'),
        (2,88,89,'- 基于已经接受的错误认知，形成新的错误决定。\n',''),
        (3,98,99,'错误是否成立，不取决于它最终是否导致答错。后续纠正也不能否定此前已经真实发生的错误。\n','错误是否成立，不取决于它最终是否导致答错，也不取决于它对主要结论影响的大小；影响大小由后续计算处理。后续纠正也不能否定此前已经真实发生的错误。\n'),
        (4,110,110,'','最典型的遗漏是：某项需求的充分证据已经获得，智能体在需要利用它作出判断或决定时，却没有利用。\n\n'),
        (5,126,126,'','同一机会在多个决策位置被不合理地忽略时，分别记录在每个确认发生遗漏的决策位置；智能体一旦合理利用了这一机会，此后不再记录。\n\n'),
        (6,153,153,'','\n末尾空转无论内部重复多少次，整体只记录一条 W。\n'),
        (6,194,195,'发生位置必须使用原思维链中的一个具体行号和列号，例如 '+chr(96)+'S7 第2列'+chr(96)+'。\n','发生位置必须使用原思维链中的一个具体行号和列号，例如“S7 第二列”。列号只按四列内容计算，表格最前面的“次”一列不计入。\n')]
    assert len(changes)==7
    trial=a.copy()
    for tag,i,j,old,new in reversed(expected):
        assert ''.join(a[i:j])==old
        trial[i:j]=new.splitlines(True)
    assert ''.join(trial).encode()==rawsys
    diff=''.join(difflib.unified_diff(a,b,'PROMPT_M3_P14_USER_ORIGINAL.md','PROMPT_M3_PILOT14.md'))
    P('PROMPT_DIFF.md').write_text('六项修改已逐字核对。第六项包含末尾空转和列号写法两处文本变更。\n\n~~~diff\n'+diff+'~~~\n')
    dump(P('PROMPT_AUDIT.json'),dict(old=sha(p),new=sha(rawsys),system=sha(system.encode()),changes=changes,groups=[x[0] for x in expected]))
    for n in ['parse_simple.py','test_simple.py','test_positions.py']:
        P(n).write_bytes(orig12('CODE/'+n))
    print(choice)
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
