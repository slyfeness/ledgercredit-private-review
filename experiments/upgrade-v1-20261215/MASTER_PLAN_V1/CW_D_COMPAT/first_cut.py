"""Verify the literal first-close recovery and distinguish a moved cut from a changed score."""
from cw_abcd_stats import *
from judge_d import answer
results={}
for arm in 'AC':
 c=Counter();cases=[]
 for row in map(json.loads,(out/(arm+'.jsonl')).open()):
  for at in row['attempts']:
   ch=at['response']['choices'][0]
   ids=ch['token_ids']
   raw=decode(ids).removesuffix('<|im_end|>').removesuffix('<|endoftext|>')
   first=attempt_parse(raw.partition('</think>')[2])
   bs,info=answer(ids,ch['finish_reason'],attempt_parse,tok)
   valid=attempt_parse(bs)
   old=attempt_parse(ch['message']['content'])
   c['calls']+=1
   c['multiple_close']+=ids.count(cl)>1
   c['first_ok']+=first is not None
   c['first_lost_native']+=first is None and old is not None
   c['first_vs_D_different_result_including_failure']+=value(first)!=value(valid)
   c['D_chose_later_than_first_close']+=valid is not None and ids.index(cl)!=info['cut']
   c['D_chose_earlier_than_last_close']+=valid is not None and info['cut']!=len(ids)-1-ids[::-1].index(cl)
   if old is not None and first is None:cases.append(dict(key=row['key'],attempt=row['attempts'].index(at)+1,close_count=ids.count(cl),native=value(old),D=value(valid)))
   if not ch['message']['content']:
    c['empty']+=1
    c['empty_first_recovered']+=first is not None
    c['empty_D_recovered']+=valid is not None
    c['empty_multiple_close']+=ids.count(cl)>1
    c['empty_same_result']+=first==valid
 results[arm]=dict(c,first_failed_despite_native_success=cases)
print(results)
(dest/'FIRST_CUT.json').write_text(json.dumps(results,indent=2)+'\n')
