"""Check literal tag IDs by reconstructing each token-delimited piece, without saving any text."""
from cw_abcd_stats import *
def verify(arm):
 ctr=Counter()
 n=0
 for r in map(json.loads,(out/(arm+'.jsonl')).open()):
  n+=1
  for a in r['attempts']:
   if 'response' not in a:continue
   choice=a['response']['choices'][0]
   ids=choice['token_ids']
   if ids[-1] in eos:ids=ids[:-1]
   raw=decode(ids)
   # Keep token boundaries, including literal tags in the JSON.
   spans=[]
   begin=0; total=0; pieces=[]
   for i,x in enumerate(ids):
    if x in (op,cl):
     prior=decode(ids[begin:i]);pieces.append(prior);total+=len(prior)
     spans.append((total,x,i))
     piece=decode([x]);pieces.append(piece);total+=len(piece)
     begin=i+1
   pieces.append(decode(ids[begin:]))
   assert ''.join(pieces)==raw
   assert [(offset,x) for offset,x,i in spans]==[(m.start(),op if m.group()=='<think>' else cl) for m in re.finditer('</?think>',raw)]
   ctr['calls']+=1
   ctr['verified_tag_occurrences']+=len(spans)
   answer,info=judge_body('D' if arm in ('A','C','D') else 'B0',ids,choice['finish_reason'],tok)
   s=choice['message'].get('content') or ''
   if arm in ('A','C') and not s:
    ctr['empty']+=1
    if answer is None:ctr['empty_not_valid']+=1
    else:
     assert op in ids and ids.index(op)>info['index']
     begin=next(o for o,x,i in spans if i==info['index'])+len('</think>')
     ctr['empty_first_tag_in_rating']+=int(raw.index('<think>')>raw.index('```json',begin))
     ctr['empty_recovered_open_in_analysis']+=int('<think>' in answer['reason'])
     ctr['empty_recovered_close_in_analysis']+=int('</think>' in answer['reason'])
   decision=attempt_parse(s) if arm in ('A','B','C') else answer
   if decision is None:continue
   said=decision['reason']
   x,y=counts(said)
   if x+y==0:continue
   block=s if arm in ('A','B','C') else raw if arm=='B0' else decode(ids[info['index']+1:])
   assert raw.endswith(block)
   parsed=re.search(r'```json(.*)```',block,re.S)
   astart=len(raw)-len(block)+parsed.start(1)
   field=re.search(r'"analysis"\s*:\s*',parsed.group(1))
   assert field
   obj,stop=json.JSONDecoder().raw_decode(parsed.group(1)[field.end():])
   assert obj==said
   left=astart+field.end();right=left+stop
   exact=[i for p,i,k in spans if left<=p<right]
   assert (exact.count(op),exact.count(cl))==(x,y)
   ctr['successful_analysis_quotes_verified']+=1
   ctr['in_analysis_open_ID']+=x
   ctr['in_analysis_close_ID']+=y
   if arm in ('A','C'):
    assert any(p<astart and x==op for p,x,i in spans)
    ctr['earlier_open_before_json']+=1
  # Only aggregate counters are exported.
 assert n==186
 return dict(ctr)
if __name__=='__main__':
 selected=sys.argv[1:] or ['A','C','D','B','B0']
 checked={a:verify(a) for a in selected}
 print(checked)
 if len(checked)==5:(dest/'TAG_VERIFICATION.json').write_text(json.dumps(checked,indent=2)+'\n')
