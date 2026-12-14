from baseline import *
for n in ['baseline.py','report.py','analyze.py','verify_stats.py','pack.py']:
    raw=P(n).read_bytes()
    assert not pat.search(raw)
    compile(raw,n,'exec')
d={k:{**{g:old(k,g) for g in (*prev,*hist)},'A0':get(k,'A0')} for k in sorted(logs)}
for g in [*hist,*prev,'A0']:
    eq=events(d,g)==r13['revised']['events'][g]
    assert eq,g
for a,b in [hist,prev]:
    assert compare(d,a,b)==r13['revised']['jaccard'][a+' vs '+b]
    print(a,b,compare(d,a,b)['overall'])
print('5 control groups checked; SHA and exact statistics verified')
