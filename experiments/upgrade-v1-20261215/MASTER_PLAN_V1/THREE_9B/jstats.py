"""Count only raw output token IDs, never publish prompt text."""
from pathlib import Path
import json,sys,hashlib,os
from collections import Counter
import numpy as np
sys.path.insert(0,'code')
from judge_d import tokenizer
tok=tokenizer()
y=Path(os.environ["OUT"])
data=Path(os.environ["DATA"])
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dist(vals):
    if not vals:return None
    return dict(n=len(vals),min=min(vals),p50=float(np.median(vals)),p95=float(np.percentile(vals,95)),max=max(vals))
def tail(ids):
    v=ids[-200:]
    return 1-len(set(zip(v,v[1:],v[2:],v[3:])))/max(len(v)-3,1) if len(v)>3 else 0
def repeated(ids):
    # Exact longest repeated, non-overlapping run, in token units.
    v=np.array(ids,dtype=np.int32).tobytes()
    def dup(k):
        block=k*4
        seen=set()
        for start in range(block,len(v)-block+1,4):
            seen.add(v[start-block:start])
            if v[start:start+block] in seen:return True
        return False
    return {str(i):dup(i) for i in (32,128)}
def count(events):
    a=[];targets=[];fallback=0;bound=[]
    for t in events:
        found=0
        if t['fallback_zero']:fallback+=1
        for j,x in enumerate(t['attempts']):
            if 'response' not in x:continue
            ch=x['response']['choices'][0]
            ids=ch['token_ids']
            end=tok.token_to_id('</think>') in ids
            metric=dict(i=t['reward_batch_row'],round=t['round_index'],attempt=j+1,cut=end,tokens=len(ids),
                        finish=ch['finish_reason'],fallback=t['fallback_zero'],sec=x['seconds'],
                        status=x['D']['status'],rep4=tail(ids))
            metric["repeat"]=repeated(ids)
            a.append(metric)
            bound+=[(x['start'],1),(x['start']+x['seconds'],-1)]
            if not end:
                found+=1
        if found:targets.append((found,t['fallback_zero']))
    high=curr=0
    for t,z in sorted(bound):
        curr+=z;high=max(high,curr)
    bad=[v for v in a if not v['cut']]
    ok=[v for v in a if v['cut']]
    return dict(tasks=len(events),replies=len(a),max_overlap=high,span=max(bound)[0]-min(bound)[0],
        fallback=fallback,any_missing_tasks=len(targets),any_missing_final_zero=sum(f for _,f in targets),
        no_end=len(bad),dup_all={str(k):sum(v["repeat"][str(k)] for v in a) for k in (32,128)},fail=Counter(v['status'] for v in a),finish=Counter(v['finish'] for v in bad),
        chars_unit='raw generated token IDs',length=dist([v['tokens'] for v in a]),closed_length=dist([v['tokens'] for v in ok]),
        no_end_length=dist([v['tokens'] for v in bad]),tail4_missing=dist([v['rep4'] for v in bad]),
        tail4_closed=dist([v['rep4'] for v in ok]),duplicate={str(k):sum(v['repeat'][str(k)] for v in bad) for k in (32,128)},
        fallback_with_closure=Counter(v["status"] for v in ok if v["fallback"]),longest=max(a,key=lambda x:x['sec']),missing=bad)
def read(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.endswith('}')]
if __name__!='__main__':
    pass
report={}
for label,src in [] if __name__!="__main__" else [('CW9','cycle-cw9/CW-GRPO-9B'),('CW9cold','cw9four/CW-GRPO-9B'),('CW4','cycle-cw4/CW-GRPO-4B')]:
    case=data/src/'attempt-1'
    assert 'max_llm_judge_workers: 128' in (case/'RESOLVED_CONFIG.yaml').read_text()
    tasks=read(case/'judge-events.jsonl')
    for i in (1,2):
        if not (case/f'turn-{i}-scored').is_file():continue
        r=count([t for t in tasks if t['step']==i])
        report[f'{label}-{i}']=r
        print(label,i,*[r[k] for k in ('tasks','replies','max_overlap','no_end','fallback','any_missing_tasks','any_missing_final_zero','length','no_end_length','duplicate','finish','tail4_missing')])
model=Path(os.environ['b'])/'models/Qwen3.8-27B'
report['source']={p:sha(model/p) for p in ('generation_config.json','README.md','tokenizer.json')}
if __name__=='__main__':(y/'CW_T0.json').write_text(json.dumps(report,indent=1)+'\n')
