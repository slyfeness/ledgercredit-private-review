from pathlib import Path
import json,random,os,ast,html,unicodedata,re,urllib.parse as url,hashlib,multiprocessing as mp
import pyarrow as pa, pyarrow.compute as pc
p=Path(os.environ["W"])/"InfoSeek-Hard-18K.jsonl"
b=Path(os.environ['b'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def nm(t):return ''.join(c for c in unicodedata.normalize('NFKD',html.unescape(t).lower()) if not unicodedata.combining(c)).replace('"','').strip()
def scan(f):
 hits=set();n=0
 for z in pa.ipc.open_stream(pa.memory_map(str(f))):
  col=z.column(z.schema.get_field_index('contents'));n+=len(col)
  titles=pc.list_element(pc.split_pattern(col,'\n',max_splits=1),0).unique().to_pylist()
  hits.update(t for t in map(nm,titles) if t in want)
 return hits,n
def dump(name,v):Path(name+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=1))
d={}
for i,line in enumerate(p.open('rb'),1):
 r=json.loads(line);t=r['root']
 if isinstance(t,str):
  try:t=ast.literal_eval(t)
  except Exception:t=json.loads(t)
 titles=set()
 def walk(x,dep):
  if x.get('href'):
   z=url.unquote(x['href']).split('#')[0].replace('_',' ').strip()
   titles.add(z)
  return max([dep]+[walk(v,dep+(v.get('entity') not in (None,'None'))) for v in x.get('children',[])])
 depth=walk(t,1);q=t['question'];ans=t['entity']
 assert titles and q and ans and isinstance(ans,str),i
 d.setdefault(q,dict(qid=f'IS-{i:05}',question=q,reference=[ans],titles=sorted(titles),pages=len(titles),depth=depth,tree=t,line=i,source_sha256=hashlib.sha256(line).hexdigest()))
print('unique',len(d),i)
want={nm(t) for v in d.values() for t in v['titles']}
import pyarrow.parquet as pq
F=Path(os.environ['F'])
previous=json.loads((Path(os.environ['W'])/'cov.json').read_bytes())
assert sha(p)==previous['sha'] and len(d)==previous['unique']
found=set()
n=0
for j in range(256):
 t=pq.read_table(F/'passages'/f'{j:03}.parquet',columns=['title'],use_threads=False)
 n+=len(t)
 found.update(k for k in map(nm,t.column(0).unique().to_pylist()) if k in want)
 if j%32==31:print(j,n,len(found))
assert n==14177212
ok=[v['qid'] for v in d.values() if all(nm(t) in found for t in v['titles'])]
old=set(json.loads((Path(os.environ['W'])/'eligible.json').read_bytes()))
sample={v['qid'] for v in json.loads((Path(os.environ['W'])/'info.json').read_bytes())}
dump('cache/matched_titles',sorted(found))
dump('cache/eligible',ok)
stats=dict(lines=i,unique=len(d),eligible=len(ok),rate=len(ok)/len(d),docs=n,sha=sha(p),old=len(old),both=len(old.intersection(ok)),old_200_eligible=len(sample.intersection(ok)),titles=len(want),present=len(found))
print(stats)
dump('cache/filter',stats)
