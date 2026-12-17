"""Replay the deployed CW client with a non-network transport, using the frozen A/C attempts."""
import ast,hashlib,os,sys,json,re,subprocess,types,threading,copy
from types import SimpleNamespace as Obj
from pathlib import Path
from collections import Counter
from openai.types.chat import ChatCompletion
from unittest.mock import patch
sys.path.insert(0,str(Path('code').resolve()))
import wire_hook
from judge_d import tokenizer,from_choice
dst=Path(os.environ['OUT'])
p=Path(os.environ['P'])
repo=Path(os.environ['src'])/'CW-GRPO'
source='verl/workers/reward_manager/llm_judge.py'
commit='7c149aefbec844f5a374f6d0b3a0e09ac6b92994'
official=subprocess.check_output(['git','-C',str(repo),'show',commit+':'+source]).decode()
local=(Path("work/CW-GRPO")/source).read_text()
def get_nodes(s):
 return {n.name:n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name in ('llm_judge','_parse_round_response','_trace_to_text')}
old,new=get_nodes(official),get_nodes(local)
assert len(old)==len(new)==3
evidence={}
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
for key in old:
 a,b=old[key],new[key]
 evidence[key]=dict(upstream_line=a.lineno,local_line=b.lineno,upstream_sha256=sha(ast.get_source_segment(official,a)),local_sha256=sha(ast.get_source_segment(local,b)))
 assert ast.dump(a)==ast.dump(b)
 assert evidence[key]['upstream_sha256']==evidence[key]['local_sha256']
def prompt(s):
 return next(ast.literal_eval(n.value) for n in ast.parse(s).body if isinstance(n,ast.Assign) and any(getattr(t,'id',None)=='JUDGE_PROMPT' for t in n.targets))
assert prompt(official)==prompt(local)
os.environ['GO2_FAST_PROFILE']='master-v1/bench/offline-test'
def val(o):return [o['retrieval_reward'],o['thinking_reward']] if o is not None else None
def provider(*a,**kw):
 assert kw['extra_body']['return_token_ids'] and kw['messages'][0]['content']==prompt(local)
 i=len(called)
 called.append(i)
 return rebuilt[i]
client=Obj(chat=Obj(completions=Obj(create=provider)))
ns=dict(client=client,re=re,json=json,print=lambda *a,**kw:None,model_name="Qwen3.8-27B",JUDGE_PROMPT=prompt(local))
exec(compile(ast.Module(list(new.values()),type_ignores=[]),source,'exec'),ns)
parse=ns['_parse_round_response']
manager=Obj(llm_judge=ns['llm_judge'])
# Use the actual hook and original retry loop. Stub only registration and the transport.
core=Obj(get_adv_estimator_fn=lambda k:None)
with patch.dict(sys.modules,{'verl.workers.reward_manager':Obj(cw_grpo=manager),'verl.trainer.ppo':Obj(core_algos=core)}):
 wire_hook.observe_judge()
stats={};detail=[]
for arm in 'AC':
 c=Counter()
 for line in (p/'cw_replay_local'/(arm+'.jsonl')).open():
  row=json.loads(line);native=[];direct=[];rebuilt=[];called=[]
  for at in row['attempts']:
   ch=at['response']['choices'][0]
   n=parse(ch['message'].get('content') or '')
   assert val(n)==at['direct']
   native.append(n)
   raw=copy.deepcopy(at['response'])
   choice=raw['choices'][0]
   choice['message']=dict(role='assistant',content=tokenizer().decode(choice['token_ids'],skip_special_tokens=False))
   rebuilt.append(ChatCompletion.model_validate(raw))
   text,info=from_choice(choice,parse)
   direct.append(parse(text))
   if n is not None:assert n==direct[-1]
   c['same_native_reply']+=n is not None
  assert not any(x is not None for x in native[:-1])
  assert row['verdict']==(val(native[-1]) or [0,0])
  assert (native[-1] is None)==row['zero_fallback']
  early=next((i for i,o in enumerate(direct) if o is not None),None)
  late=(len(native)-1 if native[-1] is not None else early)
  def points(i):return val(direct[i]) if i is not None else [0,0]
  wire_hook._local.parses=[];wire_hook._local.attempts=[]
  result=manager.llm_judge([dict(role="user",content="offline transport fixture")])
  assert len(called)==(early+1 if early is not None else 3) and len(called)<=len(native)
  assert val(result)==points(early) and (early is None or result==direct[early])
  assert wire_hook._local.parses==[a is not None for a in direct[:len(called)]]
  c['prefixes']+=1;c['legacy_calls']+=len(native);c['late_calls']+=len(native);c['early_calls']+=len(called)
  c['recovered_exhausted']+=native[-1] is None and early is not None
  c['legacy_fallback']+=native[-1] is None;c['early_fallback']+=early is None;c['late_fallback']+=late is None
  c['early_success']+=early is not None;c['late_success']+=late is not None
  c['changed_attempt']+=early!=late
  c['changed_scores']+=points(early)!=points(late)
  c['changed_product']+=points(early)[0]*points(early)[1]!=points(late)[0]*points(late)[1]
  c['saved_calls']+=len(native)-len(called)
  c['front_success']+=early==0
  c['earlier_recovered_prefixes']+=len(native)>len(called)
  if points(early)!=points(late):
   detail.append(dict(arm=arm,row=row['key'][0],round_index=row['key'][1],late_try=late+1,late=points(late),early_try=early+1,early=points(early)))
 assert c['prefixes']==186
 stats[arm]=c
stats['AC']={k:stats['A'][k]+stats['C'][k] for k in stats['A']}
out=dict(official=commit,functions=evidence,prompt_sha256=sha(prompt(local)),driver_sha256=sha(Path('code/wire_hook.py').read_text()),D_sha256=sha(Path('code/judge_d.py').read_text()),counts=stats,changed=detail)
print(stats,detail)
(dst/'COMPARISON.json').write_text(json.dumps(out,indent=2)+'\n')
