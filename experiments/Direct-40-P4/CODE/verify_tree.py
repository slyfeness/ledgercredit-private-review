"""Verify release bytes in an independently fetched Git object store."""
import sys
import subprocess as sp,json,hashlib,re,os,io,zipfile,collections
from pathlib import Path as P
repository,commit=sys.argv[1:3]
parent='2b2fe3516629271c86c3fe3e9425687bbbf934a7'
def git(*a):return sp.check_output(['git','-C',repository,*a])
def h(b):return hashlib.sha256(b).hexdigest()
assert re.fullmatch('[0-9a-f]{40}',commit)
assert b'parent '+parent.encode()+b'\n' in git('cat-file','commit',commit)
if repository=='remote':
    assert git('rev-parse','HEAD').decode().strip()==commit
    def refmap(f):return dict((k,v) for v,k in (s.split() for s in P(f).read_text().splitlines()))
    before=refmap('refs.before')
    after=refmap('refs.after')
    for ref in ['refs/heads/main','refs/heads/review/direct-40-p1','refs/heads/review/direct-40-p2','refs/heads/review/direct-40-p3']:
        assert before[ref]==after[ref]
    target='refs/heads/review/direct-40-p4'
    assert target not in before and after[target]==commit
    print('checked refs',after['refs/heads/main'],after['refs/heads/review/direct-40-p3'],after[target])
paths=git('ls-tree','-r','--name-only',commit,'experiments/Direct-40-P4','experiments/Direct-40-P4.zip').decode().splitlines()
root=P('gitdir/experiments/Direct-40-P4')
assert set(paths)=={str(p.relative_to('gitdir')) for p in root.rglob('*') if p.is_file()}|{'experiments/Direct-40-P4.zip'}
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
 for p,b in files.items():assert zp.read('Direct-40-P4/'+p)==b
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
events=[json.loads(s) for s in files['ALL_EVENTS.jsonl'].splitlines()]
i=0;stats=collections.Counter();unique=set();responses=set()
for x in m:
 a=x['alias'];q=ids[a[:3]]
 assert x['qid']==q and x['run_id']==str(q)+'__rep'+a[-1]
 line=next(s for s in idx.splitlines() if s.startswith('**'+a+'**'))
 for name in 'TRAJECTORIES NEEDS RENDERED REQUESTS RAW OUTPUTS PARSED LOCATIONS READ'.split():
  path=name+'/'+(a[:3] if name=='NEEDS' else a)+('.md' if name in ['RENDERED','READ','OUTPUTS'] else '.json')
  assert '('+path+')' in line
 raw=r('RAW/'+a+'.json');responses.add(raw['id'])
 assert h(files['RAW/'+a+'.json'])==r('COST/'+a+'.json')['raw_sha']
 assert h(files['TRAJECTORIES/'+a+'.json'])==x['sha256']
 assert h(files['REQUESTS/'+a+'.json'])==x['request_sha256']
 req=r('REQUESTS/'+a+'.json')
 assert 'seed' not in req and req['messages'][1]['content'].encode()==files['RENDERED/'+a+'.md']
 assert req['messages'][0]['content'].encode()==files['PROMPT_DIRECT_P4.md']
 body=(raw['choices'][0]['message']['content'] or '')
 assert body.encode()==files['OUTPUTS/'+a+'.md'] and body.encode() in files['READ/'+a+'.md']
 result=r('PARSED/'+a+'.json'); source=r('TRAJECTORIES/'+a+'.json')
 assert source['run_id']==x['run_id']
 start=i
 for stage in source['stages']:
  num=stage['order'];code='S%03d'%num
  group=[row for row in result['events'] if row['stage']==code]
  for row in group or [None]:
   y=events[i];i+=1
   assert (y['trajectory_alias'],y['stage_id'],y['stage_order'],y['query_id'],y['run_id'])==(a,stage['stage_id'],num,q,x['run_id'])
   stats[y['event_type']]+=1
   if row:
    assert y['raw_row']==row['raw']==body.splitlines()[row['line']-1]
    assert [y[k] for k in 'event_type need_ids_raw behavior responsibility_location evidence_location reason'.split()]==row['fields'][1:]
    assert y['need_ids']==[v for v in row['refs']['2'] if v.startswith('C')]
    err=[v for v in result['exceptions'] if v['line']==row['line']]
    assert y['issues']==err
    assert y['parse_status']==('no_event' if row['kind']=='无' else 'unresolved_responsibility' if any(v['code']=='unresolved_responsibility' for v in err) else 'parsed_with_warning' if err else 'parsed')
    unique.add((a,code))
   else:assert y['parse_status']=='missing_stage' and result['stages'][code]['missing'] and y['event_type']==None
 assert len(result['events'])==sum(v['line'] is not None for v in events[start:i])
assert len(responses)==40 and i==len(events) and len(unique)==329-r('COST/SUMMARY.json')['categories']['missing']
assert collections.Counter(t.split('/')[0] for t in files if '/' in t)['NEEDS']==10
for folder in ['TRAJECTORIES','REQUESTS','RAW','OUTPUTS','LOCATIONS','RENDERED','PARSED','READ']:
    assert len([t for t in files if t.startswith(folder+'/')])==40
diff=r('VERIFY/P3_P4_INPUT_DIFF.json')
assert len(diff)==40 and all(t['passed'] and t['user_equal'] and t['stage_and_locations_equal'] and t['other_parameters_equal'] for t in diff)
assert len(links)==r('VERIFY/PUBLIC.json')['links_checked']
assert len(events)==r('VERIFY/PUBLIC.json')['all_events']
print('aliases',len(aliases),'links',len(links),'events',i,stats,'responses',len(responses),'stages with rows',len(unique),'files',len(files),'zip OK')
