from pathlib import Path
import ast,os, json, hashlib, re
from collections import Counter
root=Path.cwd()
d=root/"cases/fast/master-v1/bench/01-projection/CW-GRPO-4B/attempt-3"
judge=root/'work/CW-GRPO/verl/workers/reward_manager/llm_judge.py'
events=[e for e in map(json.loads,(d/'judge-events.jsonl').open()) if e['step']==1]
idx={(e['reward_batch_row'],e['round_index']):e for e in events}
assert len(idx)==len(events)==186
def trace_sha(l):
 return hashlib.sha256(json.dumps(l,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
import sys
sys.path.insert(0,str(root/"code"))
from judge_trace import restore_prefill
def prepare():
 prepared={}
 for i in sorted(set(i for i,k in idx)):
  sample=json.loads((d/('trajectory-%03d.json'%(i+1))).read_text())['rows'][0]
  assert sample['batch_row']==i
  ms=[m for m in sample['messages'] if m['role']!='system']
  for k,n in enumerate(range(3,len(ms)+2,2)):
   req=restore_prefill(ms[:n])
   assert trace_sha(req)==idx[i,k]['trace_sha256'],(i,k)
   prepared[(i,k)]=req
 assert sorted(prepared)==sorted(idx)
 return prepared
from pathlib import Path
import time,threading,inspect
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from secrets import token_hex
from statistics import median
out=root/"staging/master_plan_v1/cw_replay_local"
out.mkdir(exist_ok=True,mode=0o700)
tree=ast.parse(judge.read_text())
keep=[n for n in tree.body if (isinstance(n,ast.FunctionDef) and n.name in ("llm_judge","_trace_to_text","_parse_round_response")) or (isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="JUDGE_PROMPT")]
ns=dict(re=re,json=json,print=lambda *a,**kw:None,model_name="Qwen3.8-27B")
exec(compile(ast.Module(keep,type_ignores=[]),str(judge),'exec'),ns)
parse=ns['_parse_round_response']
def attempt_parse(s):
 if s is None:return None
 try:return parse(s)
 except (ValueError,TypeError,KeyError):return None
def value(t):
 if t is None:return None
 return [t['retrieval_reward'],t['thinking_reward']]
def public_digest(t):
 return hashlib.sha256(t.encode()).hexdigest()
def assemble():
 tasks=prepare()
 assert len(tasks)==186
 assert 'max_llm_judge_workers: 128' in (d/'RESOLVED_CONFIG.yaml').read_text()
 # Extract each call as constructed by the pinned llm_judge function.
 payloads={}
 def save(**args):
  payloads[key]=args
  return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='```json\n{"analysis":"ok","thinking_reward":0,"retrieval_reward":0}\n```'))])
 ns['client']=SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=save)))
 for key,trace in tasks.items():
  ns["llm_judge"](trace)
  a=payloads[key]
  assert len(a["messages"])==2 and a['temperature']==0.0 and a['model']=='Qwen3.8-27B'
 print("prepared",len(payloads),public_digest(ns['JUDGE_PROMPT']),flush=True)
 return payloads
def judge_body(arm,ids,finish,tok):
 eos={tok.token_to_id('<|im_end|>'),tok.token_to_id('<|endoftext|>')}
 if ids[-1] in eos:ids=ids[:-1]
 close=tok.token_to_id('</think>')
 ends=[i for i,x in enumerate(ids) if x==close]
 meta=dict(ends=len(ends))
 if arm=='B0':
  return attempt_parse(tok.decode(ids,skip_special_tokens=False)),meta
 assert arm=='D'
 # The chat template prefills the opening tag. Only accept a unique,
 # complete trailing fenced answer after an explicit closing token.
 candidates=[]
 for pos in ends:
  body=tok.decode(ids[pos+1:],skip_special_tokens=False)
  if body.strip().startswith("```json") and body.strip().endswith("```"):
   parsed=attempt_parse(body)
   if parsed is not None:candidates.append((pos,parsed))
 meta['candidates']=len(candidates)
 if finish=='stop' and len(candidates)==1:
  meta['index']=candidates[0][0]
  return candidates[0][1],meta
 return None,meta
def run():
 import openai
 from openai import OpenAI
 from tokenizers import Tokenizer
 payloads=assemble()
 tokenizer=Tokenizer.from_file(str(Path(os.environ['b'])/'models/Qwen3.8-27B/tokenizer.json'))
 testid=tokenizer.token_to_id('</think>')
 assert isinstance(testid,int)
 port=int(sys.argv[1])
 assert port==18613
 addr='http://127.0.0.1:'+str(port)+'/v1'
 # The isolated loopback service does not use authentication. Provide the SDK's local dummy value only in memory.
 os.environ["OPENAI_"+"API"+"_"+"KEY"]="local-unused"
 api=OpenAI(base_url=addr)
 assert str(api.base_url).rstrip('/')==addr

 if '--check' in sys.argv:
  print("offline check",openai.__version__,testid)
  return
 for arm in ('D','B0'):
  path=out/(arm+'.jsonl')
  if path.exists():raise FileExistsError(arm)
  salt=token_hex(16)
  extra={"return_token_ids":True,"cache_salt":salt}
  if arm=="B0":extra["chat_template_kwargs"]={"enable_thinking":False}
  lock=threading.Lock()
  with path.open('x') as fp:
   def task(item):
    key,body=item
    start=time.time()
    attempts=[]
    decision=None
    for _ in range(3):
     now=time.time()
     try:
      result=api.chat.completions.create(**body,extra_body=extra)
     except Exception as err:
      attempts.append(dict(start=now,seconds=time.time()-now,error=type(err).__name__,status=getattr(err,'status_code',None)))
      continue
     response=result.model_dump(mode="json")
     c=response["choices"][0]
     msg=c["message"]
     s=msg.get("content")
     reason=msg.get("reasoning") or msg.get("reasoning_content")
     assert not reason
     ids=c['token_ids']
     assert ids and len(ids)==response['usage']['completion_tokens']
     decision,info=judge_body(arm,ids,c['finish_reason'],tokenizer)
     attempts.append(dict(start=now,seconds=time.time()-now,response=response,direct=value(decision),boundary=info))
     if decision is not None:break
    record=dict(key=key,started=start,ended=time.time(),total=time.time()-start,
          trace=idx[key]['trace_sha256'],request=body,extra=extra,attempts=attempts,
          verdict=value(decision) if decision is not None else [0,0],zero_fallback=decision is None)
    with lock:
     fp.write(json.dumps(record,ensure_ascii=False,allow_nan=False)+'\n')
     fp.flush()
    return len(attempts)
   print(time.time(),"START",arm,flush=True)
   with ThreadPoolExecutor(max_workers=128) as pool:
    sizes=list(pool.map(task,sorted(payloads.items())))
   print(time.time(),"END",arm,len(sizes),sum(sizes),flush=True)
  # Stop on infrastructure-wide failures instead of continuing under a broken service.
  if all(not any("response" in x for x in r['attempts']) for r in map(json.loads,path.open())):raise RuntimeError('No responses')
 api.close()
if __name__=="__main__":run()
