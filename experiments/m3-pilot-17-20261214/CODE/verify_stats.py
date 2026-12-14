from baseline import *
from mapping import tables
r=read('STATS.json')
keys={g:set() for g in ALL}
for g in ALL:
    types=Counter();extra=Counter();states=0;unmapped=0;state_unmapped=0
    for k in sorted(logs):
        if g=='A0':
            body=verified(f'OUTPUTS/{k}.md')
            obj=ref(f'MAPPED_OUTPUTS/{k}.json')
        else:
            body=P('OUTPUTS',g,k+'.md').read_bytes().decode()
            obj=read(P('MAPPED_OUTPUTS',g,k+'.json'))
        assert sha(body.encode())==obj['output_sha256']
        analysis,text,m,conv=extract(body,logs[k])
        assert dict(m,key=k,output_sha256=sha(body.encode()),log_sha256=logs[k]['log_sha'],compatible_sha256=sha(text.encode()))==obj
        side=P('OUT/SIDE_BY_SIDE',k+'.md').read_text()
        assert side.count(render(ALL))==logs[k]['steps']+1+int(bool(logs[k]['tail']))
        assert not tables(text,logs[k])['unparsed']
        for e in obj['events']:
            typ,need,cand=e['cells'][:3]
            types[typ]+=1
            if typ in TYPES[:2]:extra[k,typ,need,cand]+=1
            if e['location']['unit']:keys[g].add((k,typ,need,e['location']['unit']))
            else:unmapped+=1
            assert f"/{k}.md#L{e['original_line']})" in side
        for row in obj['states']:
            if row['original_cells'][0]=='STATE':
                states+=1
                state_unmapped+=int(not row['location']['unit'])
        assert sum(1 for q in obj['states'] if q['original_cells'][0] in TYPES[:2])==sum(1 for q in obj['events'] if q['cells'][0] in TYPES[:2])
    s=r['events'][g]
    assert types==Counter(s['counts']) and sum(types.values())==s['total']
    assert sum(n-1 for n in extra.values())==s['extra']
    assert (states,unmapped,state_unmapped)==(s['states'],s['unmapped'],s['unmapped_state'])
    assert sum(len(a['unparsed']) for a in s['structure'].values())==s['failed']+s['invalid']
assert list(r['events'])==['P17-1','P17-2','A0']
assert list(r['jaccard'])==['P17-1 vs P17-2','P17-1 vs A0','P17-2 vs A0']
assert all('P11R' not in P('OUT/SIDE_BY_SIDE',k+'.md').read_text() for k in logs)
assert all(a['group'] in groups for a in read('SCOPE/COST.json')['attempts'])
for pair,m in r['jaccard'].items():
    a,b=pair.split(' vs ')
    for t in ['overall',*TYPES]:
        x,y=({key for key in keys[g] if t=='overall' or key[1]==t} for g in (a,b))
        assert (len(x&y),len(x|y))==(m[t]['n'],m[t]['d'])
for k in logs:
    requests=[read(P('REQUESTS',g,k+'.json')) for g in groups]
    assert len({q.pop('cache_salt') for q in requests})==2
    assert requests[0]==requests[1]
    for q in requests:
        q.pop('max_tokens')
        q['messages'].pop(0)
    assert requests.count(requests[0])==2
for key in ['input','reasoning','content','completion','n','truncated','resends','marker_anomaly','empty']:
    assert sum(r['costs'][g][key] for g in groups)==r['combined'][key]
print('PASS: 60 trajectory mappings, STATE and event counts, duplicates, Jaccard, side-by-side, salts, cost totals.')

