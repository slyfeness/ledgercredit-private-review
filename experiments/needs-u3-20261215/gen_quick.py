from pathlib import Path
s=Path('ledgercredit/quick.py').read_text()
def sub(a,b):
    global s
    assert s.count(a)==1
    s=s.replace(a,b)
sub('        g,k,i=job\n        msg=payload',"""        g,k,i=job
        think=a.thinking_by_group[g]
        kw=template(think,a.budget)
        msg=payload""")
sub('for g in groups for i,k in enumerate(rows)]','for i,k in enumerate(rows) for g in groups]')
sub("    print('Checked',len(jobs)","    validate_batch(jobs,requests,groups)\n    print('Checked',len(jobs)")
Path('u3/quick_u3.py').write_text(s)
