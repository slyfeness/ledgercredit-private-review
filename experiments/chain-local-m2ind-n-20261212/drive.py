from pathlib import Path
import sys,os,json,time,hashlib,re
from concurrent.futures import ThreadPoolExecutor
d=Path.cwd()
sys.path.insert(0,str(d))
import run_m2ind as R, m2ind as M
from request_m2ind import Job,MODEL,b
arm=d.name
b.root=d.parent/'runtime'
cfg=b.read(d/'CONFIG.json')
for f,h in cfg['files'].items():assert b.digest(d/f)==h,f
ready=b.wait_ready()
assert ready['enable_thinking'] is False and ready['job']=='214928'
relay=b.Relay()
ids=['pass1','pass2']
if arm=='A':
    jobs=R.load_jobs()
else:
    jobs=[json.loads(s) for s in (d/'JOBS.jsonl').read_text().splitlines()]
    jobs.sort(key=lambda s:(-len(s['messages'][1]['content']),s['pass'],s['job_id']))
    assert len(jobs)==40
assert len({s['salt'] for s in jobs})==len(jobs)
suffix='<|im_start|>assistant\n<think>\n\n</think>\n\n'
def token(i,**kw):
    return relay.request(b.ENDPOINTS[i]+'/tokenize',dict(model=MODEL,**kw),timeout=120)
def check(x):
    i,j=x
    info=token(i%2,messages=j['messages'],add_generation_prompt=True,chat_template_kwargs={'enable_thinking':False})
    assert info['tokens'][-len(endids):]==endids and 0<info['count']<98304,(i,info['count'],info['tokens'][-10:],endids)
    return dict(job=j['job_id'],pass_id=j['pass'],input_tokens=info['count'],output_space=98304-info['count'],closed=True)
def noreason(obj):
    m=obj['choices'][0]['message']
    return not m.get('reasoning_content') and not m.get('reasoning') and not re.search(r'</?think>',m.get('content') or '') and not (obj['usage'].get('completion_tokens_details') or {}).get('reasoning_tokens')
if sys.argv[1]=='smoke':
    i='AB'.index(arm)
    endids=token(i,prompt=suffix,add_special_tokens=False)['tokens']
    print('suffix',endids)
    # Test the longest formal input and the complete job list without generating.
    with ThreadPoolExecutor(max_workers=12) as p:limits=list(p.map(check,enumerate(jobs)))
    print(len(limits),'template checks',min(x['output_space'] for x in limits))
    b.write(d/'BUDGETS.json',limits)
    head='## 原始问题\n\n哪一座虚构城的城门是蓝色？\n\n## 冻结的信息需求清单\n\nN1 蓝色城门\n\n'
    thought='不清楚哪座城，先检索蓝色城门。'
    if not i:msg=head+'## 当前任务对应的原始片段\n\n位置：第 1 个 Stage 调用前的思考（T0）\n\n'+thought+'\n\n'+M.ASK[1]
    else:msg=head+'## 完整原始轨迹\n\n## T0\n\n'+thought+'\n\n## Q1\n\n工具调用 1：蓝色城门\n\n## O1\n\n### 文档 1 城门\n青山城的城门为蓝色。\n\n## T1\n\n据此可以确定是青山城。\n\n## Final\n\n青山城'
    spec=dict(salt='engineering-only-'+arm,messages=[dict(role='system',content=M.load_systems()[1] if not i else (d/'PROMPT_M2FULL_N.md').read_text()),dict(role='user',content=msg)])
    enc=token(i,messages=spec['messages'],add_generation_prompt=True,chat_template_kwargs={'enable_thinking':False})
    assert enc['tokens'][-len(endids):]==endids
    payload=Job(spec,None).payload(enc['count'])
    res=relay.request(b.ENDPOINTS[i]+'/v1/chat/completions',payload,timeout=600)
    out=res['choices'][0]
    ok=(noreason(res) and out['finish_reason']=='stop' and bool(out['message']['content'].strip()) and res['usage']['prompt_tokens']==enc['count'] and thought in msg)
    b.write(d/'SMOKE.json',dict(ok=ok,request=payload,response=res,closed_suffix=suffix,tokenized_suffix=endids,replica=i,checked=len(limits),template_sha256=b.digest(Path('chat_template.jinja'))))
    print('smoke',ok,res['usage'],out['finish_reason'])
    assert ok
else:
    for a in 'AB':assert b.read(d.parent/a/'SMOKE.json')['ok']
    t=time.time()
    with R.Telemetry(relay) as stats:
        rows,resumed=R.run(relay,jobs)
    end=time.time()
    if resumed:rows=[b.read(d/'RAW_M2IND'/s['pass']/(s['job_id']+'.json')) for s in jobs]
    counts=R.reasoning_counts(relay,rows)
    b.write(d/'REASONING_TOKENS.json',counts)
    assert len(rows)==len(jobs)
    b.write(d/'DONE.json',dict(job=ready['job'],step=ready['step'],arm=arm,start=R.utc(t),end=R.utc(end),elapsed=end-t,wall=max(x['completed_at'] for x in rows)-min(x['sent_at'] for x in rows),resumed=resumed,calls=len(rows),attempts=len(counts),valid=sum(x['valid'] for x in rows),unexpected_thinking=sum(not noreason(a['raw_response']) for x in rows for a in x['attempts'] if 'raw_response' in a),metrics=stats.summary()))
    print('completed',arm,end-t, len(counts))

