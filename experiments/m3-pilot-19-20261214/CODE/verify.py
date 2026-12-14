from build import *
from parse import parse,TYPES
from final_stage import extract
from statistics import median
s=read('STATS.json')
cfg=read('CONFIG.json')
locs=read('LOCATIONS.json')
for g in groups:
    stats=s['events'][g]
    counts=Counter();bad=Counter();states=0
    for k in keys(g):
        b=P('OUTPUTS',g,k+'.md').read_bytes()
        lines=b.decode().splitlines()
        m=read(P('PARSED' if g.startswith('B') else 'MAPPED_OUTPUTS',g,k+'.json'))
        assert m['output_sha256']==sha(b)
        if g[0]=='B':
            assert m==dict(parse(b.decode(),'N17'),key=k,group=g,output_sha256=sha(b))
            known=set()
            for cat in ['events','states','headers','separators','invalid','failed','other_table','placeholders']:
                for rec in m[cat]:
                    n=rec['line']
                    assert rec['raw']==lines[n-1] and n not in known
                    known.add(n)
                    if cat in ['events','states']:
                        assert [rec['label'],rec['need_id'],rec['position']]==[rec['cells'][i].strip() for i in (0,1,3)]
                bad[cat]+=len(m[cat])
            assert all(i in known for i,l in enumerate(lines,1) if l.strip().startswith('|') or l.count('|')>=8)
            counts.update(e['label'] for e in m['events'])
            states+=len(m['states'])
        else:
            a,text,base,conv=extract(b.decode(),locs[k])
            assert m==dict(base,key=k,output_sha256=sha(b),log_sha256=locs[k]['log_sha'],compatible_sha256=sha(text.encode()))
            counts.update(e['cells'][0] for e in m['events'])
            rs=[r for r in m['states'] if r['original_cells'][0]=='STATE']
            states+=len(rs)
            bad['unmapped']+=sum(not x['location']['unit'] for x in m['events'])
            bad['unmapped_state']+=sum(not x['location']['unit'] for x in rs)
            bad['unparsed']+=len(a['summary']['unparsed'])
        for err in stats['issues']:
            if err['key']==k:
                assert err['raw'].strip()==lines[err['line']-1].strip()
    if g[0]=='B':
        assert all(bad[t]==stats[t] for t in ('failed','invalid'))
        assert stats['unmapped'] is stats['unmapped_state'] is None
    else:
        assert bad['unparsed']==stats['failed']+stats['invalid']
        assert all(bad[t]==stats[t] for t in ('unmapped','unmapped_state'))
    assert states==stats['states'] and counts==Counter(stats['counts']) and sum(counts.values())==stats['total']
    print(g,'recomputed',sum(counts.values()),'events;',states,'states;',len(stats['issues']),'issues')
z=s['cost']
c=read('METRICS/COST.json')
assert z['wall']==c['end']-c['start']
assert z['n']==len(c['attempts'])==80+z['resends']
assert z['median_s']==median(x['elapsed_s'] for x in c['attempts'])
assert all(z[t]==sum(x[t] for x in c['attempts']) for t in ('input','reasoning','content','completion','empty','marker_anomaly','truncated'))
assert cfg['telemetry']['batch']['replica_counts']=={'0':40,'1':40}
assert len(set(cfg['cache_salts'].values()))==4
print('PASS cost, dispatch & file-level verification')
