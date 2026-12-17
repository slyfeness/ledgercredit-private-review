"""Verify stored passages against the actual Wiki18 corpus. No services or sampled rollouts."""
from pathlib import Path
import hashlib,json,os,re
p=Path(os.environ['OUT'])
base=Path(os.environ['b'])/'data/searchr1_wiki18_e5'
asset=json.loads((base/'ASSETS_READY.json').read_text())
rows=json.loads((p/'replay1/private_rows.json').read_text())
s=rows[127]['information']
assert rows[127]['action']=='<search></search>'
formatted=json.loads(s[s.index('{'):s.rindex('}')+1])['result']
docs=re.split(r'(?:^|\n)Doc [1-3]: ',formatted)[1:]
docs=[x.rstrip('\n') for x in docs]
assert len(docs)==3
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
hits=[]
h=hashlib.sha256()
source=base/'wiki-18.jsonl'
with source.open('rb') as f:
 for line_num,raw in enumerate(f,1):
  h.update(raw)
  if b'Uppar' not in raw:continue
  obj=json.loads(raw)
  s=obj['contents'].strip()
  for i,doc in enumerate(docs):
   if s==doc or s.split('\n',1)[-1]==doc.split('\n',1)[-1]:
    hits.append(dict(rank=i+1,corpus_line=line_num,doc_id=obj['id'],same=s==doc,contents_sha256=sha(s),observed_sha256=sha(doc)))
assert h.hexdigest()==asset['corpus_sha256']
data=dict(corpus=asset['corpus_source'],revision=asset['corpus_revision'],sha256=h.hexdigest(),lines=line_num,hits=hits)
print(data,flush=True)
(p/'CORPUS_CHECK.json').write_text(json.dumps(data,indent=2)+'\n')
