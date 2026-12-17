from replay186 import *
from tokenizers import Tokenizer
tok=Tokenizer.from_file(str(Path(os.environ['b'])/'models/Qwen3.8-27B/tokenizer.json'))
op,cl=[tok.token_to_id(s) for s in ('<think>','</think>')]
eos={tok.token_to_id(s) for s in ('<|im_end|>','<|endoftext|>')}
def decode(ids):return tok.decode(ids,skip_special_tokens=False)
def clean(ids):return ids[:-1] if ids and ids[-1] in eos else ids

from collections import defaultdict
dst=Path(os.environ['OUT'])
parser_path=Path(os.environ['b'])/'envs/successful_phase05_20261007/lib/python3.11/site-packages/vllm/reasoning/qwen3_reasoning_parser.py'
func=next(n for n in ast.walk(ast.parse(parser_path.read_text())) if isinstance(n,ast.FunctionDef) and n.name=='extract_reasoning')
func.decorator_list=[]
scope={}
exec("from __future__ import annotations\n"+ast.unparse(func),scope)
def reproduce(t,thinking):
 cfg=SimpleNamespace(thinking_enabled=thinking,start_token='<think>',end_token='</think>')
 return scope['extract_reasoning'](cfg,t,None)
def score(text):
 return value(attempt_parse(text))

def inspect_attempt(at,enabled,c):
 choice=at['response']['choices'][0]
 ids=clean(choice['token_ids'])
 s=choice['message'].get('content') or ''
 reason=choice['message'].get('reasoning') or choice['message'].get('reasoning_content') or ''
 raw=decode(ids)
 direct=score(s)
 assert direct==at['direct']
 c['attempts']+=1
 rr,cc=reproduce(raw,enabled)
 same=(rr or '')==reason and (cc or '')==s
 c['reproduced']+=same
 c['nonempty_failed']+=int(s!='' and direct is None)
 c['empty']+=int(not s)
 c['quote_reproduced_empty']+=int(not s and same)
 c['finite_stop']+=int(choice['finish_reason']=='stop')
 c['close_multi']+=int(ids.count(cl)>1)
 c['close_none']+=int(cl not in ids)
 c['single_close']+=int(ids.count(cl)==1)
 c['different_tag_counts']+=int(ids.count(op)!=raw.count('<think>') or ids.count(cl)!=raw.count('</think>'))
 suffixes=[decode(ids[i+1:]) for i,x in enumerate(ids) if x==cl] if enabled else [raw]
 first=score(suffixes[0]) if suffixes else None
 last=score(suffixes[-1]) if suffixes else None
 good=[score(suf) for suf in suffixes if score(suf) is not None]
 strict=[score(t) for t in suffixes if t.strip().startswith('```json') and t.strip().endswith('```') and score(t) is not None]
 terminal=strict[0] if len(strict)==1 and choice['finish_reason']=='stop' else None
 c['many_parsable_suffixes']+=int(len(good)>1)
 c['many_distinct_results']+=int(len(set(map(tuple,good)))>1)
 c['many_strict_suffixes']+=int(len(strict)>1)
 c['one_strict_suffix']+=int(len(strict)==1)
 c['missing_strict_suffix']+=int(not strict)
 c['native_valid_first_invalid']+=int(direct is not None and first is None)
 c['native_diff_terminal']+=int(direct is not None and terminal is not None and direct!=terminal)
 c['valid_lost_if_strict_only']+=int(direct is not None and terminal is None)
 c['loss_due_to_new_open']+=int(not s and cl in ids and op in ids and ids.index(cl)<ids.index(op))
 c['no_open_before_first_close']+=int(cl in ids and op not in ids[:ids.index(cl)])
 if not s:
  c['empty_tag_inside_json_fence']+=int(bool(suffixes) and 0<=suffixes[0].find('```json')<suffixes[0].find('<think>')<suffixes[0].rfind('```'))
  c['empty_multi']+=int(ids.count(cl)>1)
  c['empty_terminal']+=int(terminal is not None)
  c['empty_single_terminal']+=int(ids.count(cl)==1 and terminal is not None)
  c['empty_multi_terminal']+=int(ids.count(cl)>1 and terminal is not None)
  c['empty_analysis_open']+=int(terminal is not None and '<think>' in attempt_parse(next(t for t in suffixes if score(t)==terminal and t.strip().startswith('```json')))['reason'])
  for t in suffixes[:1]:
   block=re.search(r'```json(.*)```',t,re.S)
   if block and first is None:
    try:json.loads(block.group(1))
    except ValueError:c['empty_invalid_json']+=1
    else:c['empty_missing_key']+=1
 blocks=re.findall(r'```json.*?```',raw,re.S)
 tail=score(blocks[-1]) if blocks else None
 valid=[score(f) for f in blocks if score(f) is not None]
 last_valid=valid[-1] if valid else None
 c['multiple_valid_fences']+=int(len(valid)>1)
 c['disagreeing_valid_fences']+=int(len(set(map(tuple,valid)))>1)
 c['non_terminal_last_valid']+=int(last_valid is not None and terminal is None)
 c['unclosed_or_preclose_valid_fence']+=int(enabled and any(score(f) is not None for f in re.findall(r'```json.*?```',raw.partition('</think>')[0],re.S)))
 c['any_end_inside_fence']+=int(any('</think>' in f for f in blocks))
 c['last_fence_without_terminal_proof']+=int(tail is not None and terminal is None)
 c['last_fence_pre_close']+=int(enabled and tail is not None and (cl not in ids or raw.rfind(blocks[-1])<raw.find('</think>')))
 c['last_fence_diff_terminal']+=int(tail is not None and terminal is not None and tail!=terminal)
 return dict(native=direct,reason=direct if s else score(reason),raw=score(raw),last_json=tail,last_valid=last_valid,empty_raw=direct if s else score(raw),
             first_end=first,last_end=last,strict=terminal,
             fallback_first=direct if s else first,
             fallback_single=direct if s else (terminal if ids.count(cl)==1 else None),
             fallback_terminal=direct if s else terminal,
             fallback_invalid=direct if direct is not None else terminal,
             fallback_last_json=direct if s else tail,
             after_retries=direct,after_single=direct)

def measure(g,parsed,decisions):
 methods=defaultdict(Counter)
 for key,aa in parsed.items():
  r=g[key]
  real=r['verdict']
  old=value(idx[key]['final_parsed'])
  assert old in ([0,0],[1,0],[0,1],[1,1])
  for name in aa[0]:
   vals=[a[name] for a in aa]
   post=name in ('after_retries','after_single')
   if post and all(x is None for x in vals):
    field='fallback_terminal' if name=='after_retries' else 'fallback_single'
    vals[-1]=next((a[field] for a in aa if a[field] is not None),None)
   c=methods[name]
   c['prefixes']+=1
   c['saved_attempts']+=len(vals)
   c['parsed_attempts']+=sum(x is not None for x in vals)
   c['first_ok']+=int(aa[0][name] is not None)
   i=next((i for i,x in enumerate(vals) if x is not None),None)
   if i is None and len(vals)<3:
    c['unknown']+=1
    continue
   v=vals[i] if i is not None else [0,0]
   decisions[name][key]=v
   assert v in ([0,0],[1,0],[0,1],[1,1])
   c['known']+=1
   c['used']+=len(vals) if i is None or post else i+1
   c['ok']+=int(i is not None)
   c['fallback_zero']+=int(i is None)
   c['rescued_final']+=int(i is not None and r['zero_fallback'])
   c['rescued_nonzero']+=int(i is not None and r['zero_fallback'] and any(v))
   c['changed_known_success']+=int(not r['zero_fallback'] and real!=v)
   c['same_as_native']+=int(v==real)
   c['change_to_native_product']+=int(v[0]*v[1]!=real[0]*real[1])
   c['earlier_parse']+=int(i is not None and not post and i+1<len(aa))
   c['retrieval']+=int(old[0]==v[0])
   c['thinking']+=int(old[1]==v[1])
   c['both']+=int(old==v)
   c['product']+=int(old[0]*old[1]==v[0]*v[1])
   c['both_parsed']+=int(i is not None and not idx[key]['fallback_zero'])
   c['equal_when_both_parsed']+=int(i is not None and not idx[key]['fallback_zero'] and old==v)
   if name=='native':assert v==real and (i is None)==r['zero_fallback']
 return methods
def total(ds):
 c=Counter()
 for d0 in ds:
  for k,v in d0.items():c[k]+=v
 return c
def main():
 reqs=assemble()
 stats=dict(source={str(f.name):hashlib.sha256(f.read_bytes()).hexdigest() for f in (parser_path,judge)},open_id=op,close_id=cl,groups={})
 decisions=defaultdict(lambda:defaultdict(dict))
 for arm in 'ABC':
  rows=list(map(json.loads,(out/(arm+'.jsonl')).open()))
  g={tuple(r['key']):r for r in rows}
  assert len(g)==len(rows)==len(reqs)==186 and set(g)==set(reqs)
  count=Counter()
  paired={}
  for k,r in g.items():
   assert r['trace']==idx[k]['trace_sha256'] and r['request']==reqs[k]
   assert 1<=len(r['attempts'])<=3
   paired[k]=[inspect_attempt(a,arm!='B',count) for a in r['attempts']]
   vals=[a['fallback_terminal'] for a in paired[k] if a['fallback_terminal'] is not None]
   if r['zero_fallback']:
    count['retry_candidates_disagree']+=int(len(set(map(tuple,vals)))>1)
    count['retry_multi_candidate']+=int(len(vals)>1)
  methods=measure(g,paired,decisions[arm])
  stats['groups'][arm]=dict(counters=count,methods=methods)
 ac=[stats['groups'][arm] for arm in 'AC']
 stats['groups']['AC']=dict(counters=total([v['counters'] for v in ac]),methods={k:total([v['methods'][k] for v in ac]) for k in methods})
 stats['A_vs_C']={}
 for name,a in decisions['A'].items():
  other=decisions['C'][name]
  common=a.keys() & other.keys()
  stats['A_vs_C'][name]=dict(n=len(common),retrieval=sum(a[k][0]==other[k][0] for k in common),thinking=sum(a[k][1]==other[k][1] for k in common),both=sum(a[k]==other[k] for k in common))
 (dst/'STATS.json').write_text(json.dumps(stats,sort_keys=True,indent=2)+'\n')
 for arm in ('AC','A','C','B'):
  s=stats['groups'][arm]
  print(arm,s['counters'])
  for name,c in s['methods'].items():
   if arm!='AC' and name not in ('native','fallback_terminal','after_retries','raw','last_json'):continue
   print(name,*[c[k] for k in ('first_ok','ok','known','retrieval','thinking','both','product','used','changed_known_success','rescued_nonzero','same_as_native','change_to_native_product','earlier_parse')])
if __name__=='__main__': main()
