"""Private timing fixture. Only from the archived first 9B step and the official MuSiQue train file."""
import hashlib,html,json,os,re,statistics
from pathlib import Path
from collections import Counter
out=Path(os.environ['OUT'])
base=Path(os.environ['CASE'])
t=Path(os.environ['b'])/'data/musique_ans_v1.0/musique_ans_v1.0_train.jsonl'
def sha(x):return hashlib.sha256(x).hexdigest()
def dump(path,obj):path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def summary(xs):return dict(total=sum(xs),min=min(xs),median=statistics.median(xs),max=max(xs))
paper=Path('staging/audit-v2-papers/2610.25269v1.html').read_bytes()
assert sha(paper)=='8a96e795149ae5bb43d41f90fb57093c876a30d4ec39868550d3193bea7f79f5'
s=paper.decode()
s=s[s.index("You are an evidence matching expert"):].split('</foreignObject>',1)[0]
template='\n\n'.join(html.unescape(re.sub(r'<[^>]*>','',p)).strip() for p in re.split(r'<br class="ltx_break">',s))
assert template.endswith('[End of Citation Content]')
assert template.count('{claims_text}')==template.count('{citation_content}')==1
template.format(claims_text='E1',citation_content='[1]')
private=out/'private';private.mkdir(mode=0o700,exist_ok=True)
(private/'template.txt').write_text(template)
manifest={k:v for k,v in json.loads((out.parent/(base.parents[2].name+'-9B')/'EG-GRPO-1-B.json').read_text())['sha256'].items() if k.startswith('trajectory-')}
assert len(manifest)==128
items=[]
for f in sorted(base.glob('trajectory-*.json')):
 raw=f.read_bytes()
 assert sha(raw)==manifest[f.name]
 doc=json.loads(raw)
 assert len(doc['rows'])==1
 row=doc['rows'][0]
 items.append((str(row['qid']),[m['content'] for m in row['messages'] if m['role']=='tool']))
ids=Counter(x for x,_ in items)
assert len(ids)==16 and set(ids.values())=={8}
support={}
dig=hashlib.sha256()
with t.open('rb') as infile:
 for ln in infile:
  dig.update(ln)
  q=json.loads(ln);i=str(q['id'])
  if i not in ids:continue
  assert i not in support
  support[i]=[p['title']+'\n'+p['paragraph_text'] for p in q['paragraphs'] if p['is_supporting']]
assert set(support)==set(ids) and all(support.values())
jobs=[]
for index,(uid,blocks) in enumerate(items):
 evidence='\n\n'.join(f'E{k}: {v}' for k,v in enumerate(support[uid],1))
 citations='\n\n'.join(f'[{k}] {x}' for k,x in enumerate(blocks,1))
 msg=template.format(claims_text=evidence,citation_content=citations)
 jobs.append(dict(index=index,n_claims=len(support[uid]),n_citations=len(blocks),prompt=msg))
assert len(jobs)==128
dump(private/'requests.json',jobs)
audit=dict(paper_sha=sha(paper),template_sha=sha(template.encode()),source=t.name,train_sha=dig.hexdigest(),
           verified_ids=len(ids),submitted_rows=len(jobs),support_count=dict(Counter(map(len,support.values()))),
           citations=summary([r['n_citations'] for r in jobs]),empty_citations=sum(not r['n_citations'] for r in jobs),
           prompt_chars=summary([len(r['prompt']) for r in jobs]),request_set_sha=sha((private/'requests.json').read_bytes()))
print(audit)
dump(out/'SOURCE.json',audit)
