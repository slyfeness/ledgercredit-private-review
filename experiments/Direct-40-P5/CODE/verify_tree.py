"""Verify release bytes in an independently fetched Git object store."""
import sys
import subprocess as sp,json,hashlib,re,os,io,zipfile,collections
from pathlib import Path as P
repository,commit=sys.argv[1:3]
parent='48fa1b28cfcdeb96c83b6b7fb3b3cd7eb5d9fe26'
def git(*a):return sp.check_output(['git','-C',repository,*a])
def h(b):return hashlib.sha256(b).hexdigest()
assert re.fullmatch('[0-9a-f]{40}',commit)
assert b'parent '+parent.encode()+b'\n' in git('cat-file','commit',commit)
if repository=='remote':
    assert git('rev-parse','HEAD').decode().strip()==commit
    def refmap(f):return dict((k,v) for v,k in (s.split() for s in P(f).read_text().splitlines()))
    before=refmap('refs.before')
    after=refmap('refs.after')
    for ref in ['refs/heads/main','refs/heads/review/direct-40-p1','refs/heads/review/direct-40-p2','refs/heads/review/direct-40-p3','refs/heads/review/direct-40-p4']:
        assert before[ref]==after[ref]
    target='refs/heads/review/direct-40-p5'
    assert target not in before and after[target]==commit
    print('checked refs',after['refs/heads/main'],after['refs/heads/review/direct-40-p3'],after[target])
paths=git('ls-tree','-r','--name-only',commit,'experiments/Direct-40-P5','experiments/Direct-40-P5.zip').decode().splitlines()
root=P('gitdir/experiments/Direct-40-P5')
assert set(paths)=={str(p.relative_to('gitdir')) for p in root.rglob('*') if p.is_file()}|{'experiments/Direct-40-P5.zip'}
allb=sp.check_output(['git','-C',repository,'cat-file','--batch'],input=''.join(commit+':'+p+'\n' for p in paths).encode())
f=io.BytesIO(allb)
files={}
for path in paths:
 oid,t,n=f.readline().split()
 assert t==b'blob'
 b=f.read(int(n));assert f.read(1)==b'\n'
 assert h(b)==h((P('gitdir')/path).read_bytes()),path
 assert not b.startswith(b'version https://git-lfs.github.com')
 if path.endswith('.zip'):z=b
 else:files[path.split('/',2)[2]]=b
print('matched hashes',len(paths),'zip',h(z),len(z))
with zipfile.ZipFile(io.BytesIO(z)) as zp:
 assert not zp.testzip()
 assert len(zp.namelist())==len(files)
 for p,b in files.items():assert zp.read('Direct-40-P5/'+p)==b
sums={p:v for v,p in (s.split('  ',1) for s in files['SHA256SUMS'].decode().splitlines())}
assert sums=={p:h(b) for p,b in files.items() if p!='SHA256SUMS'}
def r(p):return json.loads(files[p])
ids=dict(zip('B03 B05 B06 B07 B10 B12 B13 B15 B18 B20'.split(),[87,289,773,637,528,405,980,694,551,669]))
aliases=[b+'_'+str(j) for b in ids for j in range(1,5)]
m=r('MANIFEST.json')
assert [v['alias'] for v in m]==aliases
assert [len(r('NEEDS/'+b+'.json')) for b in ids]==[8,6,5,7,5,5,4,4,8,8]
idx=files['INDEX.md'].decode()
links=re.findall(r'\]\(([^)]+)\)',idx)
assert all(u in files for u in links)
assert len(links)==r('VERIFY/PUBLIC.json')['links_checked']
assert len(r('VERIFY/BRIDGE.json'))==40
responses=set();total=[];n_j=0;stages=0
for a in aliases:
    assert f'READ/{a}.md' in links
    for side in 'AB':
        for folder in ['RAW','REQUESTS','COST','PARSED']:assert f'{side}/{folder}/{a}.json' in files
        req=r(f'{side}/REQUESTS/{a}.json')
        raw=r(f'{side}/RAW/{a}.json')
        record=r(f'{side}/COST/{a}.json')
        assert h(files[f'{side}/RAW/{a}.json'])==record['raw_sha']
        assert h(files[f'{side}/REQUESTS/{a}.json'])==record['request_sha']
        assert req['messages'][0]['content'].encode()==files['PROMPT_P5_'+side+'.md']
        assert req['max_tokens']+raw['usage']['prompt_tokens']==98304
        responses.add(raw['id'])
        body=(raw['choices'][0]['message']['content'] or '').encode()
        assert body==files[f'{side}/OUTPUTS/{a}.md'] and body in files['READ/'+a+'.md']
    j=r('J/'+a+'.json');n_j+=len(j)
    merged=r('MERGED/'+a+'.json')
    mapping=r('MAPPING/'+a+'.json')
    assert len(mapping['judgments'])==len(j)
    stages+=len(merged['stage'])
    formal=merged['formal']
    assert len(formal)==sum(x['kind'] in allow for ph,allow in [('A',('P-ret','W')),('B',('P-use','E'))] for x in r(f'MERGED/{a}.A.json' if ph=='A' else f'B/PARSED/{a}.json')['rows'])
    for row in formal:
        assert row['raw']==files[row['source'].split('#')[0]].decode().splitlines()[row['line']-1]
        mm=mapping['formal_lines'][str(row['merged_line'])]
        assert (mm['record'],mm['J'])==(row['record'],row['jid'])
        assert row['kind'] in files[f'MERGED/{a}.md'].decode().splitlines()[row['merged_line']-1]
        assert row['kind'] in (['W','P-ret'] if row['phase']=='A' else ['P-use','E'])
    total.extend(formal)
assert len(responses)==80 and stages==329 and n_j==r('COST/SUMMARY.json')['totals']['judgments']
assert total==[json.loads(x) for x in files['ALL_EVENTS.jsonl'].splitlines()]
assert len(total)==r('VERIFY/PUBLIC.json')['all_events']
print('Verified',len(files),'files,',len(links),'links, 40 cases, 80 responses, 329 stages,',n_j,'J,',len(total),'events, ZIP OK')
