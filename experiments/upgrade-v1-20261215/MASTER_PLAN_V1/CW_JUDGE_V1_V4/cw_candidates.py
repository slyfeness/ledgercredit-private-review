"""Offline only. Compare CW parser boundaries on existing A, B, C attempts."""
from pathlib import Path
from collections import Counter
import os,json,hashlib,re,ast,sys
from tokenizers import Tokenizer
root=Path(os.environ['P'])
dest=Path(os.environ['OUT'])
model=Path(os.environ['b'])/'models/Qwen3.8-27B/tokenizer.json'
tok=Tokenizer.from_file(str(model))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
judge=Path('work/CW-GRPO/verl/workers/reward_manager/llm_judge.py')
node=next(n for n in ast.parse(judge.read_bytes()).body if getattr(n,'name',None)=='_parse_round_response')
ns={'print':lambda *a,**k:None,'re':re,'json':json}
exec(compile(ast.Module([node],type_ignores=[]),str(judge),'exec'),ns)
parse=ns['_parse_round_response']
def score(x):
 return None if x is None else [x['retrieval_reward'],x['thinking_reward']]
fence=chr(96)*3+'json'
end='</think>'
stop={tok.token_to_id(t) for t in ['<|im_end|>','<|endoftext|>']}
def variants(s):
 cuts=[m.end() for m in re.finditer(end,s)]
 candidates=[parse(s[p:]) for p in cuts]
 valid=[(p,x) for p,x in zip(cuts,candidates) if x is not None]
 first=candidates[0] if cuts else None
 last=candidates[-1] if cuts else None
 rules=dict(V1=parse(s),V2=first,V3=last,V4=valid[0][1] if valid else None)
 return rules,cuts,valid
data={};hashes=dict(judge=sha(judge),tokenizer=sha(model))
for arm in 'ABC':
 f=root/'cw_replay_local'/(arm+'.jsonl')
 hashes[arm]=sha(f)
 records=[json.loads(x) for x in f.open()]
 data[arm]={tuple(r['key']):r for r in records}
 assert len(records)==len(data[arm])==186
assert set(data['A'])==set(data['B'])==set(data['C'])
sys.path.insert(0,str(root/'CW_D_COMPAT'))
from judge_d import answer
rows=[];struct=[];failures=[];safety=Counter()
for example,raw in [('quoted_close_in_analysis','draft</think>'+fence+json.dumps(dict(analysis="quote </think>",retrieval_reward=1,thinking_reward=0))+chr(96)*3)]:
 example_checks={k:score(v) for k,v in variants(raw)[0].items()}
 assert example_checks['V3'] is None and example_checks['V4']==[1,0]
for arm,g in data.items():
 for key,r in sorted(g.items()):
  a=data['A'][key]
  assert r['request']==a['request'] and r['trace']==a['trace']
  assert r['extra'].get('chat_template_kwargs',{}).get('enable_thinking',True)==(arm!='B')
  attempts=r['attempts']
  assert 1<=len(attempts)<=3
  for j,at in enumerate(attempts,1):
   ch=at['response']['choices'][0]
   ids=ch['token_ids']; ids=ids[:-1] if ids[-1] in stop else ids
   raw=tok.decode(ids,skip_special_tokens=False)
   assert raw.count(end)==ids.count(tok.token_to_id(end))
   orig=parse(ch['message'].get('content') or '')
   assert score(orig)==at['direct']
   v,cuts,valid=variants(raw)
   safety['v3_v4_distinct']+=v['V3']!=v['V4']
   if arm!='B':
    txt,info=answer(ch['token_ids'],ch['finish_reason'],parse,tok)
    safety['D_v4_distinct_thinking']+=parse(txt)!=v['V4']
    safety['v4_in_analysis_close']+=v['V4'] is not None and end in v['V4']['reason']
   tag=dict(arm=arm,row=key[0],round_index=key[1],attempt=j)
   z=dict(**tag,first=j==1,last=j==len(attempts),native=score(orig),target=a['verdict'],
     finish=ch['finish_reason'],close=len(cuts),fences=raw.count(fence),
     scores={k:score(x) for k,x in v.items()},
     identical={k:x==orig for k,x in v.items() if orig is not None})
   rows.append(z)
   if orig is not None:
    for k,x in v.items():
     if x!=orig:failures.append(dict(**tag,rule=k,original=score(orig),new=score(x),nclose=len(cuts)))
   if arm!='B':
    # Before a parseable final fence, use the latest agreeing candidate
    # as a structural boundary proxy, never interpret the generated prose.
    if valid:
     pos=valid[-1][0]
     jf=raw.index(fence,pos)
     blocks=re.findall(fence+r'(.*?)'+chr(96)*3,raw[:pos],re.S)
     json_decoded=0
     for x in blocks:
      try:json.loads(x.strip());json_decoded+=1
      except ValueError:pass
     if raw.count(fence)>1 or v['V1'] is None or v['V2'] is None:
      struct.append(dict(**tag,nclose=len(cuts),last=j==len(attempts),earlier_decodable=json_decoded,earlier_accepted=parse(raw[:pos]) is not None,earlier_openings=raw[:pos].count(fence),
       earlier_complete_pairs=len(re.findall(fence+r'.*?'+chr(96)*3,raw[:pos],re.S)),
       earlier_between_first_and_cut=raw[cuts[0]:pos].count(fence),
       greedy_V1_lost=v['V1'] is None,greedy_V2_lost=v['V2'] is None,
       final_open_after_cut=jf>=pos))
    z['before_first_close']=bool(cuts and fence in raw[:cuts[0]])
    z['before_last_close']=bool(cuts and fence in raw[:cuts[-1]])
    z['earlier_fence']=bool(valid and fence in raw[:valid[-1][0]])
    z['greedy_loss']=v['V1'] is None and v['V4'] is not None and z['earlier_fence']
    z['greedy_loss_after_first']=v['V2'] is None and v['V4'] is not None and z['earlier_fence']
    z['conflicting']=any(x!=valid[0][1] for _,x in valid)
  assert (score(orig) or [0,0])==r['verdict']
assert len(rows)==823
def count(rows,field):return sum(bool(x.get(field,False)) for x in rows)
def report(rows):
 result={}
 for group in ['A','B','C','AC','ABC']:
  sub=[r for r in rows if r['arm'] in group]
  result[group]=dict(n=len(sub),normal=sum(x['native'] is not None for x in sub),
   no_close=sum(not x['close'] for x in sub),multi_close=sum(x['close']>1 for x in sub),
   multi_fence=sum(x['fences']>1 for x in sub),finish=Counter(x['finish'] for x in sub),
   **{k:count(sub,k) for k in ['before_first_close','before_last_close','earlier_fence','greedy_loss','greedy_loss_after_first','conflicting']})
 return result
rules=['V1','V2','V3','V4']
def summarize(sub,k,mode,how):
 groups={}
 for z in sub:
  groups.setdefault((z['arm'],z['row'],z['round_index'],z['attempt'] if how=='all' else 0),[]).append(z)
 stats=Counter()
 for g in groups.values():
  z=g[-1]
  stats['n']+=1
  def rule(z):
   if (mode=='no_tag_whole' and z['close']==0) or (mode=='B_whole' and z['arm']=='B'):return 'V1'
   return k
  if z['native'] is not None:
   stats['normal']+=1
   stats['same_reply']+=z['scores'][rule(z)]==z['native']
   stats['same_object']+=z['identical'][rule(z)]
  used=next((t for t in g if t['scores'][rule(t)] is not None),None)
  parsed=None if used is None else used['scores'][rule(used)]
  stats['success']+=parsed is not None
  stats['exhausted']+=parsed is None and z['attempt']==3
  stats['no_more_archive']+=parsed is None and z['attempt']<3
  if z['native'] is not None:stats['same_effective']+=parsed==z['native']
  stats['both_success']+=parsed is not None and not data['A'][z['row'],z['round_index']]['zero_fallback']
  stats['both_success_same']+=parsed==z['target'] and not data['A'][z['row'],z['round_index']]['zero_fallback']
  for suffix,b in [('',parsed),('_fallback',parsed if parsed is not None else [0,0])]:
   stats['pair'+suffix]+=b==z['target']
   for t,name in enumerate(['retrieval','thinking']):stats[name+suffix]+=b is not None and b[t]==z['target'][t]
 return dict(stats)
cohorts={'last':[x for x in rows if x['last']],'first':[x for x in rows if x['first']],'all':rows,'retry':rows}
stats={how:{mode:{grp:{k:summarize([x for x in cohort if x['arm'] in grp],k,mode,how) for k in rules}
   for grp in ['A','B','C','AC','ABC']} for mode in ['strict','no_tag_whole','B_whole']} for how,cohort in cohorts.items()}
def cmp(a,b):
 return dict(n=len(a),retrieval=sum(a[k][0]==b[k][0] for k in a),thinking=sum(a[k][1]==b[k][1] for k in a),pair=sum(a[k]==b[k] for k in a))
noise=cmp(*[{key:r['verdict'] for key,r in data[k].items()} for k in 'AC'])
metadata={k:report(v) for k,v in cohorts.items() if k!='retry'}
def write(n,d):(dest/n).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
write('RESULTS.json',dict(safety=safety,synthetic_quoted_close=example_checks,hashes=hashes,stats=stats,noise=noise,metadata=metadata))
write('STRUCTURE.json',dict(earlier_fences=struct,normal_reply_disagreements=failures))

print(safety,example_checks)
print('opening, paired fences, valid JSON, parser accepts',len(struct),sum(x['earlier_complete_pairs'] for x in struct),sum(x['earlier_decodable'] for x in struct),sum(x['earlier_accepted'] for x in struct))
print([(z['arm'],z['row'],z['last']) for z in struct if z['earlier_complete_pairs']])
for how in ['last','retry']:
 for grp in ['ABC','AC']:
  for k,r in stats[how]['B_whole'][grp].items():print(how,grp,k,*[r[t] for t in ('success','retrieval_fallback','thinking_fallback','pair_fallback','pair','same_reply','normal','both_success_same','both_success','no_more_archive')])
