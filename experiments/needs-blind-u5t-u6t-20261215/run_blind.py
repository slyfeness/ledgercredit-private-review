import os,fcntl,json,hashlib,sys
from pathlib import Path
from types import SimpleNamespace as NS
from pipeline import save
import quick_blind as q
root=Path.cwd()
name='needs-blind-u5t-u6t-20261215'
out=root/'runs'/name
d=root/'blind76'
frozen=d/'frozen'
groups=['U5T-1','U5T-2','U6T-1','U6T-2']
sha=lambda b:hashlib.sha256(b).hexdigest()
prompt_h={'U5':'f415aa8c19aabec9c11b76065abe7032480367ddc58ec9d0a6449f8a4b7a82f4','U6':'243fa5e42d1314e724d75ae75556b7d8112f14ba05c3f0593875c50cbdb2731e'}
sources={'U5':'e5b4935a606759e3506475afd7d4acc2bef8ff20','U6':'039fba0513a1f24fa5661785086b58b2a59f8e40','U7':'12b192a8275d5b7dc64b5b74cfe37ddef7010d00'}
prompts={v:(d/('PROMPT_NEEDS_'+v+'.md')).read_bytes() for v in prompt_h}
assert {v:sha(b) for v,b in prompts.items()}==prompt_h
assert sha((root/'audit.py').read_bytes())=='ce24cbdd61a02c1eac0216e4cf7250988a961c5a6315eee21cd141e51f63417c'
assert sha((frozen/'SELECTION.json').read_bytes())=='f9ba6e8fcf99708320fa74ef8c9b5be41bada64515f1a9f61d5ac99fa39d3590'
sel=q.read(frozen/'SELECTION.json')
assert sha((frozen/'QUESTIONS.json').read_bytes())==sel['question_file_sha256']
assert sha((frozen/'BLIND_KEY.json').read_bytes())==sel['key_sha256']
questions=q.read(frozen/'QUESTIONS.json')
keys=list(questions)
assert len(keys)==20 and len(set(sel['draw']))==20 and not any(sel['overlap'].values())
prev=root/'runs/needs-u7-20261215'
man=(prev/'SHA256SUMS').read_bytes()
assert sha(man)=='c533182af0487cc71604e8617c1561726d48cbd66d28c2d6d8f0067718da72db'
expected={f:h for h,f in (s.split('  ',1) for s in man.decode().splitlines())}
def previous(n):
 b=(prev/n).read_bytes()
 assert sha(b)==expected[n]
 return json.loads(b)
prior={j:previous('REQUESTS/U7T-1/new20c_%02d.json'%j) for j in range(1,21)}
def verify_req(r,g,k,salt):
 prev_req=prior[keys.index(k)+1]
 assert r['max_tokens']>0 and r==dict(prev_req,cache_salt=salt,max_tokens=r['max_tokens'],messages=[dict(role='system',content=prompts[g[:2]].decode()),dict(role='user',content=questions[k]['question'])])
 assert r['chat_template_kwargs']=={'enable_thinking':True} and 'thinking_token_budget' not in r and 'seed' not in r
 assert r['temperature']==0.6 and r['top_p']==0.95 and sha(r['messages'][1]['content'].encode())==questions[k]['sha256']
def validate_batch(jobs,requests,salts):
 assert len(jobs)==len(requests)==80 and len(set(salts.values()))==4
 assert jobs==[(g,k,i%2) for i,k in enumerate(keys) for g in groups]
 for (g,k,i),r in zip(jobs,requests):verify_req(r,g,k,salts[g])
 print('80 verified: frozen prompts, question only, U7T params',flush=True)
if __name__=='__main__':
 os.umask(0o077)
 assert not out.exists()
 for k in keys:save(frozen/'inputs'/(k+'.json'),dict(question=questions[k]['question']))
 args=NS(name=name,stage='needs',groups=groups,thinking='by_group',thinking_by_group={g:True for g in groups},budget=None,inputs='blind76/frozen/inputs',system={g:'blind76/PROMPT_NEEDS_'+g[:2]+'.md' for g in groups},compare=None,column=None,width=None)
 q.validate_batch=validate_batch
 with (root/'quick.lock').open('a') as f:
  fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  q.run(args,out,root/'resident')
 save(out/'RUN_META.json',dict(job=os.environ['SLURM_JOB_ID'],step=os.environ['SLURM_STEP_ID'],limit=40))
