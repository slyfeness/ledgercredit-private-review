import os,sys,types,json
from pathlib import Path as P
from types import SimpleNamespace as NS
root=P.cwd()
sys.path[:0]=[str(root/'U6_SOURCE'),str(root/'U6_SOURCE/ledgercredit')]
p=root/'U6_SOURCE/quick_u6.py'
s=p.read_text();assert s.count('214928')==1
q=types.ModuleType('u6');q.__file__=str(p)
exec(compile(s.replace('214928',os.environ['SLURM_JOB_ID']),str(p),'exec'),q.__dict__)
arm='U6T-1'
def validate(jobs,reqs,salts):
 assert len(reqs)==len(jobs)==37
 for (g,k,i),req in zip(jobs,reqs):
  assert q.read(root/'QUESTIONS'/(k+'.json'))=={'question':req['messages'][1]['content']}
  assert q.read(root/'inputs'/(k+'.json'))['question']==req['messages'][1]['content']
  assert req['chat_template_kwargs']==dict(enable_thinking=True)
  if k.startswith('new'):
   old=q.read(P(os.environ['u'])/'REQUESTS'/arm/(k+'.json'))
   assert dict(old,cache_salt=salts[g])==req
q.validate_batch=validate
args=NS(name='E2E-40-01',stage='needs',groups=[arm],thinking='by_group',thinking_by_group={arm:True},budget=None,inputs='QUESTIONS',system='U6_SOURCE/PROMPT_NEEDS_U6.md',compare=None,column=None,width=None)
out=root/'U6T'
if sys.argv[-1]=='check':
 print(len(q.records(args)));quit()
if not (out/'STATS.json').exists():q.run(args,out,P(sys.argv[-1]))
for j in q.read(out/'STATS.json')['requests']:
 k=j['key'];raw=q.read(out/'RAW'/arm/(k+'.json'))['raw_response']
 msg=raw['choices'][0]['message']
 q.save(out/'THINK'/arm/(k+'.txt'),msg.get('reasoning') or msg.get('reasoning_content') or '')
 q.save(out/'OUTPUTS'/arm/(k+'.md'),msg.get('content') or '')
 items=q.read(out/'PARSED'/arm/(k+'.json'))['data']['items']
 q.save(out/'GIVEN'/(k+'.json'),dict(question=q.read(root/'QUESTIONS'/(k+'.json'))['question'],needs=[r['raw'] for r in items]))
print('U6T DONE')
