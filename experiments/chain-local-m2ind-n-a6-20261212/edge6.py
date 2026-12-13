from read6 import *
gpu=[read(R/d/'GPU_IDLE_M2IND_SERVICE.json') for d in ('runtime_mtp','runtime_base','runtime')]
assert all(o['allocation']=='214928' and o['four_idle'] and o['model_stopped'] and len(o['hardware'])==4 and all(int(h[-1])==0 for h in o['hardware']) for o in gpu)
write(R/'GPU_IDLE.json',dict(four_idle=True,receipts=gpu))
for arm,d in read(R/'COST.json').items():
    if arm.startswith('M0'): continue
    rr=d['requests']
    print(arm)
    for r in [min(rr,key=lambda x:x['content']),max(rr,key=lambda x:x['content']),max(rr,key=lambda x:x.get('docs',x['input']))]:
        t=raw(arm,r['id'])['content'] or ''
        print(r['id'],r.get('docs'),r['input'],r['end_index'],r['content'],t[:35],t[-45:])
    print('boundary offset', sorted({r['end_index']-r['budget'] for r in rr if r['budget_class']=='boundary'}))
    print('problems',[(r['id'],r['issues'][:1]) for r in rr if r['repeat80'] or r['issues'] or r['tags_in_body']][:3])

