from pathlib import Path as P
import os,sys,json,hashlib,collections
from tokenizers import Tokenizer
tok=Tokenizer.from_file(os.environ['b']+'/models/Qwen3.8-27B/tokenizer.json')
def rd(p):return json.loads(P(p).read_bytes())
def save(p,obj):
 p=P(p);p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def tokens(s):return len(tok.encode(s or '',add_special_tokens=False).ids)
def summary(rows):
 return dict(attempts=len(rows),**{k:sum(r[k] for r in rows) for k in ['input','reasoning','content','completion']},wall=max(r['end'] for r in rows)-min(r['start'] for r in rows))
logs=rd('LOCATIONS.json')
u=rd('U6T/STATS.json')
us=[]
for a0 in u['requests']:
 k=a0['key']
 x=rd('U6T/RAW/U6T-1/'+k+'.json')
 msg=x['raw_response']['choices'][0]['message']
 assert x['request']['messages']==[dict(role='system',content=P('U6_SOURCE/PROMPT_NEEDS_U6.md').read_bytes().decode()),dict(role='user',content=rd('QUESTIONS/'+k+'.json')['question'])]
 assert x['request']['chat_template_kwargs']=={'enable_thinking':True}
 assert x['request']['temperature']==0.6 and x['request']['top_p']==0.95 and x['request']['max_tokens']+a0['input']==98304
 assert not set(x['request']).intersection(('seed','thinking_token_budget'))
 us.append(dict(**a0,reasoning=tokens(msg.get('reasoning') or msg.get('reasoning_content')),content=tokens(msg.get('content'))))
stats={'U6T':dict(attempts=len(us),wall=u['wall_seconds'],**{k:sum(x[k] for x in us) for k in ['input','reasoning','content','completion']})}
save('COST/U6T.json',us)
sys.path.insert(0,str(P('ledgercredit').resolve()))
import pipeline as a
if P('COST/m2.json').is_file():
 rows=[];m2=rd('COST/m2.json'); ss=rd('run/salt.json')['value']
 jobs={}
 for k0 in rd('USED_LOCATIONS.json'):
  traj=a.m.load_traj(P.cwd()/'inputs',k0)
  reqs=a.m.load_needs(P.cwd()/'NEEDS_REF',k0)
  mcfg=rd('CONFIG_M2_V1.json')
  pro={int(n[1:]):P('PROMPTS',p['prompt']).read_bytes().decode() for n,p in mcfg['columns'].items()}
  for s0 in range(1,len(traj['stages'])+1):
   for c0 in range(1,5):
    item=a.m.make_spec(pro,traj,reqs,'pass1',c0,s0)
    if item['skip']:continue
    if c0!=3:item['messages'][1]['content']=item['messages'][1]['content'].removesuffix(a.m.ASK[c0])
    cfg=mcfg['columns']['C'+str(c0)]
    item.update(think=cfg['enable_thinking'],salt=ss,budget=cfg['thinking_token_budget'])
    jobs[item['job_id']]=item
 assert set(jobs)==set(rd('run/ORDER.json'))
 for i,jid in enumerate(rd('run/ORDER.json')):
  x=rd('run/RAW_M2IND/pass1/'+jid+'.json')
  q=x['request'];c=int(jid[-1])
  assert x['valid'] and q==a.payload(jobs[jid],x['usage']['prompt_tokens'])
  assert q['temperature']==.6 and q['top_p']==.95 and q['max_tokens']+x['usage']['prompt_tokens']==98304
  assert q['chat_template_kwargs']['enable_thinking']==(c>=3) and q.get('thinking_token_budget')=={3:4096,4:1024}.get(c)
  assert x['replica']==i%2
  save('M2_REQUESTS/'+jid+'.json',q)
  for field,folder in [('content','M2_OUTPUTS'),('reasoning_content','M2_THINK')]:
   p=P(folder,jid+'.txt');p.parent.mkdir(exist_ok=True,parents=True);p.write_text(x.get(field) or '')
  for y in x['attempts']:
   u=y.get('usage') or {}
   rows.append(dict(key=jid,attempt=y['attempt'],column=c,start=y['sent_at'],end=y['completed_at'],input=u.get('prompt_tokens',0),completion=u.get('completion_tokens',0),reasoning=tokens(y.get('reasoning_content')),content=tokens(y.get('content')),reasons=y['reasons'],finish=y['finish_reason']))
 for c in range(1,5):stats['C'+str(c)]=summary([x for x in rows if x['column']==c])
 stats['M2']=summary(rows);stats['M2']['wall']=m2['wall']
 save('COST/M2_TOKENS.json',rows)
 print('M2 audit OK',len(rows))
if P('EVENTS.json').is_file():
 j=rd('COST/m3.json')
 stats['M3']=summary(j['attempts'])
 g=rd('config.json')['judge'][0]
 for k in logs:
  x=rd('RAW/'+g+'/'+k+'.json');q=x['request']
  assert q==rd('REQUESTS/'+g+'/'+k+'.json')
  assert q['temperature']==.6 and q['top_p']==.95 and q['max_tokens']+x['raw_response']['usage']['prompt_tokens']==98304
  assert q['chat_template_kwargs']['enable_thinking'] and 'thinking_token_budget' not in q
  assert q['messages']==[dict(role='system',content=P('PROMPT_M3_P20_1.md').read_bytes().decode()),dict(role='user',content=P('RENDERED/'+k+'.md').read_bytes().decode())]
  if k in rd('FIXED_LOCATIONS.json'):assert P('FIXED',k+'.md').read_bytes()==q['messages'][1]['content'].encode()
  else:assert rd('NEEDS_REF/'+k+'.json')==rd('U6T/GIVEN/'+k+'.json')
  msg=x['raw_response']['choices'][0]['message']
  assert P('OUTPUTS',g,k+'.md').read_bytes().decode()==msg['content']
  p=P('THINK',g,k+'.txt');p.parent.mkdir(exist_ok=True,parents=True);p.write_text(msg.get('reasoning') or msg.get('reasoning_content') or '')
 print('M3 audit OK',len(j['attempts']))
save('COST/SUMMARY.json',stats)
print(stats)
