"""Read only the schema of stored M3 predictions, no raw trajectories or answer sources."""
from pathlib import Path
from collections import Counter
import os,json,hashlib
root=Path(os.environ['p'])/'dist/MAPPED_OUTPUTS/E2E-1'
from smoke_bridge import project_units
locations=json.loads((root.parents[1]/'LOCATIONS.json').read_bytes())
counts=Counter()
gates=Counter()
for i in range(1,21):
    item=json.loads((root/f'new20c_{i:02}.json').read_bytes())
    assert item['key']==f'new20c_{i:02}'
    counts['objects']+=1
    loc=locations[item['key']]
    assert item['log_sha256']==loc['log_sha']
    units={f'S{j}':j for j in range(1,loc['steps']+1)}
    if loc['tail']:units[loc['tail']]=loc['steps']+1
    try:
        events,states=project_units(item,item['key'],units)
        counts['complete_position_projections']+=1
        counts['projected_events']+=len(events)
        counts['projected_explicit_states']+=len(states)
    except ValueError as e:
        gates[str(e)]+=1
    for field in ('facts','needs','stage_verification','binding'):
        counts['with_'+field]+=int(field in item)
    for record in item['events']:
        label=record['original_cells'][0]
        assert label in ('P-ret','P-use','E','O','W')
        counts[label]+=1
        counts['unmapped']+=int(not record['location']['unit'])
        for f in {'P-ret':['fact_ids'],'P-use':['fact_ids','quote'],'E':['damage'],'O':['opportunity_id','available_stage'],'W':['quote']}[label]:
            counts[label+'_with_'+f]+=int(f in record)
    for record in item['states']:
        counts['explicit_states']+=int(record['original_cells'][0]=='STATE')
files=[Path(os.environ['f'])/x for x in ('core.py','semantic.py','training.py')]+[root.parents[1]/'ledgercredit'/x for x in ('mapping.py','split.py','final_stage.py')]
res=dict(job=os.environ['SLURM_JOB_ID'],schema_only=True,first_blocker_per_file=gates,counts=counts,sha256={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in files})
print(json.dumps(res,indent=2))
Path('LOGS/schema.json').write_text(json.dumps(res,indent=2)+'\n')
