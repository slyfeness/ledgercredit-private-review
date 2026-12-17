"""Rebuild step 1 EG prompts in memory. Only aggregate metadata leave this job."""
import json, os, sys, yaml, hashlib, time
from pathlib import Path
from types import SimpleNamespace as NS
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pyarrow.parquet as pq
from transformers import AutoTokenizer
import eg_outcome as eg
out=Path(os.environ['OUT'])
p=Path(os.environ['CASE'])
assert sys.argv[1:] in (['prepare'],['replay'])
manifest=json.loads((out.parent/'EG_GI_4B/RUNTIME.json').read_text())['eg']['private_trajectories']
cfg=yaml.safe_load((p/'RESOLVED_CONFIG.yaml').read_text())
ds=Path(cfg['data']['train_files'])
assert ds==Path(os.environ['w'])/'speed227951/train-CW-GRPO.parquet'
questions=pq.ParquetFile(ds).read(columns=['metadata.id','extra_info.question','extra_info.split','reward_model.ground_truth.target']).to_pylist()
assert all(x['extra_info']['split']=='train' for x in questions)
bank={x['metadata']['id']:x for x in questions}
assert len(bank)==len(questions)
tok=AutoTokenizer.from_pretrained(cfg['actor_rollout_ref']['model']['path'],local_files_only=True)
base=json.loads((p/'eg-outcome-1.json').read_text())
assert not base['excluded'] and base['attempts']==128 and base['prompt_sha256']==eg.FIG6_SHA
rows=[]
ids=[]
template=eg.template()
for i in range(128):
    f=p/f'trajectory-{i+1:03}.json'
    raw=f.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest[f.name]
    row=json.loads(raw)['rows'][0]
    q=bank[row['qid']]
    ids.append(row['qid'])
    target=q['reward_model']['ground_truth']['target']
    gold=target if isinstance(target,str) else target[0]
    start,end=row['assistant_mask_runs'][-1]
    assert end==1+row['native_round_last_token_indices'][-1]
    b=NS(batch={k:np.asarray([row['tensors'][k]]) for k in ('responses','response_mask')},
         non_tensor_batch={'sampled_rollout_audit':[{'rounds':[dict(offset=start,sampled=end-start)]}]})
    body=eg.final_body(b,0,tok)
    text=template.format(question=q['extra_info']['question'],response=body,correct_answer=gold)
    a=row['eg_annotation']
    assert not a['exclusion'] and a['outcome'] in (0,1)
    rows.append((text,int(a['outcome'])))
assert len(set(ids))==16 and set(Counter(ids).values())=={8}
assert Counter(s for _,s in rows)==Counter(x['outcome'] for x in base['rows'])
summary=dict(rows=len(rows),unique_questions=len(set(ids)),per_question=8,verified_trajectory_hashes=len(rows),template_sha256=eg.FIG6_SHA,
    ordered_pair_digest=hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest(),
    original_yes=sum(s for _,s in rows),original_success=128,original_seconds=base['seconds'],
    concurrency=eg.WORKERS,read_timeout=None,enable_thinking=False)
artifact=out/'PREPARED.json'
if sys.argv[1]=='prepare':
    artifact.write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)
    sys.exit(0)
assert json.loads(artifact.read_text())==summary
result=out/'OUTCOME_OFF.json'
if result.exists():raise FileExistsError(result)
request=eg.local_client()
def one(pair):
    prompt,s=pair
    start=time.monotonic()
    parsed,errors=eg.ask(prompt,request)
    return dict(original=s,off=parsed,errors=errors,seconds=time.monotonic()-start)
start=time.monotonic()
with ThreadPoolExecutor(max_workers=eg.WORKERS) as pool:
    stats=list(pool.map(one,rows))
total=time.monotonic()-start
valid=[r for r in stats if r['off'] is not None]
matched=sum(r['original']==r['off'] for r in valid)
ok=sum(not x['errors'] for x in stats)
res=dict(wall=total,longest=max(x['seconds'] for x in stats),first_ok=ok,parsed=len(valid),count=len(stats),
    success_rate=len(valid)/len(stats),matched=matched,agreement=matched/len(valid) if valid else None,
    retries=sum(len(x['errors'])-(x['off'] is None) for x in stats),
    errors=dict(Counter(e for x in stats for e in x['errors'])))
result.write_text(json.dumps(dict(res,pairs=stats),indent=2)+'\n')
print(res)
