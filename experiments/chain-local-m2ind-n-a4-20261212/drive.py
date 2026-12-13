import sys,time,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import run_m2ind as r
from prepare import read, write, sha
from request_m2ind import Job, MODEL, b
root=Path(__file__).resolve().parent
assert Path.cwd()==root
plan=read(root/'FREEZE.json')
for f,h in plan.items():assert sha(root/f)==h,f
meta=b.wait_ready()
assert meta['job']=='214928' and meta['enable_thinking'] is True
relay=b.Relay()
jobs=[r.json.loads(x) for x in (root/'JOBS.jsonl').read_text().splitlines()]
assert len(jobs)==346 and all(j['column']==3 and j['messages'][0]==dict(role='system',content=(root/'PROMPT_A2_C3.md').read_text()) for j in jobs)
suffix='<|im_start|>assistant\n<think>\n'
def tokens(rep,**kw):
    return relay.request(b.ENDPOINTS[rep]+'/tokenize',dict(model=MODEL,**kw),timeout=120)
def prep(rep,msg):
    out=tokens(rep,messages=msg,chat_template_kwargs={'enable_thinking':True},add_generation_prompt=True)
    assert out['tokens'][-len(ends[rep]):]==ends[rep] and 0<out['count']<98304
    return out['count']
ends=[tokens(i,prompt=suffix,add_special_tokens=False)['tokens'] for i in (0,1)]
def check(pair):
    i,j=pair
    n=prep(i%2,j['messages'])
    return dict(call_id=j['pass']+'/'+j['job_id'],input_tokens=n,max_tokens=98304-n)
with ThreadPoolExecutor(max_workers=12) as pool: budgets=list(pool.map(check,enumerate(jobs)))
write(root/'BUDGETS.json',budgets)
counts={x['call_id']:x['input_tokens'] for x in budgets}
def separated(obj):
    m=obj['choices'][0]['message']
    detail=obj['usage'].get('completion_tokens_details') or {}
    return bool(m.get('reasoning_content') or m.get('reasoning')) and not re.search(r'</?think>',m.get('content') or '')
from prepare import A2
for spec in jobs:
    req=read(A2/'C3/RAW_M2IND'/spec['pass']/(spec['job_id']+'.json'))['request']
    obj=Job(spec,None)
    assert obj.payload(counts[obj.id])==dict(req,chat_template_kwargs={'enable_thinking':True},max_tokens=98304-counts[obj.id],cache_salt=spec['salt'])
print('ready',meta['step'],'validated',len(budgets),'minimum output space',min(x['max_tokens'] for x in budgets),flush=True)
for column in (3,):
    key=f'C{column}'
    dst=root/key
    dst.mkdir(exist_ok=True)
    group=sorted((j for j in jobs if j['column']==column),key=lambda j:(-len(j['messages'][1]['content']),j['pass'],j['job_id']))
    start=time.time()
    with r.Telemetry(relay) as telem:
        rows,resumed=r.run(relay,group,root=dst,log=lambda msg:print(key,msg,flush=True))
    if resumed:rows=[read(dst/'RAW_M2IND'/j['pass']/(j['job_id']+'.json')) for j in group]
    elapsed=time.time()-start
    failures=[]
    for a in rows:
        n=counts[a['call_id']]
        assert a['request']['chat_template_kwargs']=={'enable_thinking':True}
        assert a['request']['max_tokens']==98304-n
        for item in a['attempts']:
            if 'raw_response' in item:
                assert item['usage']['prompt_tokens']==n
                item['separated']=separated(item['raw_response'])
        if not a['valid']:failures.append(a['call_id'])
    write(dst/'TOKENS.json',r.reasoning_counts(relay,rows))
    write(dst/'DONE.json',dict(column=column,calls=len(rows),reused_after_restart=resumed,wall=max(a['completed_at'] for a in rows)-min(a['sent_at'] for a in rows),elapsed=elapsed,failed=failures,job=meta['job'],step=meta['step'],metrics=telem.summary()))
    print(key,'DONE',len(rows),'failed',len(failures),flush=True)

