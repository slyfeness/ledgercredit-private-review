from sources import *
import shutil,sys,zlib,base64
T=P(os.environ['t']);U=P(os.environ['u'])
out=P('RESULT').resolve()
assert not (out/'U6T').exists()
def cp(src,dst):dst.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,dst)
def check(src,sha1):
 data=src.read_bytes()
 assert hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()==sha1,src
pins=get(E/'data/PINNED.json')
for k,v in pins['git_blobs'].items():
 i,p=k.split('/',1)
 if i=='5' and (p.startswith(('ledgercredit/','PROMPTS/')) or p in ('PROMPT_M3_P20_1.md','config.json','CONFIG_M2_V1.json')):
  check(T/'dist'/p,v);cp(T/'dist'/p,out/p)
 if i=='1' and p in ('quick_u6.py','PROMPT_NEEDS_U6.md','SHA256SUMS'):
  check(U/p,v);cp(U/p,out/'U6_SOURCE'/p)
for line in (U/'SHA256SUMS').read_text().splitlines():
 h,n=line.split(maxsplit=1);n=n.lstrip('*')
 if n=='audit.py' or n.startswith('ledgercredit/') and n.endswith('.py'):
  assert sha(U/n)==h;cp(U/n,out/'U6_SOURCE'/n)
sys.path.insert(0,str(out/'ledgercredit'))
import pipeline as a
cfg=get(out/'config.json');cfg.update(allocation='246580',judge=['E2E-40-01'])
write(out/'config.json',cfg)
bc=json.loads(zlib.decompress(base64.b64decode(b''.join(p.read_bytes() for p in sorted(P('.').glob('bc*.part'))))))
assert len(bc)==405
check(B/'SHA256SUMS',bc['SHA256SUMS'])
assert sha(L/'chain-v11-20261124-89561ca1/split.json')==get(A/'SPLIT_AUDIT.json')['sha256']
assert len(train)==664
seal={f.lstrip('*'):h for h,f in (s.split() for s in (A/'INPUTS_SHA256SUMS.txt').read_text().splitlines())}
md={};raw={};logs={};auto={};fixed={};idx={}
sel=L/'chain-local-e2e-v135-r451-20261130/NEW20C_SOURCE_SELECTION.json'
assert sha(sel)=='1135515ec3f944217c28987fe6ecafcb580297bd985ca5d6203cfbf977ea61ae'
for k,rec in get(sel)['roster'].items():
 n=k+'.json';f=E/'rawsrc'/n;x=get(f);t=get(E/'data/inputs'/n);end=get(E/'term'/n)
 assert sha(f)==rec['raw_sha256'] and sha(E/'term'/n)==rec['terminal_sha256']
 assert end['status']==rec['stop'] and rec['stop']==x['metadata']['terminal_status']
 rid=end.get('run_id',end.get('id'))
 assert rid==rec['trajectory_id'],(rid,rec['trajectory_id'])
 assert hashlib.sha256(' '.join(t['question'].lower().split()).encode()).hexdigest()==rec['question_sha256']
 assert (rec['dataset']=='SAGE' and rec['qid'].startswith('sage_train')) or rec['qid'] in train
 check(T/'dist/LOCATIONS.json',pins['git_blobs']['5/LOCATIONS.json'])
 logs[k]=get(T/'dist/LOCATIONS.json')[k]
 assert sha(E/'data/ORIGINAL'/(k+'.md'))==logs[k]['log_sha']
 cp(f,out/'TRAJECTORIES'/n);cp(E/'term'/n,out/'TERMINALS'/n)
 cp(E/'data/ORIGINAL'/(k+'.md'),out/'FROZEN_INPUTS'/(k+'.md'))
 cp(E/'data/inputs'/n,out/'inputs'/n)
 rmap={}
 for s in t['stages']:
  r=s['n'];ys=[y for y in x['tool_events'] if int(y['round_id'])==r and y['tool_name']!='submit_answer']
  assert ys and len(s['queries'])==len(ys),(k,r,len(ys),s['queries'])
  rmap['S'+str(r)]=dict(R=r,e=[int(y['event_id']) for y in ys])
 assert len(x['rounds'])==len(rmap)+int(bool(logs[k]['tail']))
 ev=[int(i['event_id']) for i in x['tool_events'] if i['tool_name']!='submit_answer']
 assert ev==[e for z in rmap.values() for e in z['e']]
 idx[k]=dict(dataset=rec['dataset'],qid=rec['qid'],run=rid,job=x['metadata']['job_id'],outcome=rec['outcome'],stop=rec['stop'],rounds=len(x['rounds']),calls=len(ev),stage_map=rmap,source_sha=sha(f),terminal_sha=sha(E/'term'/n),auto=True)
 auto[k]=t['question']
for k,rid,s,x in getbc():
 qid=rid.split('__')[0];fp=A/'INPUTS'/(k+'.md')
 assert sha(fp)==seal[fp.name]
 tuples=[tuple(map(int,b)) for b in re.findall(r'\| S(\d+) / R(\d+)/e(\d+)',s)]
 assert [a1 for a1,_,_ in tuples]==[e1 for _,_,e1 in tuples]==list(range(1,len(tuples)+1))
 stop=s.split('**真实终止：**')[-1].strip();qn=s.split('### 原题\n')[1].split('### 原题信息需求')[0].strip()
 if not x:
  assert {'BCPNEW20_09':'78','BCPNEW20_16':'92','BCPNEW20_17':'317'}[k]==qid
  end=int(re.match(r'MODEL_FINAL_STOP：R(\d+)',stop)[1])
  assert end==tuples[-1][1]+1
  rows={};rmap={}
  for sn,r,ei in tuples:
   snm='S'+str(sn);targets=[ss for ss,r2,_ in tuples if r2==r+1]
   # Keep all parallel row anchors, only collapse if next round has a unique displayed row.
   dest='Final' if r+1==end else 'S'+str(min(targets))
   rows[snm]=dict(c1=snm,c2=snm,c3=snm,c4=dest,after_present=True)
   rmap[snm]=dict(R=r,e=[ei],c4_R=r+1,c4_target_rows=targets)
  fixed[k]=dict(steps=len(rows),rows=rows,log_sha=sha(fp),input_sha=sha(fp),stop='MODEL_FINAL_STOP',tail='Final')
  cp(fp,out/'FIXED'/(k+'.md'))
  idx[k]=dict(dataset='BCP',qid=qid,run=rid,job='150131',stop=stop,rounds=end,calls=len(rows),stage_map=rmap,source_sha=sha(fp),auto=False)
  continue
 name='trajectories/'+qid+'/'+rid+'.json';f=B/name;check(f,bc[name])
 assert str(x['query_id'])==qid and x['run_id']==rid and x['question']==qn and stop.startswith(x['termination'])
 assert [(int(y['round_id']),int(y['event_id'])) for y in x['tool_events']]==[(r,e) for _,r,e in tuples]
 assert [int(y['round_id']) for y in x['rounds']]==list(range(1,len(x['rounds'])+1))
 cp(f,out/'TRAJECTORIES'/(k+'.json'))
 rs=x['rounds'];stages=[];rmap={};seen={};first={};backs={}
 def generation(r):
  if r>len(rs):return ''
  z=rs[r-1]
  return (z['reasoning_content'] or '')+((z['content'] or '') if z['stage_type']!='final' else '')
 for row in rs:
  r=int(row['round_id']); ys=[y for y in x['tool_events'] if int(y['round_id'])==r]
  if not ys:assert r==len(rs) and row['stage_type']!='tool';continue
  assert r==len(stages)+1 and row['stage_type']=='tool'
  docs=[];queries=[];edges=[]
  for y in ys:
   ei=int(y['event_id']);queries.append(y['arguments']['query'])
   assert y['stage_id']==row['stage_id']
   if not y['visible_next']:assert not y['return_text'];continue
   parsed=json.loads(y['return_text'])
   assert [str(d['docid']) for d in parsed]==list(map(str,y['document_ids']))
   for j,d in enumerate(parsed,1):
    ident=str(d['docid']); key=ident if ident not in first else f'{ident}@e{ei}.{j}'
    first.setdefault(ident,r)
    text=d['snippet'];title=re.search(r'(?m)^title: (.*)$',text)
    docs.append(dict(id=key,title=title[1] if title else '',new=True,text=text,first_step=first[ident]))
    seen[key]=docs[-1]
    edges.append(dict(e=ei,ordinal=j,docid=ident,display=key))
  rmap['S'+str(r)]=dict(R=r,e=[int(y['event_id']) for y in ys],sources=edges)
  stages.append(dict(n=r,pre=generation(r),after=generation(r+1),queries=queries,query=' ‖ '.join(queries),docs=docs))
 t=dict(id=k,question=qn,stages=stages,docs=seen,final=dict(submitted=x['final_answer'] is not None,text=x['final_answer'] or '未有效交卷'))
 for r,d in enumerate(stages,1):
  segment=a.m.render_docs(t,r)[0]
  assert all(w['text'].rstrip() in segment for w in d['docs'])
 write(out/'inputs'/(k+'.json'),t)
 logs[k]=a.locations(t,sha(f),dict(stop=x['termination'],input_sha=sha(fp)))
 assert len(rs)==len(stages)+int(bool(logs[k]['tail']))
 idx[k]=dict(dataset='BCP',qid=qid,run=rid,job=x['actor_slurm_job'],outcome=x['outcome'],stop=x['termination'],rounds=len(rs),calls=len(tuples),stage_map=rmap,source_sha=sha(f),auto=True,fixture_sha=sha(fp))
 auto[k]=qn
assert len(idx)==40 and len(auto)==37 and len(fixed)==3 and len(set(auto.values()))==37
assert sum(x['calls'] for k,x in idx.items() if k.startswith('BCP'))==137
for k,q in auto.items():write(out/'QUESTIONS'/(k+'.json'),dict(question=q))
write(out/'LOCATIONS.json',logs);write(out/'AUTO_LOCATIONS.json',logs);write(out/'FIXED_LOCATIONS.json',fixed)
write(out/'ROSTER.json',idx)
write(out/'SOURCES.json',dict(commits=pins['sources'],bcp='5691e5b265e6b0d49d5f58370465f67ce890b96f',selection_sha=sha(sel),split=sha(L/'chain-v11-20261124-89561ca1/split.json')))
for pop in ('new','BCP','fixed'):
 v=[(k,x) for k,x in idx.items() if (pop=='fixed' and not x['auto']) or (k.startswith(pop) and x['auto'])]
 print(pop,len(v),sum(x['calls'] for k,x in v),sum(x['rounds'] for k,x in v),sum(len(x['stage_map']) for k,x in v))
print('READY')
