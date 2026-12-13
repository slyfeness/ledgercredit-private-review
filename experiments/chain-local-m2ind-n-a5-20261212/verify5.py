from rd import *
import m2ind as m
from collections import Counter
calc=Counter()
from parse5 import cog
for ps in ['pass1','pass2']:
    for t in m.CASES:
        tr=traj(t)
        old=read(A4/'LEDGERS'/ps/(t+'.json'))
        for model,version in [('C4','A5-N'),('C4-Think','A5-T')]:
            led=read(R/version/'LEDGERS'/ps/(t+'.json'))
            for n in ('evidence','no_info'):assert led[n]==old[n]
            assert len(led['cognition'])==len(set(z['source'] for z in led['cognition']))
            for k,st in enumerate(tr['stages'],1):
                pos=m.fragment(tr,4,k)[1]['pos']
                file=f'{model}/RAW_M2IND/{ps}/{t}/S{k:02}_c4.json'
                rows=[z for z in led['cognition'] if z['source'].startswith(file+'#')]
                if not (R/file).is_file():
                    assert not rows
                    continue
                raw=read(R/file)
                body=raw['content']
                assert all(z['position']==pos and (z['phase']=='思考' or '＋正式作答' in pos and z['phase']=='正式作答') and z['content']==body.splitlines()[int(z['source'].split(':L')[-1])-1] for z in rows)
                if '＋正式作答' in pos:assert {z['phase'] for z in rows}=={'思考','正式作答'}
                assert rows
                calc[version+' records']+=len(rows)
                calc[version+' responses']+=1
            calc[version+' reused A4 ledgers']+=1
for a in arms:
    j=jobs(R/a)
    assert len(j)==346
    for x,y in zip(j[:173],j[173:]):
        assert x['job_id']==y['job_id'] and x['skip']==y['skip']
        if x['skip']:continue
        assert x['messages']==y['messages'] and x['salt']!=y['salt']
        calc[a+' pairs']+=1
a4=read(A4/'COST.json')['A4']
calc['A4 C3 chars']=sum(len(read(A4/k)['content']) for k in read(R/'REUSED_C3.json'))
calc['A4 C3 tokens']=a4['content']['total']
write(R/'CHECKS.json',calc)
print(calc)
for arm,key in [('C1','15.1'),('C4-Think','15.1')]:
    for p in [1,2]:print(arm,p,result(arm,key,p)[-290:])
for a in ('b4','C4','C4-Think'):
    print(a,[result(a,'06.6',p)[-140:] for p in [1,2]])

