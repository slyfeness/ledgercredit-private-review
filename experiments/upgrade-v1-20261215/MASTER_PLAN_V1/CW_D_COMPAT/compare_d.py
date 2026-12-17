"""Compare raw Judge timings, per-step gates and effective settings in place on allocation."""
from judge_counts import *
from pathlib import Path
from collections import Counter
import yaml,hashlib
from cw_abcd_stats import reproduce,attempt_parse,value
from judge_d import from_choice,tokenizer
import re
dest=Path(os.environ['OUT'])
def flat(o,tag=''):
 if isinstance(o,dict):
  return {k:v for n,a in o.items() for k,v in flat(a,tag+'.'+n).items()}
 return {tag:o}
def check_config():
 a,b=[flat(yaml.safe_load((p/'RESOLVED_CONFIG.yaml').read_text())) for p in [old,new]]
 diffs=sorted([i for i in set(a)|set(b) if a.get(i)!=b.get(i)])
 permitted={'GO2_FAST_PROFILE','TORCHINDUCTOR_CACHE_DIR','TRITON_CACHE_DIR','TEMP','TMP','_temp_dir','GO2_CASE','TMPDIR','default_local_dir'}
 assert all(x.rsplit('.',1)[1] in permitted for x in diffs),diffs
 return dict(differing_keys=diffs,sha256=[hashlib.sha256((p/'RESOLVED_CONFIG.yaml').read_bytes()).hexdigest() for p in [old,new]])
def replay(entries):
 c=Counter(); failures=[]; changes=[]
 for r in entries:
  vs=[]
  for a in r['attempts']:
   if 'response' not in a:continue
   ch=a['response']['choices'][0]
   txt,info=from_choice(ch,attempt_parse)
   assert a['D']==info
   observed=value(attempt_parse(txt))
   rr,cc=reproduce(ch['message']['content'],True)
   native=value(attempt_parse(cc))
   c['replays']+=1
   c['native_same']+=native is not None and native==observed
   c['native_parsed']+=native is not None
   c['native_empty']+=not cc
   c['newly_parsed']+=native is None and observed is not None
   c['conflicts']+=info['status']=='conflict'
   c['old_parsed_new_lost']+=native is not None and observed is None
   c['both_ok_but_different']+=observed is not None and native is not None and observed!=native
   if native is not None and native!=observed:
    changes.append(dict(row=r['reward_batch_row'],round=r['round_index'],attempt=len(vs)+1,native=native,D=observed))
   if observed is None:
    reasons=[]; ids=ch['token_ids']; tok=tokenizer()
    for z,v in enumerate(ids):
     if v!=tok.token_to_id('</think>'):continue
     suffix=tok.decode(ids[z+1:],skip_special_tokens=False)
     m=re.search(r"```json(.*)```",suffix,re.DOTALL)
     if m is None:reasons.append("no_fenced_json");continue
     try:d=json.loads(m.group(1).strip())
     except ValueError:reasons.append("invalid_json");continue
     reasons.append("missing_field" if not isinstance(d,dict) or not all(k in d for k in ["analysis","retrieval_reward","thinking_reward"]) else "parseable")
    failures.append(dict(row=r['reward_batch_row'],round=r['round_index'],attempt=len(vs)+1,finish=ch["finish_reason"],status=info['status'],candidate_status=reasons))
   vs.append(observed)
  assert not any(v is not None for v in vs[:-1])
  assert not vs or (vs[-1] is None)==r['fallback_zero']
  assert ((vs and vs[-1]) or [0,0])==value(r['final_parsed'])
 return dict(c,failures=failures,changes=changes)
def collect():
 data=dict(config=check_config(),runs={})
 for label,case in [('legacy',old),('D',new)]:
  events=read(case/'judge-events.jsonl')
  metrics=read(case/'metrics.jsonl')
  receipts=read(case/'rollout-receipts.jsonl')
  peaks=[{} for _ in metrics]
  import datetime
  for ln in (case/'gpu.csv').read_text().splitlines():
   if ln.count(',')!=2:continue
   stamp,gpu,mib=map(str.strip,ln.split(','))
   if not mib.isdigit():continue
   z=datetime.datetime.strptime(stamp,'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=datetime.timezone.utc).timestamp()
   for row,p in zip(metrics,peaks):
    if row['epoch']-row['timings']['step']<=z<=row['epoch']:p[gpu]=max(p.get(gpu,0),int(mib))
  steps=[]
  for m,p in zip(metrics,peaks):
   k=m['step']; subset=[r for r in events if r['step']==k]
   receipt=receipts[k-1]
   delta=json.loads((case/f'delta-{k}.json').read_text())
   a={n:delta[n] for n in ['mean','p95','max','generated','accepted']}
   assert a['accepted'] and a['mean']<=0.03 and a['p95']<=0.15
   assert receipt['native_ids']==m['total_ids']==m['matched_ids']==a['generated']==receipt['matched_ids']
   assert receipt['position']['misaligned_tokens']==0 and m['trajectories']==128
   judge=score_stats(subset)
   if label=='D':judge['paired']=replay(subset)
   steps.append(dict(step=k,timings=m['timings'],judge=judge,gate=a,receipt=receipt,peak_mib=p,
        grad_norm=m.get('grad_norm'),actions=m['valid_action_count'],positive_episodes=m['nonzero_rewards']))
  data['runs'][label]=dict(steps=steps,allocation_step=(case/'STEP').read_text().strip())
  print(label,len(steps),[(row['judge']['prefixes'],row['judge']['zero_fallback'],round(row['judge']['wall_s'],2)) for row in steps])
 if len(data['runs']['D']['steps'])==2:
  assert json.loads((new/'STATUS.json').read_text())['status']=='completed'
  (dest/'BENCHMARK.json').write_text(json.dumps(data,indent=2)+'\n')
 return data
if __name__=='__main__':collect()
