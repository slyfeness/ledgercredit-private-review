"""Aggregate lengths without exporting messages, questions, answers or retrieved text."""
from pathlib import Path
import os, re, json, yaml, statistics, hashlib, subprocess, sys
from tokenizers import Tokenizer
p=Path(os.environ['OUT'])
d=p/sys.argv[1]
old=Path(os.environ['OLD'])
assert (d/'DIAG_DONE').is_file() and not (d/'metrics.jsonl').exists()
src=json.loads((p/'UPSTREAM.json').read_text())
def orig(path):
 return subprocess.check_output(['git','-C',os.environ['OFF'],'show',src['commit']+':'+path],env=dict(os.environ,GIT_NO_LAZY_FETCH='1')).decode()
ns={}
exec(orig('agent_system/environments/env_package/search/projection.py'),ns)
exec(orig('agent_system/environments/prompts/search.py'),ns)
script=orig('examples/gigpo_trainer/run_search.sh')
for s in ['data.max_prompt_length=4096','data.max_response_length=512',"data.truncation='left'",'env.history_length=4','env.max_steps=4']:assert s in script
def turns(dr):
 return [{k:v for k,v in row.items() if k!='uid'} for f in dr.glob('turns-*.jsonl') for row in map(json.loads,f.read_text().splitlines()) if row['kind']=='round']
first,now=turns(old),turns(d)
data=json.loads((d/'private_rows.json').read_text())
assert len(first)==len(now)==len(data)==128
def cfg(dr):return yaml.safe_load((dr/'RESOLVED_CONFIG.yaml').read_text())
cfg1,cfg2=cfg(old),cfg(d)
def changes(a,b,k=''):
 if isinstance(a,dict) and isinstance(b,dict):
  return sum([changes(a.get(n),b.get(n),k+'.'+n) for n in sorted(set(a)|set(b))],[])
 return [] if a==b else [k]
t=Tokenizer.from_file(str(Path(cfg2['actor_rollout_ref']['model']['path'])/'tokenizer.json'))
def enc(x):return t.encode(x,add_special_tokens=False)
def analyze(r):
 i=r['index']
 a,o,z,q,x=[r[k] for k in ('action','information','prompt','task','full_text')]
 assert hashlib.sha256(z.encode()).hexdigest()==r['prompt_sha']
 assert ns['search_projection']([x])==([a],[r['valid']])
 official=ns['SEARCH_TEMPLATE'].format(task_description=q,memory_context=f'Step 1:{a} {o}\n',step_count=1)
 assert z.count(official.strip())==1
 assert z.count('<|im_start|>user')==1 and '<|im_start|>system' not in z
 a0=z.index(f'Step 1:{a} {o}\n')+len('Step 1:')
 a1=a0+len(a); b0=a1+1;b1=b0+len(o)
 q0=z.index(q);q1=q0+len(q);assert q1<=a0
 e=enc(z);N=len(e.ids);assert N==r['prompt_tokens']
 pos=[s for s,end in e.offsets]
 def count(l,h):return sum(l<=v<h for v in pos)
 A=count(a0,a1);B=count(b0,b1);Q=count(q0,q1)
 remove=max(N-4096,0)
 # Determine actual overlap of left truncation and question span.
 qi=[j for j,(s,end) in enumerate(e.offsets) if end>q0 and s<q1]
 docs=[b0+m.start() for m in re.finditer(r'Doc [1-3]: ',o)]
 end=o.rfind('"}')
 docs2=docs+[b0+end if end>0 and end>docs[-1]-b0 else b1] if docs else []
 counts=[count(l,h) for l,h in zip(docs2,docs2[1:])]
 kind='search' if a.startswith('<search>') else 'answer' if a else 'none'
 split=x.rfind('</think>')
 if a:
  m=re.search(fr'<{kind}>(.*?)</{kind}>',ns['_postprocess_action'](x),re.I|re.S)
  assert m and m[1].strip()==a[len(kind)+2:-len(kind)-3]
  phase='no_close' if split<0 else 'after' if m.start()>split else 'crosses_close' if m.end()>split else 'before'
 else:phase='none'
 first_end=x.find('</think>')
 phase1='none' if not a else 'no_close' if first_end<0 else 'after' if m.start()>first_end else 'crosses_close' if m.end()>first_end else 'before'
 no_escape=None
 if docs:
  op=o.index('{');cl=o.rindex('}')+1
  body=json.loads(o[op:cl])
  assert json.dumps(body)==o[op:cl]
  no_escape=len(enc(z[:b0+op]+json.dumps(body,ensure_ascii=False)+z[b0+cl:]).ids)

 assert z.endswith('<|im_start|>assistant\n<think>\n')
 tag_offsets=[[m0.group(),m0.start()] for m0 in re.finditer(r'</?(?:think|search|answer)>',x)][:10] if N>4096 else None
 return dict(row=i+1,first_ten_tags_chars=tag_offsets,first_close_relation=phase1,closes=x.count('</think>'),prefix_has_think=bool(a and '<think>' in x[:m.start()]),unescaped_diagnostic_total=no_escape,question_span_tokens=len(qi),response_tag_count=now[i]['tags'],query_chars=len(m[1].strip()) if kind=='search' else None,initial=now[i]['prompt'],generated=now[i]['tokens'],total=N,base=N-A-B,question_in_base=Q,
  action=A,observation=B,docs=counts,obs_other=B-sum(counts),unicode_escapes=len(re.findall(r'\\u[0-9a-fA-F]{4}',o)),
  kind=kind,valid=r['valid'],done=r['done'],phase=phase,think_tags_in_action=len(re.findall(r'</?think>',a)),
  action_openers=len(re.findall(r'<(?:answer|search)>',a,re.I)),entire_reply_action=bool(a and a==x.strip()),
  would_drop=remove,q_tokens_lost=sum(j<remove for j in qi),q_fully_lost=max(qi)<remove,
  exceeds_without_action=N-A>4096,exceeds_without_obs=N-B>4096,metadata_same=first[i]==now[i])
rows=[analyze(r) for r in data]
def summary(rr):
 if not rr:return {'n':0}
 def stat(col):
  v=[r[col] for r in rr]
  return dict(min=min(v),median=statistics.median(v),max=max(v),over=sum(y>4096 for y in v))
 return dict(n=len(rr),r1=stat('initial'),r2=stat('total'),base=stat('base'),actions=stat('action'),obs=stat('observation'),
  lost_q=sum(r['q_fully_lost'] for r in rr),pre_first_close=sum(r['first_close_relation']=='before' for r in rr),cross_first_close=sum(r['first_close_relation']=='crosses_close' for r in rr),before_or_cross=sum(r['phase'] in ('before','crosses_close') for r in rr),
  thought_tags=sum(r['think_tags_in_action']>0 for r in rr),whole=sum(r['entire_reply_action'] for r in rr))
overs=[r for r in rows if r['total']>4096]
s=dict(original=src['comparisons']['original_overflow'],config_keys_changed=changes(cfg1,cfg2),
 same_meta=sum(r['metadata_same'] for r in rows),same_initial=sum(first[i]['prompt']==now[i]['prompt'] for i in range(128)),
 same_5331=[r['row'] for r in rows if r['total']==5331],all=summary(rows),active=summary([r for r in rows if not r['done']]),overflow=summary(overs))
s['unescaped_diagnostic_max']=max(r['unescaped_diagnostic_total'] or r['total'] for r in rows)
s['steps']=[(x/'STEP').read_text().strip() for x in (old,d)]
s['only_path_changes']=all(k.startswith('.ray_kwargs.') or k=='.trainer.default_local_dir' for k in s['config_keys_changed'])
s['updated']=False
print(s)
for r in sorted(rows,key=lambda r:-r['total'])[:3]:print(r)
for k,v in [('LENGTHS',rows),('SUMMARY',s)]:
 (p/(k+'.json')).write_text(json.dumps(v,indent=2)+'\n')
