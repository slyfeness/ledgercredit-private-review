from read6 import *
from collections import Counter
out={}
for arm,d in read(R/'COST.json').items():
    if arm.startswith('M0'):continue
    res=[]
    for r in d['requests']:
        a=raw(arm,r['id'])
        rs=a['reasoning_content'] or ''
        t=a['content'] or ''
        if r['tags_in_body']:
            j=t.find('</think>')
            print(t[j-150:j+130])
        if arm=='C3-4K' and any(e['reason']=='doc_not_in_stage' for e in r['issues']):
            tr=m.load_traj(A1/'inputs',a['tid'])
            print(r['id'],[d['id'] for d in tr['stages'][a['rows'][0]-1]['docs']])
            if '08/S04' in r['id']:
                u=a['request']['messages'][1]['content']
                print([l[:130] for l in u.splitlines() if 'Kendrick' in l or '15598' in l][:5])
        if re.search(r'(.{80,400}?)\1\1',rs,re.S):res.append(r['id'])
    print(arm,len(res),res[:2]);out[arm]=res
write(R/'REASONING_REPEATS.json',out)
print('C2',[(len(x['strict']),len(x['remaining'])) for x in read(R/'ISSUES.json') if x['src'].startswith('C2')][:5])

