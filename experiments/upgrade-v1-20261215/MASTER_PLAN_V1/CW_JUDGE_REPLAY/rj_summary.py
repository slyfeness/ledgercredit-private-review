"""Run in the same isolated CPU environment as replay186.py. Only aggregate outputs leave the cluster."""
from replay186 import *
from tokenizers import Tokenizer
import numpy as np
from statistics import median
tok=Tokenizer.from_file(str(Path(os.environ['b'])/'models/Qwen3.8-27B/tokenizer.json'))
close=tok.token_to_id('</think>')
tasks=assemble()
# Execute the installed non-streaming boundary function without loading a model.
parser_path=Path(os.environ['b'])/'envs/successful_phase05_20261007/lib/python3.11/site-packages/vllm/reasoning/qwen3_reasoning_parser.py'
func=next(n for n in ast.walk(ast.parse(parser_path.read_text())) if isinstance(n,ast.FunctionDef) and n.name=='extract_reasoning')
func.decorator_list=[]
scope={}
exec("from __future__ import annotations\n"+ast.unparse(func),scope)
def reproduce(t,thinking):
 cfg=SimpleNamespace(thinking_enabled=thinking,start_token='<think>',end_token='</think>')
 return scope['extract_reasoning'](cfg,t,None)

rows=sorted({i for i,k in idx})
orig={key:dict(attempts=e['attempts'],verdict=value(e['final_parsed']),zero_fallback=e['fallback_zero'],
 started=e['attempts'][0]['start'], ended=e['attempts'][-1]['start']+e['attempts'][-1]['seconds']) for key,e in idx.items()}
groups={'original':orig}
results={'prefix_hashes_verified':len(tasks),'distinct_rows':len(rows),'prompt_sha256':public_digest(ns['JUDGE_PROMPT']),
         'boundary_sha256':hashlib.sha256(parser_path.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(judge.read_bytes()).hexdigest(),'arms':{},'agreement':{}}
salts=set()
for arm in 'ABC':
 path=out/(arm+'.jsonl')
 if not path.is_file():break
 with path.open() as f: data=[json.loads(s) for s in f if s.endswith('\n')]
 if len(data)<186:break
 group={tuple(r['key']):r for r in data}
 assert len(group)==len(data)==186 and sorted(group)==sorted(idx)
 x=group[next(iter(group))]['extra']
 assert x['cache_salt'] not in salts
 salts.add(x['cache_salt'])
 assert x==dict(cache_salt=x['cache_salt'],return_token_ids=True,**({'chat_template_kwargs':{'enable_thinking':False}} if arm=='B' else {}))
 for k,r in group.items():assert r['request']==tasks[k] and r['trace']==idx[k]['trace_sha256'] and r['extra']==x
 groups[arm]=group

def measure(arm,g):
 ctr=Counter()
 durations=[]; attempt_lengths=[]; outs=[]; prompt_delta=Counter()
 for key,r in g.items():
  aa=r['attempts']
  assert 1<=len(aa)<=3
  durations.append(r['ended']-r['started'])
  ctr['scores']+=1; ctr['fallback_zero']+=int(r['zero_fallback'])
  ctr['attempts']+=len(aa)
  ctr['repeated_scores']+=int(len(aa)>1)
  assert r['verdict'] in ([0,0],[0,1],[1,0],[1,1])
  v=None; empty_valid=[]
  for a in aa:
   attempt_lengths.append(a['seconds'])
   if 'response' not in a:
    ctr['transport_fail']+=1
    continue
   rr=a['response']; c=rr['choices'][0]; m=c['message']
   s=m.get('content'); reason=m.get('reasoning') or m.get('reasoning_content')
   ctr['finish_'+str(c['finish_reason'])]+=1
   direct=value(attempt_parse(s)); alt=value(attempt_parse(reason)) if not s else None
   if not s:
    ctr['empty']+=1
    ctr['reason_parsed_on_empty']+=int(alt is not None)
   elif direct is None:
    ctr['nonempty_parse_fail']+=1
    block=re.search(r"```json(.*)```",s,re.DOTALL)
    if block is None:
     ctr['no_fence']+=1
     ctr['no_fence_has_tool']+=int('<tool_call>' in s)
     ctr['no_fence_starts_tool']+=int(s.lstrip().startswith('<tool_call>'))
     ctr['no_fence_only_tool']+=int(re.fullmatch(r'(?:\s*<tool_call>.*?</tool_call>\s*)+',s,re.S) is not None)
     ctr['no_fence_has_both_fields']+=int('thinking_reward' in s and 'retrieval_reward' in s)
    else:
     try:json.loads(block.group(1).strip())
     except ValueError:ctr['invalid_json']+=1
     else:ctr['incompatible_fields']+=1
   if direct is None:ctr['direct_unsuccessful']+=1
   if arm!='original':assert a['direct']==direct and a['elig_reason']==alt
   v=alt if arm=='C' and not s else direct
   if v is None:ctr['after_parser_fail']+=1
   if arm=='C' and alt is not None:ctr['rescues']+=1
   usage=rr['usage']
   prompt_delta[usage['prompt_tokens']-orig[key]['attempts'][0]['response']['usage']['prompt_tokens']]+=1
   outs.append(usage['completion_tokens'])
   ids=c.get('token_ids')
   if ids is not None:
    ctr['with_token_ids']+=1
    ctr['length_matches_usage']+=int(len(ids)==usage['completion_tokens'])
    if close in ids:ctr['closed']+=1
    if not s and close in ids:ctr['empty_closed']+=1
    # Observe what the final text contains before the server's reasoning parser. Never change the score.
    raw=tok.decode(ids,skip_special_tokens=False)
    raw=raw.removesuffix('<|im_end|>').removesuffix('<|endoftext|>')
    if direct is None:
     why='empty' if not s else 'nonempty'
     predicted=reproduce(raw,arm!='B')
     if (predicted[1] or '')==(s or '') and (predicted[0] or '')==(reason or ''):ctr[why+'_exact_boundary_reproduced']+=1
     if '<think>' in raw:ctr[why+'_literal_open']+=1
     if not s:ctr['empty_not_closed']+=int(close not in ids)
    if arm=='B' or close in ids:
     body=raw if arm=='B' else raw.partition('</think>')[2]
     text_score=value(attempt_parse(body))
     cause='empty' if not s else 'nonempty'
     if not s and '<think>' in body:
      ctr['empty_literal_after_boundary']+=1
      if 0<=body.find('```json')<body.find('<think>')<body.rfind('```'):ctr['empty_literal_inside_fence']+=1
     if text_score is not None:
      if not s and close in ids:empty_valid.append(text_score)
      ctr['decoded_valid']+=1
      if direct is None:
       ctr[cause+'_decoded_valid']+=1
       ctr[cause+'_decoded_valid_literal_open']+=int('<think>' in body)
     if direct is not None and direct!=text_score:
      ctr['disagrees_with_decoded']+=1
      if text_score is None:ctr['decoded_failed_but_content_valid']+=1
      if raw.count('</think>')>1:ctr['disagreement_multiple_closes']+=1
  if empty_valid and r['zero_fallback']:
   ctr['fallback_with_parsable_empty_in_ids']+=1
   ctr['fallback_first_parsable_empty_nonzero']+=int(any(empty_valid[0]))
  assert (v is None)==r['zero_fallback'] and (v or [0,0])==r['verdict']
 ctr.update({s:0 for s in ['empty','transport_fail','nonempty_parse_fail','after_parser_fail','rescues','direct_unsuccessful','reason_parsed_on_empty','fallback_zero']})
 return dict(counts=dict(ctr),wall=round(max(r['ended'] for r in g.values())-min(r['started'] for r in g.values()),4),
  penultimate_finish=round(sorted(r['ended'] for r in g.values())[-2]-min(r['started'] for r in g.values()),4),
  longest_score=round(max(durations),4),median_score=round(median(durations),4),longest_attempt=round(max(attempt_lengths),4),
  total_completion_tokens=sum(outs),median_completion_tokens=median(outs),max_completion_tokens=max(outs),prompt_delta_vs_original=dict(prompt_delta))
def get(k,arm,field):
 x,y=groups[arm][k]['verdict']
 return {'retrieval':x,'thinking':y,'product':x*y,'pair':(x,y)}[field]
def comp(arm,field,keys):
 a=[get(k,'original',field) for k in keys]
 b=[get(k,arm,field) for k in keys]
 c=sum(x==y for x,y in zip(a,b))
 res=dict(matches=c,n=len(a),percent=round(100*c/len(a),3))
 if field!='pair':res.update(positive=sum(b),up=sum(x<y for x,y in zip(a,b)),down=sum(x>y for x,y in zip(a,b)))
 return res
for arm,g in groups.items():
 results['arms'][arm]=measure(arm,g)
 results['agreement'][arm]={f:comp(arm,f,idx) for f in ('retrieval','thinking','product','pair')}
 if arm!='original':
  good=[k for k in idx if not orig[k]['zero_fallback'] and not g[k]['zero_fallback']]
  lost=[k for k in idx if g[k]['zero_fallback']]
  results['agreement'][arm]['fallback_cost']={f:sum(get(k,'original',f) for k in lost) for f in ('retrieval','thinking','product')}
  results['agreement'][arm]['fallback_rows']=len({i for i,k in lost})
  results['agreement'][arm]['valid_only']={f:comp(arm,f,good) for f in ('retrieval','thinking','product')}
  results['agreement'][arm]['rows_with_product_change']=len({i for i,k in idx if get((i,k),arm,'product')!=get((i,k),'original','product')})
if 'B' in groups:
 seed=20261217
 samples=np.random.default_rng(seed).integers(0,len(rows),(20000,len(rows)))
 n=np.array([sum(k[0]==i for k in idx) for i in rows])
 sep={'seed':seed,'draws':len(samples),'clusters':'batch rows'}
 for f in ('retrieval','thinking','product'):
  delta=np.array([sum(int(get(k,'B',f)==get(k,'original',f))-int(get(k,'A',f)==get(k,'original',f)) for k in idx if k[0]==i) for i in rows])
  diffs=100*delta[samples].sum(1)/n[samples].sum(1)
  sep[f]=dict(pp=round(float(100*delta.sum()/n.sum()),3),interval95_pp=np.percentile(diffs,[2.5,97.5]).round(3).tolist())
 results['B_minus_A']=sep
if len(groups)==4:
 common=[k for k in idx if all(not g[k]['zero_fallback'] for g in groups.values())]
 results['valid_in_all']={a:{f:comp(a,f,common) for f in ('retrieval','thinking','product')} for a in groups}
 (Path(__file__).parent/'STATS.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(results,ensure_ascii=False))
