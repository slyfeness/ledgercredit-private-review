from cw_abcd_stats import *
from judge_d import answer
from collections import Counter
dest=Path(os.environ['OUT'])
all_rows={};full={}
def metrics(a,b):
 return dict(count=len(a),retrieval=sum(a[k][0]==b[k][0] for k in a),thinking=sum(a[k][1]==b[k][1] for k in a),
             both=sum(a[k]==b[k] for k in a),product=sum(a[k][0]*a[k][1]==b[k][0]*b[k][1] for k in a))
def check(arm):
 g={tuple(r['key']):r for r in map(json.loads,(out/(arm+'.jsonl')).open())}
 assert set(g)==set(idx)
 original={k:v['verdict'] for k,v in g.items()}
 c=Counter()
 diffs=[];changes=[]
 candidate={}; same_reply={}
 for key,row in sorted(g.items()):
  assert idx[key]['trace_sha256']==row['trace']
  trials=[]
  for i,at in enumerate(row['attempts'],1):
   ch=at['response']['choices'][0]
   direct=value(attempt_parse(ch['message'].get('content')))
   assert at['direct']==direct
   ids=ch['token_ids']
   body,info=answer(ids,ch["finish_reason"],attempt_parse,tok)
   new=value(attempt_parse(body))
   trials.append(new)
   strict,meta=judge_body("D",ids,ch["finish_reason"],tok)
   first=next((value(x) for j,t in enumerate(ids) if t==cl and (x:=attempt_parse(decode(ids[j+1:]))) is not None),None)
   c['attempts']+=1;c['direct_ok']+=direct is not None
   c['checked_ok']+=new is not None;c['strict_ok']+=strict is not None
   c['conflict']+=info['status']=='conflict'
   c['first_valid_diff']+=first!=new
   c['multiple_valid']+=info.get('valid',0)>1
   c['recovered']+=direct is None and new is not None
   c['lost']+=direct is not None and new is None
   c['strict_lost']+=direct is not None and strict is None
   if direct is not None:
    c['native_same']+=direct==new
    c['both_parsed']+=new is not None
    if direct!=new or direct!=value(strict):
     diffs.append(dict(row=key[0],round=key[1],attempt=i,native=direct,strict=value(strict),D=new))
  if not row['zero_fallback']:
   if trials[-1] is not None:same_reply[key]=trials[-1]
  c['first_success']+=trials[0] is not None
  decision=next((v for v in trials if v is not None),None)
  if decision is None and len(trials)<3:
   c['censored']+=1
   continue
  c['final_ok']+=decision is not None
  candidate[key]=decision if decision is not None else [0,0]
  c['used_attempts']+=(trials.index(decision)+1 if decision is not None else len(trials))
  if candidate[key]!=original[key]:
   changes.append(dict(row=key[0],round=key[1],native=original[key],D=candidate[key],
                      native_fallback=row['zero_fallback'],new_try=trials.index(decision)+1 if decision is not None else None,
                      last_try=len(trials)))
 all_rows[arm]=original;full[arm]=candidate
 return dict(counts=c,vs_native=metrics(candidate,original),same_reply=metrics(same_reply,original),
          differences_same_reply=diffs,differences_after_retries=changes)
r={a:check(a) for a in 'AC'}
r['D_vs_A']={k:metrics(full[k],all_rows['A']) for k in 'AC'}
r['noise_C_vs_A']=metrics(all_rows['C'],all_rows['A'])
r['D_A_vs_D_C']=metrics(full['A'],full['C'])
r['vs_original_step']={k:metrics(full[k],{q:value(v['final_parsed']) for q,v in idx.items()}) for k in 'AC'}
print(json.dumps(r))
(dest/'PAIRED.json').write_text(json.dumps(r,indent=2)+'\n')
