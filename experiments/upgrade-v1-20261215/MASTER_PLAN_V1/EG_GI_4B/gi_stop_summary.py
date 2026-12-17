import json,os,statistics,re,hashlib
from pathlib import Path
from collections import Counter
p=Path(os.environ['P'])
d=Path('cases/fast/master-v1/bench/gi-effect/GiGPO-4B/attempt-2')
rows=[json.loads(l) for f in d.glob('turns-*.jsonl') for l in f.read_text().splitlines()]
turns=[r for r in rows if r['kind']=='round']
overflow=[v for v in rows if v['kind']=='prompt_overflow']
def stats(vals):
 a=sorted(vals)
 return dict(count=len(a),min=min(a),median=statistics.median(a),p95=a[(len(a)*95+99)//100-1],max=max(a))
def prompts(o):
 if isinstance(o,list):
  for x in o:yield from prompts(x)
 if isinstance(o,dict):
  for k,v in o.items():
   if k=='prompt' and isinstance(v,int):yield v
   else:yield from prompts(v)
hist=json.loads((p/'GiGPO-4B-stop.json').read_text())
text=(d/'train.raw').read_text(errors='replace')
info={'ids':len(set(r['uid'] for r in turns)),'rounds':dict(Counter(r['turn'] for r in turns)),
  'first_round_prompts':stats(r['prompt'] for r in turns),
  'generations':stats(r['tokens'] for r in turns),'total_generation':sum(r['tokens'] for r in turns),
  'actions':sum(r['actions'] for r in turns),'valid':sum(r['valid'] for r in turns),
  'ends':dict(Counter(str(r['last_id']) for r in turns)),'categories':dict(Counter(r['category'] for r in turns)),
  'cap':sum(r['tokens']==10000 for r in turns),
  'overflow':overflow,'prompt_limit':4096,'prior_prompts':stats(prompts(hist)),
  'over_limit':overflow[0]['tokens']-4096,'step':(d/'STEP').read_text().strip(),
  'observed_fields':list(overflow[0]),'first_round_fields':list(turns[0]),
  'log_counts':{k:text.count(k) for k in ['5331','prompt_overflow','GiGPO prompt exceeds','<information>','wire_obs','Error:','log_requests']},
  'turns_sha256':[hashlib.sha256(f.read_bytes()).hexdigest() for f in d.glob('turns-*.jsonl')],
  'receipts':len(list(d.glob('rollout-receipts.jsonl')))}
print(info)
(Path(os.environ['OUT'])/'GI_STOP.json').write_text(json.dumps(info,indent=2)+'\n')
