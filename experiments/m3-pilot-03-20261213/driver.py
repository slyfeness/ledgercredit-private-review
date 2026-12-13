from pathlib import Path
import time,sys,os,json,hashlib,re
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import service_backend_m2ind as b
from service_backend_m2ind import read,write,digest
R=Path(__file__).resolve().parent
h=read(R/'INPUT_HASHES.json')
inputs=h['files']
def seal():
    assert len(inputs)==20 and sum(x['steps'] for x in inputs.values())==173
    assert digest(R/'PROMPT_M3.md')==h['prompt_sha256']
    for k,x in inputs.items():
        path=R/'INPUTS'/(k+'.md')
        assert digest(path)==x['input_sha']
        a=path.read_text()
        assert a.count('| S')>=x['steps'] and x['stop'] in a
        assert not any(n in a for n in ['完整预算','证据与认知账本','信息边界与回查提示','P-ret','P-use','标准答案'])
    return {str(p.relative_to(R)):digest(p) for p in [R/'PROMPT_M3.md',R/'INPUT_HASHES.json',*sorted((R/'REFERENCE').glob('*')),R/'INPUT_AUDIT.md',R/'driver.py',R/'pre.py',R/'RUN_CODEX.md',R/'CONFIG.json',R/'service_backend_m2ind.py',*sorted((R/'INPUTS').glob('*.md'))]}
if sys.argv[1]=='seal':
    assert not (R/'SEAL.json').exists()
    write(R/'SEAL.json',dict(frozen_utc=time.strftime('%FT%TZ',time.gmtime()),at=time.time(),files=seal()))
    print('sealed',len(inputs),h['prompt_sha256'])
    quit()
assert read(R/'SEAL.json')['files']==seal()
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
def build(i,k):
    msgs=[dict(role='system',content=(R/'PROMPT_M3.md').read_text()),dict(role='user',content=(R/'INPUTS'/(k+'.md')).read_text())]
    assert [hashlib.sha256(m['content'].encode()).hexdigest() for m in msgs]==[h['prompt_sha256'],inputs[k]['input_sha']]
    q=dict(messages=msgs,chat_template_kwargs={'enable_thinking':True})
    t=tokenize(b.ENDPOINTS[i],**q,add_generation_prompt=True)
    assert t['tokens'][-2:]==[248068,198] and 98304-t['count']>8192
    return dict(model='Qwen3.8-27B',**q,temperature=.6,top_p=.95,thinking_token_budget=8192,max_tokens=98304-t['count'],return_token_ids=True,cache_salt='m3-pilot-01-'+k)
jobs=[(i,k,build(i,k)) for k in sorted(inputs,key=lambda k:-inputs[k]['steps']) for i in [cfg['requests'][k]['replica']]]
def fingerprint(q):return hashlib.sha256(json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
for i,k,q in jobs:
    assert cfg['requests'][k]==dict(replica=i,fixed={n:v for n,v in q.items() if n not in ['messages','max_tokens']})
write(R/'REQUEST_SEAL.json',dict(at=time.time(),sha256={k:fingerprint(q) for i,k,q in jobs}))
assert all(s['num_requests_running']==s['num_requests_waiting']==0 for s in b.metrics(relay))
for p in ['RAW','OUTPUTS']:(R/p).mkdir()
def one(job):
    rep,k,q=job
    u=b.ENDPOINTS[rep]
    now=time.time()
    try:
        raw=relay.request(u+'/v1/chat/completions',q,timeout=1800)
    except Exception as ex:
        write(R/'RAW'/(k+'.json'),dict(request=q,exception=type(ex).__name__,start=now,end=time.time()))
        raise
    end=time.time()
    rec=dict(request=q,raw_response=raw,start=now,end=end,elapsed_s=end-now,replica=rep)
    write(R/'RAW'/(k+'.json'),rec)
    m=raw['choices'][0]['message']
    (R/'OUTPUTS'/(k+'.md')).write_text(m.get('content') or '')
    print('finished',k,end-now,flush=True)
    return rec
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
    stats[k]=dict(input=o['usage']['prompt_tokens'],reasoning=n(thought),content=n(body),completion=o['usage']['completion_tokens'],elapsed_s=a['elapsed_s'],finish=ch['finish_reason'],truncated=ch['finish_reason']=='length',empty=not body.strip(),markers=pos,boundary_estimate=bool(pos and 8191<=pos[0]<=8192),marker_anomaly=len(pos)!=1 or pos[0]>8192 or bool(re.search('</?think>',body)),reasoning_chars=len(thought))
start=min(a['start'] for a in result)
end=max(a['end'] for a in result)
write(R/'COST.json',dict(model=q['model'],vllm=version('vllm'),step=svc['step'],allocation=svc['job'],mtp=False,tp=[2,2],thinking_token_budget=8192,service_start_to_ready_s=ready-float(os.environ['START_TS']),prepare_online_s=start-ready,judge_wall_s=end-start,requests=stats,judge_calls=len(stats),start=start,end=end,notes='Input and total via server usage. Reasoning and content separately tokenized. Boundary inferred from first end marker offset and native template newline.'))
print('DONE',end-start)

