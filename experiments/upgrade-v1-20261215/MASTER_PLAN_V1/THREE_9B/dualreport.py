"""Compare one and two TP2 servers with the same 128 client slots. No gradient updates."""
from cw_replay9 import *
import numpy as np
def measure(path):
    records=list(map(json.loads,path.open()))
    assert len(records)==242
    keys={(x['reward_batch_row'],x['round_index']):x['trace_sha256'] for x in records}
    assert len(keys)==242
    a=[x['start'] for x in records];z=[x['start']+x['seconds'] for x in records]
    result=Counter();durations=[];tokens=[];unclosed=0
    for x in records:
        if x.get('http')!=200:result['transport']+=1;continue
        q=x['response']['choices'][0]
        body,info=from_choice(q,parse)
        result[info['status']]+=1
        durations.append(x['seconds'])
        tokens.append(len(q['token_ids']))
        unclosed+=tok.token_to_id('</think>') not in q['token_ids']
    total=max(z)-min(a)
    return keys,dict(n=len(keys),seconds=total,last_gap=max(z)-sorted(z)[-2],longest=max(durations),p95=float(np.percentile(durations,95)),status=result,generated=sum(tokens),tps=sum(tokens)/total,no_end=unclosed,length_p95=float(np.percentile(tokens,95)),max_tokens=max(tokens),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
a,one=measure(raw/'t1-cycle-cw9-2.jsonl')
b,two=measure(raw/'dual-t1.jsonl')
assert a==b
print(one,two)
summary={'single':one,'dual':two,'identical_trace_hashes':len(a),'relative':one['seconds']/two['seconds']}
(p/'DUAL.json').write_text(json.dumps(summary,indent=1)+'\n')
