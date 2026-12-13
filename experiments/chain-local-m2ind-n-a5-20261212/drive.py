from prepare import *
from request_m2ind import Job,b,MODEL
from concurrent.futures import ThreadPoolExecutor
import run_m2ind as runner
for n,h in read(R/'FREEZE.json').items():assert sha(R/n)==h,n
assert b.wait_ready()['job']=='214928'
relay=b.Relay()
def token(rep,**kw):
    return relay.request(b.ENDPOINTS[rep]+'/tokenize',dict(model=MODEL,**kw),timeout=180)
batches={}
for arm,c in arms.items():
    think=arm=='C4-Think'
    group=sorted([j for j in jobs(R/arm) if not j['skip']],key=lambda j:(-len(j['messages'][1]['content']),j['pass'],j['job_id']))
    suffix='<|im_start|>assistant\n<think>\n'+('' if think else '\n</think>\n\n')
    ends=[token(i,prompt=suffix,add_special_tokens=False)['tokens'] for i in (0,1)]
    def check(pair):
        i,j=pair
        out=token(i%2,messages=j['messages'],chat_template_kwargs=dict(enable_thinking=think),add_generation_prompt=True)
        assert out['tokens'][-len(ends[i%2]):]==ends[i%2]
        assert j['think']==think and j['messages'][0]['content']==(R/f'PROMPT_C{c}.md').read_text()
        return Job(j,None).id,out['count']
    with ThreadPoolExecutor(max_workers=12) as ex: counts=dict(ex.map(check,enumerate(group)))
    assert len(group)==len(counts) and max(counts.values())<98304
    write(R/arm/'BUDGETS.json',counts)
    batches[arm]=(group,counts)
    print(arm,len(group),max(counts.values()),'input verified',flush=True)
for arm,(group,counts) in batches.items():
    dst=R/arm
    with runner.Telemetry(relay) as telem:
        rows,resumed=runner.run(relay,group,root=dst,log=lambda s:print(arm,s,flush=True))
    if resumed:rows=[read(dst/'RAW_M2IND'/j['pass']/(j['job_id']+'.json')) for j in group]
    failed=[]
    for a in rows:
        if not a['valid']:failed.append(a['call_id'])
        if a['request']:
            n=counts[a['call_id']]
            assert a['request']['chat_template_kwargs']=={'enable_thinking':arm=='C4-Think'} and a['max_tokens']==98304-n
            if a['valid']:assert a['usage']['prompt_tokens']==n
    write(dst/'TOKENS.json',runner.reasoning_counts(relay,rows))
    write(dst/'DONE.json',dict(arm=arm,calls=len(rows),resumed=resumed,wall=max(a['completed_at'] for a in rows)-min(a['sent_at'] for a in rows),failed=failed,metrics=telem.summary()))
    print(arm,'DONE',len(rows),'failed',len(failed),flush=True)
