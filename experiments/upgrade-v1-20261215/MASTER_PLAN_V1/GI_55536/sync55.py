from pathlib import Path
import json,os
out=Path(os.environ['OUT'])
case=sorted(Path(os.environ['RUN']).glob('attempt-*'))[-1]
def lines(p):return [json.loads(x) for x in p.read_text().splitlines()]
turns=lines(case/'gi-turn-time.jsonl')
by_rank=[lines(case/f'sync-{k}.jsonl') for k in range(4)]
output=[]
for i,row in enumerate(turns):
    pre=[items[2*i] for items in by_rank]
    post=[items[2*i+1] for items in by_rank]
    assert all(q["phase"]=="load" for q in pre) and all(q["phase"]=="offload" for q in post)
    group=dict(step=sum(t["turn"]==1 for t in turns[:i+1]),turn=row["turn"],generation=row["timing"])
    for name,data in [('load',pre),('offload',post)]:
        group[name]=[q['seconds'] for q in data]
        group[name+'_max']=max(group[name])
    output.append(group)
summary=[]
for n in sorted(set(q['step'] for q in output)):
    subset=[q for q in output if q['step']==n]
    summary.append(dict(step=n,generation=sum(q['generation']['generation_timing/max'] for q in subset),
                        load=sum(q['load_max'] for q in subset),offload=sum(q['offload_max'] for q in subset)))
print(summary)
(out/'TIMERS.json').write_text(json.dumps(dict(sync=summary,turns=output,residency=lines(case/'retrieval-residency.jsonl')),indent=2)+'\n')
