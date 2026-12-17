"""Read only scores and timing from the local per-step receipts. No trajectory text leaves Slurm."""
import json,sys,os
from pathlib import Path
from collections import Counter
from statistics import median
base=Path('cases/fast/master-v1/bench')
new=sorted((base/'cw-judge-d/CW-GRPO-4B').glob('attempt-*'))[-1]
old=base/'01-projection/CW-GRPO-4B/attempt-3'
def read(f):return [json.loads(x) for x in f.open() if x.endswith('\n')] if f.exists() else []
def score_stats(entries):
 if not entries:return None
 calls=[at for r in entries for at in r['attempts']]
 finish=[at['start']+at['seconds'] for at in calls]
 begin=min(at['start'] for at in calls)
 return dict(prefixes=len(entries),calls=len(calls),retries=len(calls)-len(entries),
   request_errors=sum('response' not in a for a in calls),
   returned_empty=sum(not a['response']['choices'][0]['message'].get('content') for a in calls if 'response' in a),
   parser_failed=sum('response' in a for a in calls)-sum(not r['fallback_zero'] for r in entries),
   status=dict(Counter(a.get('D',{}).get('status','legacy') for a in calls)),
   zero_fallback=sum(r['fallback_zero'] for r in entries),
   both_zero_valid=sum(not r['fallback_zero'] and not (r['final_parsed']['retrieval_reward'] or r['final_parsed']['thinking_reward']) for r in entries),
   product_zero_valid=sum(not r['fallback_zero'] and not (r['final_parsed']['retrieval_reward'] and r['final_parsed']['thinking_reward']) for r in entries),
   failed_trajectories=len(set(r['reward_batch_row'] for r in entries if r['fallback_zero'])),
   wall_s=max(finish)-begin,prefix_median_s=median(max(a['start']+a['seconds'] for a in r['attempts'])-r['attempts'][0]['start'] for r in entries),
   max_call_s=max(at['seconds'] for at in calls),tokens=sum(at['response']['usage']['completion_tokens'] for at in calls if 'response' in at))
def episode(location):
 entries=read(location/'judge-events.jsonl')
 return [score_stats([r for r in entries if r['step']==k]) for k in (1,2)]
if __name__=='__main__':
 for x in episode(new):
  if x:print(x['prefixes'],x['calls'],x['status'],x['zero_fallback'],round(x['wall_s'],1))
