import sys,time,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import run_m2ind as r
from design import read, write, sha
from request_m2ind import Job, MODEL, b
root=Path(__file__).resolve().parent
assert Path.cwd()==root
plan=read(root/'FREEZE.json')
for f,h in plan.items():assert sha(root/f)==h,f
meta=b.wait_ready()
assert meta['job']=='214928' and meta['enable_thinking'] is False
relay=b.Relay()
jobs=[r.json.loads(x) for x in (root/'JOBS.jsonl').read_text().splitlines()]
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
if not (root/'SMOKES.json').exists():
    smokes=[]
    for replica,column in enumerate((3,4)):
        sysmsg=next(j['messages'][0] for j in jobs if j['column']==column)
        fragment='文档 1234 松林城\n松林城的城门漆成蓝色。' if column==3 else '松林城可能是答案，因为返回说它有蓝色城门。还要核实所在地区。'
        m=[sysmsg,dict(role='user',content='原始问题：哪座城在山谷东侧，且城门是蓝色？\n信息需求：A 城门颜色；B 位置\n当前原始片段：\n'+fragment)]
        n=prep(replica,m)
        req=Job(dict(messages=m,salt='m2a1-engineering-'+str(column)),None).payload(n)
        out=relay.request(b.ENDPOINTS[replica]+'/v1/chat/completions',req,timeout=300)
        assert off(out) and out['usage']['prompt_tokens']==n and out['choices'][0]['finish_reason']=='stop' and out['choices'][0]['message']['content']
        smokes.append(dict(column=column,request=req,response=out,closed_suffix_token_ids=ends[replica]))
    write(root/'SMOKES.json',smokes)
print('ready',meta['step'],'validated',len(budgets),'minimum output space',min(x['max_tokens'] for x in budgets),flush=True)
for column in (3,4):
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
        assert a['request']['chat_template_kwargs']=={'enable_thinking':False}
        assert a['request']['max_tokens']==98304-n
        for item in a['attempts']:
            if 'raw_response' in item:
                assert off(item['raw_response']) and item['usage']['prompt_tokens']==n
        if not a['valid']:failures.append(a['call_id'])
    write(dst/'TOKENS.json',r.reasoning_counts(relay,rows))
    write(dst/'DONE.json',dict(column=column,calls=len(rows),reused_after_restart=resumed,wall=max(a['completed_at'] for a in rows)-min(a['sent_at'] for a in rows),elapsed=elapsed,failed=failures,job=meta['job'],step=meta['step'],metrics=telem.summary()))
    print(key,'DONE',len(rows),'failed',len(failures),flush=True)

