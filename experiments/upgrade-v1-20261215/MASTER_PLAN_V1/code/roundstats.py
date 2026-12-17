import json,collections,sys
from pathlib import Path
def read(d,glob):
 return [json.loads(s) for p in sorted(d.glob(glob)) for s in p.read_text().splitlines()]
def stats(d):
 data=read(d,'turns-*.jsonl')
 rows=[v for v in data if v['kind']=='round']
 actions={(a['uid'],a['turn']):a for a in data if a['kind']=='parsed'}
 agg=lambda f:dict(collections.Counter(f(x) for x in rows))
 out=[]
 for i,uid in enumerate(sorted(set(v['uid'] for v in rows)),1):
  rounds=[]
  for row in sorted((v for v in rows if v['uid']==uid),key=lambda v:v['turn']):
   a=actions.get((uid,row['turn']),{})
   val={k:v for k,v in row.items() if k not in ('uid','kind')}
   if 'actions' not in row:val.update(recognized=a.get('recognized',0),usable=a.get('usable',0))
   rounds.append(val)
  out.append(dict(index=i,rounds=rounds,length=sum(r['tokens'] for r in rounds)))
 result=dict(count=len(out),rounds=len(rows),closing=agg(lambda x:x['closing']),opening=agg(lambda x:x['opening']),
             ends=agg(lambda x:x['last_id']),categories=agg(lambda x:x['category']),
             parsed=sum(v.get('recognized',0) for v in actions.values())+sum(v.get('actions',0) for v in rows),usable=sum(v.get('usable',0) for v in actions.values())+sum(v.get('valid',0) for v in rows),
             tags=sum(v['tags'] for v in rows),truncations=sum(r["kind"]=="prompt_overflow" for r in data),
             rollout=read(d,'rollout-receipts.jsonl'),old=read(d,'delta-pre-update.jsonl'))
 if (d/'delta-1.json').is_file():result['old']=[{k:v for k,v in json.loads((d/'delta-1.json').read_text()).items() if k!='top20'}]
 probe=read(d,'eval-v-train-no-grad-*.jsonl')
 if probe:
  n=sum(r['tokens'] for r in probe)
  result['train_mode_vs_old_no_grad']=dict(tokens=n,nonzero=sum(r['nonzero'] for r in probe),mean=sum(r['sum_abs'] for r in probe)/n,max=max(r['maximum'] for r in probe),mean_ratio_change=sum(r['sum_abs_ratio'] for r in probe)/n)
 print(d.parent.name,result,[(len(o['rounds']),o['length']) for o in out])
 result['trajectories']=out
 (Path('staging/master_plan_v1')/(d.parent.name+'-stop.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for case in sorted(Path('cases/fast/master-v1/stop/gate').glob('*/attempt-*')):
 if (case/'STATUS.json').is_file() and json.loads((case/'STATUS.json').read_text())['status']=='completed':stats(case)
