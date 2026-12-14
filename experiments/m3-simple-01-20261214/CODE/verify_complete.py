from parse_simple import *
r=read('STATS.json')
all_events={};count=Counter()
for g in ['A0',*groups]:
    keys=set()
    it=Counter()
    for k in logs:
        side_text=P('OUT/SIDE_BY_SIDE',k+'.md').read_text()
        if g=='A0':obj=ref('MAPPED_OUTPUTS/'+k+'.json')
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
            assert f"[L{e['original_line']}](" in side_text
            tp,need,cand=e['cells'][:3]
            it[k,tp,need,cand]+=1;count[g]+=1
            if e['location']['unit']:keys.add((k,tp,need,e['location']['unit']))
        assert side_text.count('| S1 | S2 | A0 |')==logs[k]['steps']+int(bool(logs[k]['tail']))+1
    assert count[g]==r['events'][g]['total']
    assert sum(n-1 for (_,t,_,_),n in it.items() if t in TYPES[:2])==r['events'][g]['extra']
    all_events[g]=keys
for name,stats in list(r['jaccard'].items())+[('S1-S2',r['paired_without_o']),('S1-S2',r['without04'])]:
    a,b=name.split('-')
    for typ,val in stats.items():
        if typ=='by_trajectory':continue
        def sel(g):return {k for k in all_events[g] if k[0] in stats['by_trajectory'] and (typ=='overall' or k[1]==typ) and (k[1]!='O' or 'O' in stats)}
        x=sel(a);y=sel(b)
        assert val['n']==len(x&y) and val['d']==len(x|y)
print('S1/S2/A0 counts, duplicates, literal rows, location sections and Jaccard verified',count)
for g in groups:
    for z in r['events'][g]['issues']:
        if z['problem']=='unmapped':
            raw=P('OUTPUTS',g,z['key']+'.md').read_text().splitlines()[z['line']-1]
            assert z['place'] in raw
assert len(r['without04']['by_trajectory'])==19 and 'new20c_04' not in r['without04']['by_trajectory']
print('19/20 trajectory scopes and unmapped field text verified')
