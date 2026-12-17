import json,collections,os,re
from pathlib import Path
base=Path(os.environ['DATA'])/os.environ.get('PROBE_NAME','cycle-mtp-on3')/'GRPO-4B/attempt-1'
result={}
for f in sorted(base.glob('mtp-*.jsonl')):
    rr=[json.loads(line) for line in f.read_text().splitlines()]
    calc=lambda x: dict(rounds=len(x),Tokens=sum(r['completion_tokens'] for r in x),**{k:sum(r.get(k,0) for r in x) for k in ['spec_verify_ct','spec_draft_token_num','spec_accept_token_num']},zeros=sum(not r.get('spec_accept_token_num') for r in x))
    result[f.stem]=dict(all=calc(rr),first=calc(rr[:32]),rest=calc(rr[32:]),first_return=rr[0]['epoch'],last_return=rr[-1]['epoch'])
r=base.parent.parent.parent
timings={}
for k in ['01-projection','cycle-mtp-off',base.parent.parent.name]:
    d=r/k/'GRPO-4B/attempt-1'
    logs=(d/'train.raw').read_text(errors='replace')
    import datetime
    def sec(s):return datetime.datetime.fromisoformat(s).replace(tzinfo=datetime.timezone.utc).timestamp()
    info={}
    for kind in ('Prefill','Decode'):
        a=[sec(t) for t in re.findall(r'\[(2026-\d\d-\d\d \d\d:\d\d:\d\d)\] '+kind+' batch,',logs)]
        info[kind]=[min(a),max(a)] if a else []
    d1=json.loads((d/'delta-1.json').read_text())
    info['outliers_rows_count']=len(set(x['batch_index'] for x in d1['top20']))
    info['top_three']=[{field:t[field] for field in ('batch_index','round','pos','delta')} for t in d1['top20'][:3]]
    print(k,info)
    timings[k]=info
result['timings']=timings
out=Path(os.environ["OUT"])
if (base/'rollout-receipts.jsonl').is_file():(out/'MTP_RANKS.json').write_text(json.dumps(result,indent=2)+'\n')
