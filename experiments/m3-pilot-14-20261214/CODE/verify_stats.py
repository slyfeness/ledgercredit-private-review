from baseline import *
r=read('STATS.json')
all_events={};count=Counter()
for g in ALL:
    keys=set()
    it=Counter()
    for k in logs:
        side_text=P('OUT/SIDE_BY_SIDE',k+'.md').read_text()
        if g in (*prev,*hist):obj=old(k,g)
        elif g=='A0':obj=ref('MAPPED_OUTPUTS/'+k+'.json')
        else:
            obj=read(P('MAPPED_OUTPUTS',g,k+'.json'))
            orig=P('OUTPUTS',g,k+'.md').read_bytes().decode()
            comp=P('OUT/COMPATIBLE',g,k+'.md').read_bytes().decode()
            assert sha(comp.encode())==obj['compatible_sha256']
            idx={i+1 for i,t in enumerate(orig.splitlines()) if t.strip()}
            idx_stored=[e['original_line'] for e in obj['events']]
            for f in ['source_headers','invalid_labels','unparsed','outside']:idx_stored.extend(z['line'] for z in obj[f])
            assert len(idx_stored)==len(set(idx_stored)) and set(idx_stored)<=idx
            for i in idx-set(idx_stored):
                assert re.fullmatch(r'[-:|\s]+',orig.splitlines()[i-1]),(g,k,i)
            assert not obj['states']
        for e in obj['events']:
            if g not in ("P12-2",hist[1]):assert f"[L{e['original_line']}](" in side_text
            tp,need,cand=e['cells'][:3]
            it[k,tp,need,cand]+=1;count[g]+=1
            if e['location']['unit']:keys.add((k,tp,need,e['location']['unit']))
        assert side_text.count('| P14-1 | P14-2 | '+hist[0]+' | P12-1 | A0 |')==logs[k]['steps']+int(bool(logs[k]['tail']))+1
    assert count[g]==r['events'][g]['total']
    assert sum(n-1 for (_,t,_,_),n in it.items() if t in TYPES[:2])==r['events'][g]['extra']
    all_events[g]=keys
for name,stats in r['jaccard'].items():
    a,b=name.split(' vs ')
    assert len(stats['by_trajectory'])==20
    for typ,val in stats.items():
        if typ not in ['overall',*TYPES]:continue
        def sel(g):return {k for k in all_events[g] if k[0] in stats['by_trajectory'] and (typ=='overall' or k[1]==typ) and (k[1]!='O' or 'O' in stats)}
        x=sel(a);y=sel(b)
        assert val['n']==len(x&y) and val['d']==len(x|y)
print('P14/P13/P12/A0 counts, duplicates, literal rows, location sections and Jaccard verified',count)
for g in groups:
    attempts=[x for x in read(P('METRICS','COST.json'))['attempts'] if x['group']==g]
    for z in attempts:
        if z['truncated'] or z['context_limit']:assert sum(y['key']==z['key'] for y in attempts)==z['attempt']
        assert z['elapsed_s']<=2700
    assert len(attempts)==20+r['costs'][g]['resends']
    assert r['costs'][g]['input']==sum(x['input'] for x in attempts)
    assert sum(x['completion'] for x in attempts)==r['costs'][g]['completion']
    for k in logs:
        first=read(P('REQUESTS',groups[0],k+'.json'))
        assert dict(first,temperature=temps[g],cache_salt=salts[g])==read(P('REQUESTS',g,k+'.json'))
for key in ['input','reasoning','content','completion','n','truncated','resends','marker_anomaly','empty']:
    assert sum(r['costs'][g][key] for g in groups)==r['combined'][key]
print('Verified all groups, cost accounting, sampling and retry bounds.')

