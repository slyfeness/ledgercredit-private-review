"""Count tokens in situ, keeping original serializer and an offline Unicode diagnostic separate."""
from pathlib import Path
import os,json,re,statistics,math,yaml,hashlib,subprocess
from collections import Counter
from tokenizers import Tokenizer
p=Path(os.environ['OUT'])
def read(s):return json.loads((p/s).read_text())
def save(s,data):(p/s).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
rows=read("replay1/private_rows.json")
prev=read("LENGTHS.json")
cfg=yaml.safe_load((p/'replay1/RESOLVED_CONFIG.yaml').read_text())
t=Tokenizer.from_file(str(Path(cfg['actor_rollout_ref']['model']['path'])/'tokenizer.json'))
def enc(x):return t.encode(x,add_special_tokens=False)
def n(x):return len(enc(x).ids)
def offsets(e,l,h):return sum(l<=start<h for start,_ in e.offsets)
def stats(arr):
 vals=sorted(arr)
 return dict(n=len(vals),min=min(vals),median=statistics.median(vals),p95=vals[math.ceil(.95*len(vals))-1],max=max(vals),sum=sum(vals))
def spans(z,start,end):
 pos=[m.start()+start for m in re.finditer(r'Doc [1-3]: ',z[start:end])]
 assert len(pos)==3
 return list(zip(pos,pos[1:]+[end]))
def get(row,rec):
 i=row['index']+1
 assert rec['row']==i
 a,o,z=row['action'],row['information'],row['prompt']
 assert hashlib.sha256(z.encode()).hexdigest()==row['prompt_sha']
 b=z.index(f'Step 1:{a} {o}\n')+len(f'Step 1:{a} ')
 e=enc(z)
 assert len(e.ids)==row['prompt_tokens']
 h=b+len(o)
 v=offsets(e,b,h)
 assert v==rec['observation']
 q=dict(row=i,done=row["done"],kind=rec['kind'],valid=row['valid'],has_docs=bool(o),actual=v,alone=n(o),prompt=len(e.ids),unescaped=v,unescaped_prompt=len(e.ids),escapes=0)
 if not o:
  assert v==0
  return q
 assert o.startswith('<information>') and o.endswith('</information>')
 obj=json.loads(o[o.index('{'):o.rindex('}')+1])
 assert o=='<information>'+json.dumps(obj)+'</information>'
 plain='<information>'+json.dumps(obj,ensure_ascii=False)+'</information>'
 zu=z[:b]+plain+z[h:];eu=enc(zu)
 fields=re.split(r'(?:^|\n)Doc [1-3]: ',obj['result'])[1:]
 assert len(fields)==3
 docs=[s.rstrip('\n') for s in fields]
 assert ''.join('Doc %d: %s\n'%(i+1,d) for i,d in enumerate(docs))==obj['result']
 sa=spans(z,b,b+o.rindex('"}'));su=spans(zu,b,b+plain.rindex('"}'))
 details=[]
 for j,(d,(l,r),(lu,ru)) in enumerate(zip(docs,sa,su),1):
  title,_,body=d.partition('\n')
  details.append(dict(rank=j,words=len(body.split()),chars=len(d),text_tokens=n(d),labeled_tokens=offsets(eu,lu,ru),actual=offsets(e,l,r),
   escapes=len(re.findall(r'\\u[0-9a-fA-F]{4}',z[l:r])),kannada=sum(0xc80<=ord(c)<=0xcff for c in d)))
 assert [k['actual'] for k in details]==rec['docs']
 q.update(docs=details,unescaped=offsets(eu,b,b+len(plain)),unescaped_prompt=len(eu.ids),escapes=sum(x['escapes'] for x in details))
 q['wrapper']=v-sum(x['actual'] for x in details)
 q['unescaped_wrapper']=q['unescaped']-sum(x['labeled_tokens'] for x in details)
 assert q['unescaped_prompt']==rec['unescaped_diagnostic_total']
 return q
assert len(rows)==len(prev)==128
allrows=[get(row,rec) for row,rec in zip(rows,prev)]
res=[x for x in allrows if x['has_docs']]
def summary(xs):
 return {k:stats([x[k] for x in xs]) for k in ['actual','alone','unescaped','prompt','unescaped_prompt']}
out=dict(all=summary(allrows),nonempty=summary(res),nonempty_valid=summary([x for x in res if x['valid']]),no_return=Counter((x['kind']+'_'+str(x['done'])) for x in allrows if not x['has_docs']),
 docs=stats([d['words'] for x in res for d in x['docs']]),row128=allrows[-1],
 extra=sum(x['actual']-x['unescaped'] for x in res),over=[x['row'] for x in allrows if x['prompt']>4096],
 over_unescaped=[x['row'] for x in allrows if x['unescaped_prompt']>4096],
 extreme=[(x['row'],x['actual'],x['unescaped']) for x in sorted(res,key=lambda x:-x['actual'])[:6]])
print(out)
save('OBS_STATS.json',out)
save('OBS_ROWS.json',allrows)
