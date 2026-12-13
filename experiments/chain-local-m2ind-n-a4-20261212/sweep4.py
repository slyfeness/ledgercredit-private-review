from prepare import *
from collections import Counter
d=read(R/'review.local.json')
details={}
for key,r in d.items():
    details[key]={}
    for arm in ['A2-C3','Low','Greedy','A4']:
        rows=[r['outputs'][arm+str(i)] for i in [1,2]]
        facts=[{it['information'] for it in row['items']} for row in rows]
        ids=[{it['doc_id'] for it in row['items'] if it['doc_id'] in r['docs']} for row in rows]
        duplicates=[]
        units=[]
        bad=[]
        for row in rows:
            ls=[l for l in row['text'].splitlines() if l.strip()]
            duplicates.append(len(ls)-len(set(ls)))
            units.append(len(row['items']))
            bad.append([it['doc_id'] for it in row['items'] if it['doc_id'] not in r['docs']])
        details[key][arm]=dict(counts=units,document_set_equal=ids[0]==ids[1],text_set_equal=facts[0]==facts[1],extra_duplicate_lines=duplicates,bad_ids=bad)
for v in ['A2-C3','Low','Greedy','A4']:
    rows=[(k,y[v]) for k,y in details.items()]
    diff=[k for k,r in rows if r['document_set_equal'] and not r['text_set_equal']]
    print(v,'same docs different text',len(diff),'dups',sum(sum(x['extra_duplicate_lines']) for k,x in rows),'max',sorted([(max(x['extra_duplicate_lines']),k) for k,x in rows],reverse=True)[:4])
    print('invalid',[(k,x['bad_ids'][0][:3],x['bad_ids'][1][:3]) for k,x in rows if any(x['bad_ids'])][:12])
    print('swings',sorted([(abs(x['counts'][0]-x['counts'][1]),k,x['counts']) for k,x in rows],reverse=True)[:6])
    print('source',[(k.split('_')[1],x['counts']) for k,x in rows if k.split('_')[1] in ('16/S02','18/S15','03/S01','17/S02')])
write(R/'LINE_AUDIT.json',details)
