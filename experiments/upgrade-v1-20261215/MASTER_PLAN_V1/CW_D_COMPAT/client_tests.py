"""Test the deployed CW and EG client adapters without issuing a request."""
from pathlib import Path
import os,sys,json,ast,re,types,contextlib,io
from unittest.mock import patch
root=Path.cwd()
sys.path.insert(0,str(root/'code'))
import eg_outcome
from judge_d import tokenizer,from_choice
from cw_db import ns,attempt_parse,out
from openai.types.chat import ChatCompletion
from types import SimpleNamespace as Obj
import threading
os.environ.update(GO2_FAST_PROFILE='master-v1/bench/cw-judge-d',CW_JUDGE_URL='http://127.0.0.1:18613/v1',CW_JUDGE_MODEL='Qwen3.8-27B')
def choice(text):
 return dict(token_ids=tokenizer().encode(text,add_special_tokens=False).ids,finish_reason='stop',message={'content':text})
def verify_eg():
 log=[]
 class Fake:
  def __init__(self,host,port,**kw):assert host=='127.0.0.1' and port==18613
  def request(self,method,path,payload,headers):
   body=json.loads(payload);log.append(body)
   assert body['messages']==[dict(role='user',content="synthetic test")] and body['return_token_ids']
  def getresponse(self):
   text=next(self.__class__.responses)
   return Obj(status=200,read=lambda:json.dumps({'choices':[choice(text)]}).encode())
  def close(self):pass
 with patch.object(eg_outcome,'HTTPConnection',Fake):
  for response,expected in [
      (['draft correct: no</think>\ncorrect: yes'],(1,[])),
      (['draft </think>\ncorrect: yes\n</think>\ncorrect: no'],(0,[])),
      (['correct: yes','draft</think>\ncorrect: yes'],(1,['parse'])),
      (['draft</think>\nno verdict']*4,(None,['parse']*4))]:
   Fake.responses=iter(response)
   assert eg_outcome.ask('synthetic test',eg_outcome.local_client())==expected
 return len(log)
def verify_cw():
 wire=ast.parse((root/'code/wire_hook.py').read_text())
 node=next(n for n in ast.walk(wire) if isinstance(n,ast.FunctionDef) and n.name=='call' and 'judge_d' in ast.unparse(n))
 ctx={'os':os,'_local':threading.local(),'parse':ns['_parse_round_response']}
 exec(compile(ast.Module(body=[node],type_ignores=[]),'wire_hook_call','exec'),ctx)
 ctx['_local'].attempts=[]
 def materialize(*a,**kw):
  assert kw['extra_body']['return_token_ids']
  return original
 ctx['create']=materialize
 tested=0
 for arm in 'AC':
  for row in map(json.loads,(out/(arm+'.jsonl')).open()):
   for attempt in row['attempts']:
    response=attempt['response']
    ch=response['choices'][0]
    ids=ch['token_ids']
    text=tokenizer().decode(ids,skip_special_tokens=False)
    ch['message']={'role':'assistant','content':text}
    original=ChatCompletion.model_validate(response)
    ans=ctx['call']()
    assert original.choices[0].message.content==text
    assert ctx['_local'].attempts[-1]['response']['choices'][0]['message']['content']==text
    parsed=attempt_parse(ans.choices[0].message.content)
    if attempt['direct'] is not None:assert [parsed['retrieval_reward'],parsed['thinking_reward']]==attempt['direct']
    tested+=1
 return tested
with contextlib.redirect_stdout(io.StringIO()):
 results=dict(cw_archived_calls=verify_cw(),eg_mock_attempts=verify_eg())
print(results)
(Path(os.environ['OUT'])/'CLIENT_TESTS.json').write_text(json.dumps(results,indent=2)+'\n')
