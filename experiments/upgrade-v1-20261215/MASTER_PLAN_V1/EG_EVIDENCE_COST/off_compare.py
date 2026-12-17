"""Private replies -> anonymous counts. No prompt, reference, completion text or reward is exported."""
import os, re, sys, json, ast, statistics, hashlib
from collections import Counter
from pathlib import Path
from judge_d import tokenizer,from_choice
p=Path(os.environ['OUT'])
def read(x):return json.loads((p/x).read_text())
def save(x,v):(p/x).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
tok=tokenizer()
def enc(s):return tok.encode(s,add_special_tokens=False).ids
def score_src(name):
 src=(p/name).read_text()
 return ast.get_source_segment(src,next(x for x in ast.parse(src).body if getattr(x,'name','')=='score'))
assert score_src('ev_open.py')==score_src('ev_off.py')
exec(score_src('ev_open.py'))
assert hashlib.sha256((p/'private/requests.json').read_bytes()).hexdigest()==read('SOURCE.json')['request_set_sha']
jobs=read('private/requests.json')
assert len(jobs)==128 and sum(x['n_claims'] for x in jobs)==256
def strict_json(text,n,k):
 # Check duplicate object keys, ID range and one citation at most. Never rewrite a list.
 sec=text.rsplit('Final JSON-format Summary',1)[-1]
 def unique(pairs):
  if len(pairs)!=len(dict(pairs)):raise ValueError
  return dict(pairs)
 if '{' not in sec:return None,'no_object'
 try:v,last=json.JSONDecoder(object_pairs_hook=unique).raw_decode(sec[sec.index('{'):])
 except ValueError:return None,'malformed_or_duplicate'
 if not isinstance(v,dict) or set(v)!={f'E{i+1}' for i in range(n)}:return None,'keys'
 for a in v.values():
  if type(a)!=list or any(type(i)!=int for i in a):return None,'type'
  if len(a)>1:return None,'multiple'
  if a and not 1<=a[0]<=k:return None,'range'
 return tuple((v[f'E{i+1}'] or [None])[0] for i in range(n)),'ok'
assert strict_json('{"E1":[1],"E2":[]}',2,1)==((1,None),'ok')
for x in ('[1,2]','[0]','[true]','[3]','null'):
 assert strict_json('{"E1":'+x+',"E2":[]}',2,2)[0] is None
assert strict_json('{"E1":[],"E1":[1]}',1,1)[0] is None
markers=re.compile(r'<(?:/?tool_call\b|/?function[=>\s]|/?parameter[=>\s]|/?search>|/?tool_response\b)|"tool_calls?"\s*:|"name"\s*:\s*"(?:search|visit)"|"(?:query_list|arguments)"\s*:',re.I)
def inspect(tag,file,sub):
 raw=read(file)
 rows=raw['rows'];assert len(rows)==128
 out=[];prefixes=[]
 for i,(req,r) in enumerate(zip(jobs,rows)):
  assert req['index']==r['index']==i
  reply=read('private/'+sub+'/%03d.json'%i)
  ch=reply['choices'][0];ids=ch['token_ids'];pr=reply['prompt_token_ids']
  assert len(ids)==r['completion_tokens'] and len(pr)==r['prompt_tokens']
  end=enc('<think>\n\n</think>\n\n' if tag=='off' else '<think>\n')
  assert pr[-len(end):]==end
  prefixes.append(pr[:-len(end)])
  n=req['n_claims'];k=req['n_citations']
  whole=tok.decode(ids,skip_special_tokens=False)
  if tag=='off':
   body=whole
   status='incomplete' if ch['finish_reason']!='stop' else ('ok' if score(body,n) is not None else 'unparsed')
  else:
   body,info=from_choice(ch,lambda txt:score(txt,n))
   status=info['status']
  assert status==r['status']
  v,e=strict_json(body,n,k) if status=='ok' else (None,status)
  values=score(body,n) if status=='ok' else None
  lists=[values[f'E{q+1}'] for q in range(n)] if values is not None else None
  out.append(dict(lists=lists,n_citations=k,index=i,status=status,strict=e,tool_generated=bool(markers.search(whole)),tool_body=bool(markers.search(body)),
     tool_api=bool(ch['message'].get('tool_calls')),has_close=tok.token_to_id('</think>') in ids,
     claim_ids=v,tokens=len(ids),seconds=r['seconds']))
 gen=[x['tokens'] for x in out]
 summary=dict(count=len(out),success=sum(x['status']=='ok' for x in out),structure=sum(x['strict']=='ok' for x in out),
   issues=dict(Counter(x['strict'] for x in out)),wall=raw['wall'],concurrency=raw['concurrency'],median_s=statistics.median(x['seconds'] for x in out),
   longest=max(x['seconds'] for x in out),median_tokens=statistics.median(gen),max_tokens=max(gen),total_tokens=sum(gen),
   support=sum(j!=None for x in out for j in (x['claim_ids'] or ())),finish=dict(Counter(x['finish'] for x in rows)),
   **{key:sum(r[key] for r in out) for key in ('tool_generated','tool_body','tool_api','has_close')})
 print(tag,summary)
 return summary,out,prefixes
def compare(a,b):
 x=Counter(n=0,claims=0,presence=0,first=0,positive=0,first_positive=0,yes_no=0,no_yes=0,no_no=0,row_presence=0,row_first=0,different_first=0)
 differences=[]
 for r,t in zip(a,b):
  assert r['index']==t['index']
  u,v=r['claim_ids'],t['claim_ids']
  if u is None or v is None:continue
  x['n']+=1;x['row_first']+=u==v
  x['row_presence']+=list(map(bool,u))==list(map(bool,v))
  if u!=v:differences.append(r['index'])
  for i,j in zip(u,v):
   x['claims']+=1
   x['presence']+=bool(i)==bool(j);x['first']+=i==j
   x['positive']+=bool(i and j)
   x['first_positive']+=bool(i and j and i==j)
   x['different_first']+=bool(i and j and i!=j)
   x['no_no']+=i==j==None
   x['yes_no']+=bool(i and not j);x['no_yes']+=bool(j and not i)
 assert x['claims']==x['yes_no']+x['no_yes']+x['positive']+x['no_no']
 return dict(**x,differing_rows=differences)
def individual(a,b):
 x=Counter(claims=0,presence=0,yes_no=0,no_yes=0,no_no=0,yes_yes=0,first=0,first_pairs=0,both=0,first_both=0,rows=0,row_presence=0,row_first=0,multis=0)
 for l,r in zip(a,b):
  if l['lists'] is None or r['lists'] is None:continue
  x['rows']+=1
  x['row_presence']+=list(map(bool,l['lists']))==list(map(bool,r['lists']))
  x['row_first']+=l['strict']==r['strict']=='ok' and l['lists']==r['lists']
  for u,v in zip(l['lists'],r['lists']):
   x['claims']+=1
   x['presence']+=bool(u)==bool(v)
   x['yes_no']+=bool(u and not v);x['no_yes']+=bool(v and not u)
   x['no_no']+=not (u or v);x['yes_yes']+=bool(u and v)
   if len(u)>1 or len(v)>1:x['multis']+=1
   if len(u)>1 or len(v)>1 or any(not 1<=k<=l['n_citations'] for k in u+v):continue
   x['first_pairs']+=1;x['first']+=u==v
   if u and v:x['both']+=1;x['first_both']+=u==v
 return dict(x)
a,u,pr=inspect('on','UNCAPPED.json','open')
b,v,pr2=inspect('on128','FULL128.json','all128')
assert pr==pr2
if not (p/'OFF.json').exists():sys.exit()
c,w,pr3=inspect('off','OFF.json','no_think')
template=(Path(os.environ['b'])/'models/Qwen3.8-27B/chat_template.jinja').read_text()
effort=re.search("set reasoning_instructions = '(Reasoning effort is set to xhigh[^']+)'",template)[1]
pre=enc('<|im_start|>system\n'+effort+'<|im_end|>\n')
assert len(pre)==42
for j,style_on,style_off in zip(jobs,pr,pr3):
 base=enc('<|im_start|>user\n'+j['prompt'].strip()+'<|im_end|>\n<|im_start|>assistant\n')
 assert style_on==pre+base and style_off==base
assert a['concurrency']==c['concurrency']==32
res=dict(on=a,off=c,on128=b,identical_user_payloads=len(pr),on_extra_system_tokens=len(pre),template_sha=hashlib.sha256(template.encode()).hexdigest(),all_fields=individual(u,w),on_repeat_fields=individual(u,v),aux_fields=individual(v,w),primary=compare(u,w),repeat=compare(u,v),aux=compare(v,w),
 request_set_sha=read('SOURCE.json')['request_set_sha'])
print(res['all_fields'],res['on_repeat_fields'])
save('THINK_STATS.json',res)
save('THINK_PAIRS.json',dict(on=u,off=w,on128=v))
