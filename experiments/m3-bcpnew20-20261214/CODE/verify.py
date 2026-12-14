from build import *
from parse import parse, TYPES
from statistics import median
st=read('STATS.json')
ids=set()
for name,keys in [('train17',primary),('all20',logs)]:
    sets={}
    for g in groups:
        ctr=Counter();sets[g]=set()
        for k in keys:
            p=read(P('PARSED',g,k+'.json'))
            b=P('OUTPUTS',g,k+'.md').read_bytes()
            assert p==dict(parse(b.decode(),g),group=g,key=k,output_sha256=sha(b))
            lines=b.decode().splitlines()
            known={}
            for t in ('events','states','invalid','failed','placeholders','headers','separators','other_table'):
                for a in p[t]:
                    n=a['line'];assert n not in known and lines[n-1]==a['raw']
                    known[n]=t
                    if t=='events':
                        assert a['label'] in TYPES and [a['label'],a['need_id'],a['position']]==[a['cells'][i].strip() for i in (0,1,3)]
                        sets[g].add((k,a['label'],a['need_id'],''.join(a['position'].split())))
                        ctr[a['label']]+=1;ctr['total']+=1
                    else:ctr[t]+=1
            assert all(i in known for i,l in enumerate(lines,1) if l.strip().startswith('|') or l.count('|')>=p['width']-1)
            for i,l in enumerate(lines,1):
                if i not in known and l.count('|')>=2:print('check non-table',g,k,i,l.count('|'))
            if not p['headers'] and p['events']:print('no header',g,k)
        assert all(ctr[t]==i for t,i in st[name]['counts'][g].items())
    for pair,y in st[name]['jaccard'].items():
        a,b=[sets[g] for g in pair.split(' vs ')]
        assert (len(a&b),len(a|b))==(y['n'],y['d'])
    v=st[name]['cost']
    rows=[row for wave in ('train17','extra3') for row in read('METRICS/'+wave+'/COST.json')['attempts'] if row['key'] in keys]
    assert v['n']==len(rows)==len(keys)*4+v['resends']
    assert v['median_s']==median(r['elapsed_s'] for r in rows)
    assert all(v[t]==sum(r[t] for r in rows) for t in ('reasoning','content','completion'))
    print(name,'verified',len(keys)*4,'tables, counts, Jaccard and costs')
