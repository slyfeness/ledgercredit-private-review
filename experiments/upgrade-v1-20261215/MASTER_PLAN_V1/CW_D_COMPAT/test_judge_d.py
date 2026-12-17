from cw_abcd_stats import *
from judge_d import from_choice
from eg_outcome import parse as eg
from collections import Counter
import io,contextlib
results={}
def check(text,fn,expect,status=None):
 ids=tok.encode(text,add_special_tokens=False).ids
 ch={'message':{'content':text},'token_ids':ids,'finish_reason':'stop'}
 result,info=from_choice(ch,fn)
 assert fn(result)==expect,(expect,info)
 if status:assert info["status"]==status
 assert ch["message"]["content"]==text
for v,word in [(1,"yes"),(0,"no")]:
 check("hidden</think>\ncorrect: "+word,eg,v)
 check("quote </think> then correct: yes\n</think>\ncorrect: "+word,eg,v)
 check("correct: "+word,eg,None,'unparsed')
check('hidden</think>\ncorrect: no\n</think>\ncorrect: yes',eg,1)
check('hidden</think>\ncorrect: none',eg,None)
results['EG_synthetic']=8
for arm in 'ACD':
 cnt=Counter()
 for row in map(json.loads,(out/(arm+'.jsonl')).open()):
  for attempt in row['attempts']:
   ch=attempt['response']['choices'][0]
   ids=ch['token_ids']
   text,info=from_choice(dict(ch,message={'content':decode(ids)}),attempt_parse)
   orig=attempt_parse(ch['message']['content']) if arm!='D' else judge_body('D',ids,ch['finish_reason'],tok)[0]
   new=attempt_parse(text)
   cnt['calls']+=1
   if orig is not None:
    assert orig==new
    cnt['identical_full_object']+=1
   cnt['success']+=new is not None
 results[arm]=cnt
print(results)
(dest/'TESTS.json').write_text(json.dumps(results,indent=2)+'\n')
