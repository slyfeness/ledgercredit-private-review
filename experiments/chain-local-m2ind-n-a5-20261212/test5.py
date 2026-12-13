from prepare import *
from parse5 import align,cog
from request_m2ind import Job
import m2ind as m
assert align(['a','b'],'- [调用1] one\n- [调用2] two')[1]==[]
assert len(align(['a','b'],'- [调用1] one\n- [调用1] two\n- [调用3] c\nrest')[1])==4
a,b=cog('**思考**\n- x\n### 正式作答\n- y',1,'T1＋正式作答','test')
assert not b and [i['phase'] for i in a]==['思考','正式作答']
assert cog('ambiguous',1,'T1＋正式作答','test')[1]
assert cog('plain',1,'T1','test')[0][0]['content']=='plain'
for arm,c in arms.items():
    for j in jobs(R/arm):
        if j['skip']:continue
        p=Job(j,None).payload(1200)
        assert p['chat_template_kwargs']==dict(enable_thinking=arm=='C4-Think')
        assert p['max_tokens']==97104 and p['temperature']==0.6 and p['top_p']==0.95 and len(p['messages'])==2
n=sum(len(s['queries']) for t in m.CASES for s in traj(t)['stages'])
assert n==190,n
print('PASS',n,'tool calls per pass. 1364 payloads. Parser checks passed.')
files='INSTRUCTION.md PREPARED.json prepare.py test5.py parse5.py drive.py m2ind.py narr44.py stage_chain.py request_m2ind.py run_m2ind.py service_backend_m2ind.py serve_m2ind.sh batch.sh smoke_m2ind.py PROMPT_C1.md PROMPT_C2.md PROMPT_C4.md'.split()+[a+'/JOBS.jsonl' for a in arms]
for n in files:
    if n.endswith('.py'):compile((R/n).read_text(),n,'exec')
write(R/'FREEZE.json',{n:sha(R/n) for n in files})
