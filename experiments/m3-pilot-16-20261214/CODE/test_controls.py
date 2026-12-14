from baseline import *
for n in ['baseline.py','report.py','analyze.py','verify_stats.py','pack.py']:
    raw=P(n).read_bytes()
    assert not pat.search(raw)
    compile(raw,n,'exec')
d={k:{g:old(k,g) for g in controls} for k in sorted(logs)}
for g in controls:assert events(d,g)==(r14 if g in prev else r15)['events'][g]
assert compare(d,*prev)==r14['jaccard']['P14-1 vs P14-2']
assert compare(d,*recent)==r15['jaccard']['P15-1 vs P15-2']
print('P14+P15: matched original mappings and statistics, 80/80')
