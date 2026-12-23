import os,sys,json,time,hashlib,collections,random
from pathlib import Path
O,D,E=[Path(os.environ[k]) for k in ('O','D','E')]
sys.path.insert(0,str(D))
from shortcut import request,nm,strip
def load(p):return json.loads(Path(p).read_bytes())
def write(p,v):
 f=Path(p);t=f.with_suffix('.pending');t.write_text(json.dumps(v,ensure_ascii=False));t.replace(f)
p=O/'InfoSeek-Hard-18K.jsonl'
assert hashlib.sha256(p.read_bytes()).hexdigest()==load(E/'INFOSEEK.json')['sha']
src=(O/'select_ds.py').read_text()
exec(src[:src.index('fs=sorted(')].replace("p=Path('InfoSeek-Hard-18K.jsonl')","p=O/'InfoSeek-Hard-18K.jsonl'"))
from shortcut import nm,strip
ids=load(E/'eligible.json')
lookup={r['qid']:r for r in d.values() if r['qid'] in set_ids} if (set_ids:=set(ids)) else {}
assert len(lookup)==len(set_ids)==len(ids)==16303
old=load(D/'info.json');oldids=[r['qid'] for r in old]
assert [lookup[i] for i in oldids]==old
oldres=load(D/'shortcuts.json')
write('catalog.json',lookup)
for _ in range(240):
 try:
  if request('go2/retrieval-residency',resident=True)['resident']:break
 except OSError:time.sleep(1)
else:raise RuntimeError('not ready')
out={}
t=time.time()
# Same source code for the actual query and whole-word screen.
src=(D/'shortcut.py').read_text()
body=src[src.index('   docs=request'):src.index(' assert len(out)')]
exec("def original(batch):\n"+body)
for label,order in [('check',oldids),('pool',[q for q in ids if q not in set(oldids)])]:
 for j in range(0,len(order),16):
  batch=[lookup[i] for i in order[j:j+16]]
  path=Path('chunks')/f'{label}-{j:05}.json'
  if not path.exists():
   original(batch)
   write(path,{x['qid']:out[x['qid']] for x in batch})
  else:
   out.update(load(path))
  if j%1024==0:print(label,j,len(out),round(time.time()-t,1),flush=True)
 if label=='check':
  diff=[q for q in oldids if oldres[q]['hit']!=out[q]['hit']]
  check=dict(queries=len(oldids),diff=diff,hit=sum(out[q]['hit'] for q in oldids),same_ids=sum([z['document']['id'] for z in oldres[q]['docs']]==[z['document']['id'] for z in out[q]['docs']] for q in oldids))
  write('same200.json',check);print(check)
  assert not diff and check['hit']==98
assert set(out)==set_ids
kept=[q for q in ids if not out[q]['hit']]
seen=set(oldids)&set(kept)
assert len(seen)==102
val=random.Random(20261222).sample(sorted(set(kept)-seen),100)
train=[q for q in kept if q not in set(val)]
assert set(kept)==set(train)|set(val) and not set(train)&set(val) and seen<=set(train)
write('split.json',dict(train=train,val=val))
write('flags.json',{q:dict(hit=out[q]['hit'],ranks=out[q]['ranks'],ds_cmp_02=q in oldids,split='excluded' if out[q]['hit'] else 'val' if q in val else 'train') for q in ids})
def stats(qs):
 c=collections.Counter(lookup[q]['reference'][0] for q in qs)
 return dict(n=len(qs),depth=dict(sorted(collections.Counter(lookup[q]['depth'] for q in qs).items())),literal=sum(lookup[q]['reference'][0] in lookup[q]['question'] for q in qs),repeated_questions=sum(n for n in c.values() if n>1),repeated_values=sum(n>1 for n in c.values()),extra_occurrences=len(qs)-len(c),ds_cmp_02=len(set(qs)&set(oldids)))
s={k:stats(q) for k,q in [('source',ids),('hit',[x for x in ids if out[x]['hit']]),('kept',kept),('train',train),('val',val)]}
s.update(seed=20261222,check=check,seconds=time.time()-t)
write('screen.json',s);print(s)
