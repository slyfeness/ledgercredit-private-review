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
system=verified('PROMPT_M3.md')
logs=json.loads(verified('LOCATIONS.json'))
assert len(logs)==20 and sum(v['steps'] for v in logs.values())==173
def scope(sk,last):
    t=f"""## 本次任务范围

本次只分析四列思维链中的 {sk} 这一行。此前各行只作为相关历史使用，不需要输出它们的分析。

只输出 {sk} 一个 Stage 的 ①–⑥ 分析和事件表，格式同第 5 节。

本次不记录 O，也不输出待核验机会和第 6 节的终局与遗漏机会核验。"""
    return t+(f'\n{sk} 是最后一行：请同时按第 4 节检查真实终止记录中的末尾未完成生成空转，结果写在本 Stage 的事件表中。' if last else '')
def rows(s):
    ls=s.splitlines(keepends=True)
    start=next(i for i,r in enumerate(ls) if r.startswith('| 次 |'))
    end=next(i for i,r in enumerate(ls) if r.strip()=='## 终局')
    rr=[]
    for i in range(start+2,end):
        if not ls[i].strip():continue
        fields=[x.strip() for x in re.split(r'(?<!\\)\|',ls[i].strip()[1:-1])]
        assert len(fields)==5 and fields[0]=='S'+str(len(rr)+1) and fields[2],(i,len(fields))
        rr.append((i,fields[2]))
    return ls,start,end,rr

groups=('A1','A2','B')
def name(key,k):return f'{key}_S{k:02d}'
def prompt(key,k,g):
    s=verified('INPUTS/'+key+'.md')
    ls,a,_,rr=rows(s)
    last=k==len(rr);sk=f'S{k}'
    material=s
    if g=='B':
        material=''.join(ls[:a])+f'以下只显示到 {sk} 为止的历史；之后的行和终局不提供。\n\n'+''.join(ls[a:None if last else rr[k-1][0]+1])
    return [dict(role='system',content=system),dict(role='user',content=material+'\n\n'+scope(sk,last))]
def audit(key,k,g,msg):
    assert [m['role'] for m in msg]==['system','user'] and msg[0]['content'].encode()==system.encode()
    raw=(BASE/'INPUTS'/(key+'.md')).read_bytes()
    assert sha(raw)==logs[key]['input_sha']==hs['INPUTS/'+key+'.md']
    last=k==logs[key]['steps']
    suffix=('## 本次任务范围\n\n本次只分析四列思维链中的 {Sk} 这一行。此前各行只作为相关历史使用，不需要输出它们的分析。\n\n只输出 {Sk} 一个 Stage 的 ①–⑥ 分析和事件表，格式同第 5 节。\n\n本次不记录 O，也不输出待核验机会和第 6 节的终局与遗漏机会核验。'+('\n{Sk} 是最后一行：请同时按第 4 节检查真实终止记录中的末尾未完成生成空转，结果写在本 Stage 的事件表中。' if last else '')).replace('{Sk}','S'+str(k)).encode()
    user=msg[1]['content'].encode()
    assert user.endswith(b'\n\n'+suffix)
    material=user[:-len(suffix)-2]
    info=dict(messages=sig(msg),system=sha(system.encode()),user=sha(user),scope=sha(suffix),scope_exact=True,last=last,stage=k,trajectory=key)
    if g=='B':
        tag=('以下只显示到 S%d 为止的历史；之后的行和终局不提供。\n\n'%k).encode()
        assert material.count(tag)==1 and material.index(tag)==raw.index('| 次 |'.encode())
        clean=material.replace(tag,b'',1)
        lines=list(re.finditer(rb'(?m)^\| S(\d+) \|[^\n]*\n',raw))
        assert len(lines)==logs[key]['steps']
        end=lines[k-1].end()
        expect=raw[:end]
        if last:
            assert raw[end:].lstrip().startswith('## 终局'.encode())
            expect+=raw[end:]
        assert clean==expect
        assert [int(x) for x in re.findall(rb'(?m)^\| S(\d+) \|',material)]==list(range(1,k+1))
        assert ('## 终局'.encode() in material)==last
        assert last or '正式交卷'.encode() not in user
        info.update(expected_sha256=sha(expect),actual_sha256=sha(clean),prefix_bytes=end,material_bytes=len(clean),future_table_rows=0,terminal_included=last,nonfinal_submission_literal=False if not last else None)
    else:assert material==raw
    return info
def run():
    import shutil
    original=json.loads(P('MESSAGE_HASHES.json').read_bytes())
    assert len(original)==173
    prior={(r['id'],r['stage']):r for r in original}
    for f in ['split.py','mapping.py','final_stage.py','service_backend_m2ind.py','smoke_m2ind.py','serve_sep.sh']:
        src=BASE/f
        assert sha(src.read_bytes())==hs.get('CODE/'+f,json.loads(verified('SEAL.json'))['ops'].get(f))
        shutil.copyfile(src,f)
    for f in ['PROMPT_M3.md','LOCATIONS.json']:
        assert verified(f)
        shutil.copyfile(BASE/f,f)
    a={g:{} for g in groups}
    for key,v in sorted(logs.items()):
        for k in range(1,v['steps']+1):
            for g in groups:
                msg=prompt(key,k,g)
                record=audit(key,k,g,msg)
                assert record['messages']==prior[key,f'S{k}'][g]
                assert not re.search(rb'(?i)sk[-]|hf[_]|ghp[_]|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer',json.dumps(msg,ensure_ascii=False).encode())
                a[g][name(key,k)]=record
    assert a['A1']==a['A2'] and all(len(x)==173 for x in a.values())
    dump(P('MESSAGE_SEAL.json'),a)
    dump(P('B_PREFIX_AUDIT.json'),dict(passed=True,rows=a['B'],commit=COMMIT,nonfinal=153,last=20,superseded_issues=77))
    print('20 inputs 519 messages 173 B prefix checks 153 nonfinal 20 final; no message changed')
if __name__=='__main__':run()
