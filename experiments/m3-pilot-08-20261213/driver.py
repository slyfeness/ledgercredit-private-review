from pathlib import Path
import time,sys,os,json,hashlib,re
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import service_backend_m2ind as b
from service_backend_m2ind import read,write,digest
R=Path(__file__).resolve().parent
inputs=read(R/'LOCATIONS.json')
seal=read(R/'SEAL.json')
for path,value in {**seal['files'],**seal['ops']}.items():assert digest(R/path)==value
assert len(inputs)==9 and not (R/'RAW').exists()
assert version('vllm')=='0.19.1'
svc=b.wait_ready()
assert svc['job']=='214928' and svc['tp']==2
ready=time.time()
cfg=read(R/'CONFIG.json')
import shlex
for i in range(2):
    args=shlex.split((R/f'runtime/replica-{i}/launch.txt').read_text())
    assert args[args.index('--tensor-parallel-size'):]==cfg['launch'][i]
relay=b.Relay()
for i,url in enumerate(b.ENDPOINTS):
    folder=R/f'runtime/replica-{i}'
    assert 'ReasoningConfig(' in (folder/'server.log').read_text(errors='ignore')
    assert 'speculative-config' not in (folder/'launch.txt').read_text()
    assert relay.request(url+'/tokenize',dict(model='Qwen3.8-27B',prompt='</think>\n\n',add_special_tokens=False))['tokens']==[248069,271]
def tokenize(url,**kw):
    return relay.request(url+'/tokenize',dict(model='Qwen3.8-27B',**kw),timeout=120)
def build(i,k,g):
    msgs=[dict(role='system',content=(R/'PROMPT_M3.md').read_text()),dict(role='user',content=(R/'INPUTS'/(k+'.md')).read_text())]
    assert [hashlib.sha256(m['content'].encode()).hexdigest() for m in msgs]==[cfg['prompts'][g],inputs[k]['input_sha']]
    q=dict(messages=msgs,chat_template_kwargs={'enable_thinking':True})
    t=tokenize(b.ENDPOINTS[i],**q,add_generation_prompt=True)
    assert t['tokens'][-2:]==[248068,198] and 98304-t['count']>8192
    return dict(model='Qwen3.8-27B',**q,temperature=.6,top_p=.95,max_tokens=98304-t['count'],return_token_ids=True,cache_salt='m3-pilot-01-'+k)

def fingerprint(q):return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
work={}
for g in ['08']:
    work[g]=[(i,k,build(i,k,g)) for k in sorted(inputs,key=lambda k:-inputs[k]['steps']) for i in [cfg['requests'][k]['replica']]]
    for i,k,q in work[g]:
        assert 'thinking_token_budget' not in q and fingerprint(q)==cfg['expected_requests'][k]
        assert cfg['requests'][k]==dict(replica=i,fixed={n:v for n,v in q.items() if n not in ['messages','max_tokens']})
write(R/'REQUEST_SEAL.json',dict(at=time.time(),sha256={g:{k:fingerprint(q) for i,k,q in jobs} for g,jobs in work.items()}))
for p in ['RAW','OUTPUTS']:(R/p).mkdir()
def one(job):
    rep,k,q=job
    u=b.ENDPOINTS[rep]
    now=time.time()
    try:
        raw=relay.request(u+'/v1/chat/completions',q,timeout=None)
    except Exception as ex:
        write(R/'RAW'/(k+'.json'),dict(request=q,exception=type(ex).__name__,start=now,end=time.time()))
        raise
    end=time.time()
    rec=dict(request=q,raw_response=raw,start=now,end=end,elapsed_s=end-now,replica=rep)
    write(R/'RAW'/(k+'.json'),rec)
    m=raw['choices'][0]['message']
    (R/'OUTPUTS'/(k+'.md')).write_text(m.get('content') or '')
    print('finished',g,k,end-now,flush=True)
    return rec
cost=dict(model=q['model'],vllm=version('vllm'),step=svc['step'],allocation=svc['job'],mtp=False,tp=[2,2],budget_field_omitted=True,service_start_to_ready_s=ready-float(os.environ['START_TS']),arms={},notes='Input and total via server usage. Reasoning and content separately tokenized. Completion ids record original boundaries. No thinking-token budget.')
for g,jobs in work.items():
    assert all(s['num_requests_running']==s['num_requests_waiting']==0 for s in b.metrics(relay))
    print('start',g,flush=True)
    with ThreadPoolExecutor(3) as left, ThreadPoolExecutor(3) as right:
        fut=[(left,right)[job[0]].submit(one,job) for job in jobs]
        result=[f.result() for f in fut]
    stats={}
    for (rep,k,q),a in zip(jobs,result):
        o=a['raw_response'];ch=o['choices'][0]
        m=ch['message'];body=m.get('content') or '';thought=m.get('reasoning') or m.get('reasoning_content') or ''
        ids=ch['token_ids']
        pos=[j for j,x in enumerate(ids) if x==248069]
        def n(t):return tokenize(b.ENDPOINTS[rep],prompt=t,add_special_tokens=False)['count'] if t else 0
        assert o['usage']['prompt_tokens']==98304-q['max_tokens']
        stats[k]=dict(input=o['usage']['prompt_tokens'],reasoning=n(thought),content=n(body),completion=o['usage']['completion_tokens'],elapsed_s=a['elapsed_s'],finish=ch['finish_reason'],truncated=ch['finish_reason']=='length',empty=not body.strip(),markers=pos,end_marker_offset=pos[0] if pos else None, autonomous_end=bool(len(pos)==1 and not re.search('</?think>',body)), stop_reason=ch.get('stop_reason'),context_limit=(o['usage']['prompt_tokens']+o['usage']['completion_tokens']>=98304), body_truncated=(ch['finish_reason']=='length' and bool(body.strip())),body_missing=not body.strip(), marker_anomaly=len(pos)!=1 or bool(re.search('</?think>',body)),reasoning_chars=len(thought))
    start=min(a['start'] for a in result)
    end=max(a['end'] for a in result)
    cost['arms'][g]=dict(requests=stats,judge_wall_s=end-start,start=start,end=end,judge_calls=len(stats))
    write(R/'RUNNING_COST.json',cost)
    print('finished arm',g,end-start,flush=True)
cost.update(judge_wall_s=end-cost['arms']['08']['start'],prepare_online_s=cost['arms']['08']['start']-ready,judge_calls=9,retries=0)
write(R/'COST.json',cost)
print('DONE',cost['judge_wall_s'])

