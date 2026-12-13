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
assert meta['job']=='214928' and meta['enable_thinking'] is False
relay=b.Relay()
jobs=[r.json.loads(x) for x in (root/'Low/JOBS.jsonl').read_text().splitlines()]
assert len(jobs)==346 and all(j['column']==3 and j['messages'][0]==dict(role='system',content=(root/'PROMPT_A2_C3.md').read_text()) for j in jobs)
suffix='<|im_start|>assistant\n<think>\n\n</think>\n\n'
def tokens(rep,**kw):
    return relay.request(b.ENDPOINTS[rep]+'/tokenize',dict(model=MODEL,**kw),timeout=120)
def prep(rep,msg):
    out=tokens(rep,messages=msg,chat_template_kwargs={'enable_thinking':False},add_generation_prompt=True)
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
def off(obj):
    m=obj['choices'][0]['message']
    detail=obj['usage'].get('completion_tokens_details') or {}
    return not any((m.get('reasoning_content'),m.get('reasoning'),detail.get('reasoning_tokens'),re.search(r'</?think>',m.get('content') or '')))
print('ready',meta['step'],'validated',len(budgets),'minimum output space',min(x['max_tokens'] for x in budgets),flush=True)
assert budgets==read(root/'BASE_BUDGETS.json')
for key,temp in [('Low',.2),('Greedy',0.)]:
    column=3
    jobs=[r.json.loads(x) for x in (root/key/'JOBS.jsonl').read_text().splitlines()]
    dst=root/key/'C3'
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
        assert a['request']['chat_template_kwargs']=={'enable_thinking':False}
        assert a['request']['temperature']==temp and a['request']['top_p']==.95
        assert a['request']['max_tokens']==98304-n
        for item in a['attempts']:
            if 'raw_response' in item:
                assert off(item['raw_response']) and item['usage']['prompt_tokens']==n
        if not a['valid']:failures.append(a['call_id'])
    write(dst/'TOKENS.json',r.reasoning_counts(relay,rows))
    write(dst/'DONE.json',dict(column=column,calls=len(rows),reused_after_restart=resumed,wall=max(a['completed_at'] for a in rows)-min(a['sent_at'] for a in rows),elapsed=elapsed,failed=failures,job=meta['job'],step=meta['step'],metrics=telem.summary()))
    print(key,'DONE',len(rows),'failed',len(failures),flush=True)

