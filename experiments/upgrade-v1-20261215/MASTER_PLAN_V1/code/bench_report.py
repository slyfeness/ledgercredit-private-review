from pathlib import Path
from collections import Counter
import json,re,sys,datetime,ast
root=Path("cases/fast/master-v1/bench")/sys.argv[1]/sys.argv[2]
d=sorted(root.glob("attempt-*"))[-1]
def get(pat):
 return [r for p in sorted(d.glob(pat)) for r in map(json.loads,p.open())]
stats=get('metrics.jsonl')
receipt=get('rollout-receipts.jsonl')
turns=get("turns-*.jsonl")
end=Counter(t['last_id'] for t in turns if t.get('kind')=='round')
assert len(stats)==len(receipt)==2
peaks=[{} for _ in stats]
for l in open(d/'gpu.csv'):
 tm,idx,used=map(str.strip,l.split(','))
 ts=datetime.datetime.strptime(tm,"%Y/%m/%d %H:%M:%S.%f").replace(tzinfo=datetime.timezone.utc).timestamp()
 for t,peak in zip(stats,peaks):
  if t['epoch']-t['timings']['step']<=ts<=t['epoch']:
   peak[idx]=max(peak.get(idx,0),int(used))
print('peak clocks',tm,ts,stats[-1]['epoch'])
for t,peak,r in zip(stats,peaks,receipt):
 t["peak_device_mib_sampled"]=peak
 t["position"]=r["position"]
 assert t["matched_ids"]==t["total_ids"]==r["native_ids"] and t['position']['misaligned_tokens']==0
 assert t['logprob']['mean']<=.03 and t['logprob']['p95']<=.15
 t['synchronization']={phase:max(x['seconds'] for x in get('sync-*.jsonl') if x['phase']==phase and t['epoch']-t['timings']['step']-1<x['epoch']<=t['epoch']) for phase in ['load','offload']}
 t['within_update']=[]
 for m in (0,1):
  v=[]
  for p in sorted(d.glob(f'real-update-mini-{m}-*.jsonl')):
   entries=list(map(json.loads,p.open()))
   k=len(entries)//2
   v.extend(entries[k*(t['step']-1):k*t['step']])
  if v:
   n=sum(i['tokens'] for i in v)
   t['within_update'].append(dict(mini=m,rows=len(v),tokens=n,nonzero=sum(i['nonzero'] for i in v),mean=sum(i['sum_abs'] for i in v)/n,maximum=max(i['maximum'] for i in v)))
 events=[e for e in get("judge-events.jsonl") if e['step']==t['step']]
 if events:
  t['judge_counts']=dict(calls=len(events),requests=sum(len(e['attempts']) for e in events),
       parse_failures=sum(e['parse_success'].count(False) for e in events),fallback=sum(e['fallback_zero'] for e in events),
       request_errors=sum('request_exception_type' in a for e in events for a in e['attempts']))
 print(t['step'],t['timings']['step'],t['logprob'],peak,t['within_update'])
errors=Counter()
for line in (d/'train.raw').open(errors="replace"):
 if "Error: 'query_list'" in line:
  try:v=ast.literal_eval(line.split('Received parameters: ',1)[1]).get('query_list')
  except:errors['cannot_read']+=1;continue
  if isinstance(v,str):
   try:json.loads(v)
   except ValueError:errors['malformed_string']+=1;continue
  errors[type(v).__name__]+=1
out=dict(profile=sys.argv[1],method=sys.argv[2],parse='native',stop='fixed',setting='per_method',
         result=json.loads((d/'STATUS.json').read_text()),stats=stats,
         retrieval=get('retrieval-residency.jsonl'),eos=end,tool_arg_error=errors,
         export=json.loads((d/'DUMP_DONE.json').read_text()) if (d/'DUMP_DONE.json').exists() else None)
target=Path('staging/master_plan_v1')/('BENCH-'+sys.argv[1]+'-'+sys.argv[2]+'.json')
target.write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
