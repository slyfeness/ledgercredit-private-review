from statistics_diag import *
st=load('STATS.json')
sets={};presence={}
for g in allg:
    rows=load(f'OUT/EVENTS/{g}.json')
    sets[g]=set()
    presence[g]=set()
    for k,stages in rows.items():
        md=P('OUT/SIDE_BY_SIDE',k+'.md').read_text()
        assert len(stages)==logs[k]['steps']==len(re.findall(r'(?m)^## S\d+(?:（末行）)?$',md))
        assert md.count('### '+g+'\n')==len(stages)
        m=read0('MAPPED_OUTPUTS/'+k+'.json') if g=='A0' else load(f'MAPPED_OUTPUTS/{g}/{k}.json')
        assert len(m['events'])==sum(map(len,stages.values()))
        for e in m['events']:
            typ,need=e['cells'][:2]
            unit=e['location']['unit']
            if unit and typ in types:sets[g].add((k,typ,need,unit))
        for i,rs in stages.items():
            if any(r['kind'] in types for r in rs):presence[g].add((k,i))
            assert all(r['raw'] in md for r in rs)
    if g!='A0':
        assert len(load('OUT/SIGNALS/'+g+'.json'))==173
        cost=load(f'METRICS/{g}/COST.json')
        for attr in ('empty','marker_anomaly','truncated','context_limit'):
            for x,v in cost['requests'].items():
                if v[attr]:print(attr,g,x)
for nm,s in st['jaccard'].items():
    x,y=nm.split('-')
    for t in ['overall',*types]:
        def pick(g):return {a for a in sets[g] if t=='overall' or a[1]==t}
        a,b=map(pick,(x,y))
        assert len(a&b)==s[t]['n'] and len(a|b)==s[t]['d']
    assert s['presence']['n']==173-len(presence[x]^presence[y])
for srv in load('CONFIG.json')['services']:
    assert srv['step']=='686' and srv['driver']==sha(P('driver.py').read_bytes())
print('Verified 20 comparisons with all four groups, 25 set intersections/unions, five presence scores, original event rows, and driver hashes')
