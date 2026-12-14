from baseline import *
for n in ['mapping.py','split.py','final_stage.py']:
    assert sha(P(n).read_bytes())==hs['CODE/'+n]
for n in ['baseline.py','analyze.py','test_controls.py']:
    raw=P(n).read_bytes()
    assert not pat.search(raw)
    compile(raw,n,'exec')
d={k:{'A0':process(k,'A0')} for k in sorted(logs)}
a=events(d,'A0')
assert a['counts']==dict(zip(TYPES,[44,43,16,1,27]))
write('BASELINE_AUDIT.json',dict(commit=COMMIT,matched=20,counts=a['counts'],states=a['states'],identical_mapped_outputs=True))
print('A0 20/20 exact replay',a['counts'],a['states'])
