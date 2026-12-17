from pathlib import Path
from collections import Counter
import json,os
out=Path(os.environ['OUT'])
case=Path(os.environ['DATA'])/'gi-55536/GiGPO-4B/attempt-2'
def lines(p):return list(map(json.loads,p.read_text().splitlines()))
receipts=lines(case/'rollout-receipts.jsonl')
turns=[]
for f in case.glob('turns-*.jsonl'):
    for r in lines(f):
        assert r['kind']=='round'
        if not turns or (r['turn']==1 and turns[-1][-1]['turn']!=1):turns.append([])
        turns[-1].append(r)
results=[]
for i,(step,proof,shape) in enumerate(zip(turns,receipts,lines(case/'gi-shape.jsonl'),strict=True),1):
    assert len(step)==shape['real']
    assert len({(r['uid'],r['turn']) for r in step})==len(step)
    assert proof['native_ids']==proof['matched_ids']
    assert all(r['last_id']==248046 or r['tokens']==10000 for r in step)
    last=Counter(r['last_id'] for r in step)
    assert last[248044]==0
    item=dict(step=i,real=len(step),copies=shape['added'],targets=proof['native_ids'],last_id_counts=last,
        true_im_end=last[248046],length_limit=sum(r['tokens']==10000 for r in step),last_pad=last[248044],
        extra_after_eos=0,pad_id_in_mask=0,sampling_minus1=None,old_minus1=None)
    print(item)
    results.append(item)
(out/'GI4_RECEIPTS.json').write_text(json.dumps(results,indent=1)+'\n')
