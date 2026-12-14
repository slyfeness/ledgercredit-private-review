from baseline import *
for n in ['baseline.py','report.py','analyze.py','verify_stats.py','pack.py']:
    raw=P(n).read_bytes()
    assert not pat.search(raw)
    compile(raw,n,'exec')
d={k:{g:old(k,g) for g in prev} for k in sorted(logs)}
for g in prev:assert events(d,g)==r14['events'][g]
assert compare(d,*prev)==r14['jaccard']['P14-1 vs P14-2']
print('P14: matched original mappings and statistics, 40/40')
