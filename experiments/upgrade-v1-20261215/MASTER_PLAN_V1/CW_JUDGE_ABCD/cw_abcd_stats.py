"""Read-only comparison of archived CW Judge calls. Never submit to the model."""
from cw_db import *
from tokenizers import Tokenizer
from collections import Counter
from statistics import median
dest=Path(os.environ["OUT"])
tok=Tokenizer.from_file(os.environ['b']+'/models/Qwen3.8-27B/tokenizer.json')
op,cl=[tok.token_to_id(t) for t in ['<think>','</think>']]
eos={tok.token_to_id(t) for t in ['<|im_end|>','<|endoftext|>']}
parser_path=Path(os.environ['b'])/'envs/successful_phase05_20261007/lib/python3.11/site-packages/vllm/reasoning/qwen3_reasoning_parser.py'
node=next(n for n in ast.walk(ast.parse(parser_path.read_text())) if isinstance(n,ast.FunctionDef) and n.name=='extract_reasoning')
node.decorator_list=[]
fns={}
exec('from __future__ import annotations\n'+ast.unparse(node),fns)
def reproduce(text,thinking):
 obj=SimpleNamespace(thinking_enabled=thinking,start_token='<think>',end_token='</think>')
 return fns['extract_reasoning'](obj,text,None)
def decode(ids):return tok.decode(ids,skip_special_tokens=False)
def counts(s):return s.count('<think>'),s.count('</think>')
def collect(at,arm,ctr):
 if 'response' not in at:
  ctr['transport']+=1
  return None
 ch=at['response']['choices'][0]
 ids=ch['token_ids']
 m=ch['message']
 s=m.get('content') or ''
 r=m.get('reasoning') or m.get('reasoning_content') or ''
 ct=at['response']['usage']['completion_tokens']
 assert ct==len(ids)
 ctr['generated']+=ct
 ctr['stop']+=ch['finish_reason']=='stop'
 ctr['empty']+=not s
 ids=ids[:-1] if ids[-1] in eos else ids
 raw=decode(ids)
 thinking=arm in 'ACD'
 # If even a single tag used a multi-token spelling, these counts would differ.
 assert counts(raw)==(ids.count(op),ids.count(cl))
 ctr['tagged_raw']+=op in ids or cl in ids
 ctr['op_id_occurrences']+=ids.count(op)
 ctr['cl_id_occurrences']+=ids.count(cl)
 ctr['multiclose']+=ids.count(cl)>1
 rr,cc=reproduce(raw,thinking)
 direct=attempt_parse(s)
 if arm in ('D','B0'):
  assert not r
  ctr['raw_content_match']+=s==raw
  decision,info=judge_body(arm,ch['token_ids'],ch['finish_reason'],tok)
  assert info==at['boundary']
  if arm=='D':
   ctr['no_terminal']+=info['candidates']==0
   ctr['ambiguous_terminal']+=info['candidates']>1
   if decision:
    ctr['not_first_end']+=info['index']!=ids.index(cl)
    ctr['not_final_end']+=info['index']!=len(ids)-1-ids[::-1].index(cl)
  ctr['would_parse_native']+=attempt_parse(cc) is not None
  ctr['would_empty_native']+=not cc
  ctr['rescued_native_empty']+=not cc and decision is not None
  original_decision=attempt_parse(cc)
  ctr['native_success_lost']+=decision is None and original_decision is not None
  ctr['both_ok_same_values']+=decision is not None and original_decision is not None and value(decision)==value(original_decision)
  ctr['both_ok']+=decision is not None and original_decision is not None
  ctr['rescued_any_native_failure']+=decision is not None and original_decision is None
 else:
  assert (rr or '')==r and (cc or '')==s
  decision=attempt_parse(r) if arm=='C' and not s else direct
  if not s:
   ctr['empty_first_open_after_close']+=cl in ids and op in ids and ids.index(cl)<ids.index(op)
   suffix,info=judge_body('D',ids,ch['finish_reason'],tok)
   ctr['empty_quote_in_analysis']+=suffix is not None and any(counts(suffix['reason']))
   ctr['empty_d_recoverable']+=suffix is not None
  assert value(direct)==at['direct']
 if arm in ('D','B0'):assert value(decision)==at['direct']
 if decision is not None:
  x,y=counts(decision['reason'])
  ctr['success_analysis_tag']+=int(bool(x or y))
  ctr['success_analysis_open']+=x
  ctr['success_analysis_close']+=y
  ctr['success_both_tags']+=int(bool(x and y))
  assert x<=ids.count(op) and y<=ids.count(cl)
  if arm in ('A','C') and (x or y):
   ctr['successful_quote_prior_open']+=ids.index(op)<ids.index(cl)
   ctr['successful_quote_open_before_fence']+=raw.index('<think>')<raw.rfind('```json')
 return value(decision)
def agreement(group,orig):
 assert set(group)==set(orig)
 rets=Counter()
 for k in group:
  x,y=group[k]['verdict'],orig[k]['verdict']
  ok=not (group[k]['zero_fallback'] or orig[k]['zero_fallback'])
  rets.update(n=1,retrieval=int(x[0]==y[0]),thinking=int(x[1]==y[1]),both=int(x==y),
              product=int(x[0]*x[1]==y[0]*y[1]),parsed_both=int(ok),parsed_same=int(ok and x==y))
 return dict(rets)
def metrics(g):
 start=min(r['started'] for r in g.values())
 return dict(wall=round(max(r['ended'] for r in g.values())-start,4),
    through_185=round(sorted(r['ended'] for r in g.values())[-2]-start,4),
    max_prefix=round(max(r['ended']-r['started'] for r in g.values()),4),
    max_call=round(max(a['seconds'] for r in g.values() for a in r['attempts']),4),
    median_prefix=round(median(r['ended']-r['started'] for r in g.values()),4),
    success=sum(not r['zero_fallback'] for r in g.values()),n=len(g),
    first=sum(len(r['attempts'])==1 and not r['zero_fallback'] for r in g.values()),
    attempts=sum(len(r['attempts']) for r in g.values()))
def main():
 payloads=assemble()
 orig={key:dict(attempts=e['attempts'],verdict=value(e['final_parsed']),zero_fallback=e['fallback_zero'],
 started=e['attempts'][0]['start'], ended=e['attempts'][-1]['start']+e['attempts'][-1]['seconds']) for key,e in idx.items()}
 groups={'original':orig}
 result={'original':metrics(orig),'prefixes_verified':len(payloads),'prompt_sha256':public_digest(ns['JUDGE_PROMPT']),
         'boundary_sha256':hashlib.sha256(parser_path.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(judge.read_bytes()).hexdigest()}
 salts=set()
 for arm in ['A','B','C','D','B0']:
  file=out/(arm+'.jsonl')
  if not file.is_file():continue
  lines=[json.loads(line) for line in file.open() if line.endswith('\n')]
  if len(lines)!=186:print('partial',arm,len(lines));continue
  group={tuple(row['key']):row for row in lines}
  assert set(group)==set(payloads)
  ctr=Counter()
  extra=lines[0]['extra']
  assert extra['cache_salt'] not in salts
  salts.add(extra['cache_salt'])
  assert extra==dict(cache_salt=extra['cache_salt'],return_token_ids=True,**({'chat_template_kwargs':{'enable_thinking':False}} if arm in ('B','B0') else {}))
  for k,row in group.items():
   assert row['extra']==extra and row['request']==payloads[k] and row['trace']==idx[k]['trace_sha256']
   assert 1<=len(row['attempts'])<=3
   for attempt in row['attempts']:
    if 'response' not in attempt:continue
    reference_arm='B' if arm in ('B','B0') else 'A'
    base=groups[reference_arm] if reference_arm in groups else group
    prompt=attempt['response']['prompt_token_ids']
    assert prompt==base[k]['attempts'][0]['response']['prompt_token_ids']
    ctr['identical_templated_input']+=1
    ctr['prefill_open_without_close']+=int(op in prompt[-8:] and cl not in prompt[-8:])
   decisions=[collect(a,arm,ctr) for a in row['attempts']]
   assert not any(x is not None for x in decisions[:-1])
   v=decisions[-1]
   assert (v is None)==row['zero_fallback'] and (v or [0,0])==row['verdict']
   assert v is not None or len(decisions)==3
  groups[arm]=group
  result[arm]={**metrics(group),'counts':dict(ctr),'original':agreement(group,orig)}
  print(arm,result[arm]['wall'],result[arm]['success'],result[arm]['original']['both'],ctr['success_analysis_tag'])
 result['pairwise']={a+'_'+b:agreement(groups[a],groups[b]) for a in groups for b in groups if a<b and 'original' not in [a,b]}
 if len(groups)==6:
  (dest/'STATS.json').write_text(json.dumps(result,indent=2)+'\n')
 else:(dest/'PRELIM.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
