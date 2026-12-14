from baseline import *
import service_backend_m2ind as b
from request_m2ind import generate,Job,Telemetry,tokenize
from concurrent.futures import ThreadPoolExecutor,as_completed
from time import time,sleep,monotonic
import signal,os,math,statistics as st
from importlib.metadata import version

extra=['prefix_cache_hits_total','prefix_cache_queries_total','num_preemptions_total']
b.METRICS+=tuple(extra)
service=b.wait_ready()
assert service['job']=='214928'
relay=b.Relay()
cfg=read(A6/'CONFIG.json')
assert digest(A6/'CONFIG.json')==manifest(A6,sha6)['CONFIG.json']
assert digest(R/'serve_sep.sh')==digest(A6/'serve_sep.sh')
assert version('vllm')==cfg['vllm']=='0.19.1'
for i in range(2):
    folder=R/f'runtime/replica-{i}'
    assert 'ReasoningConfig(' in (folder/'server.log').read_text(errors='ignore')
    assert 'speculative-config' not in (folder/'launch.txt').read_text()
    assert relay.request(b.ENDPOINTS[i]+'/tokenize',dict(model=cfg['model'],prompt='</think>\n\n',add_special_tokens=False))['tokens']==[248069,271]
    assert all(k in b.metrics(relay)[i] for k in extra)
prev=R.parent/'chain-local-m2eng-20261213'
basehash='b7eca63f037990e7488fd2bfc33bcbd33f56a8e5aab028b2b2b0b0bbb0524ce7'
assert digest(prev/'FREEZE.json')==basehash
fixed=read(prev/'FREEZE.json')
assert digest(R/'serve_sep.sh')==fixed['service_sha']
for n,h in fixed['files'].items():
    if n not in ('eng.py','CONFIG.json'):assert digest(R/n)==h
for i in range(2):
    folder=R/f'runtime/replica-{i}'
    oldfolder=prev/f'runtime/replica-{i}'
    import re
    def argv(path):return re.sub(r'--port \d+','--port _',(path/'launch.txt').read_text()).strip()
    assert argv(folder)==argv(oldfolder)
    assert 'max_num_batched_tokens=8192' in (folder/'server.log').read_text(errors='ignore')
old=frozen()
assert {k:a['messages_sha256'] for k,a in old.items()}==fixed['messages_sha256']
prev_order=read(prev/'R4/ORDER.json')
basefiles={n:h for h,n in (line.split('  ',1) for line in (prev/'SHA256SUMS').read_text().splitlines())}
for n in ['R4/ORDER.json','structure.py','R4/METRICS.json','STRUCTURE.json']:assert digest(prev/n)==basefiles[n]
assert digest(R/'structure.py')==basefiles['structure.py']
ccs={'E0':48,'E1':96,'E2':128,'E3':192,'E4':256}

def original_sort(a):return (-len(a['request']['messages'][1]['content']),a['pass_id'],a['job_id'])
def schedule(a):
    c=int(a['job_id'][-1])
    return ([3,4,1,2].index(c),-a['input_tokens'] if c==3 else 0,original_sort(a))
def check(pair):
    i,a=pair
    p=a['request']
    assert tokenize(relay,i%2,p['messages'],p['chat_template_kwargs']['enable_thinking'])==a['input_tokens']
with ThreadPoolExecutor(12) as ex:list(ex.map(check,enumerate(old.values())))
print('687/687 verified',flush=True)
frozen_files=['eng2.py','baseline.py','request_m2ind.py','service_backend_m2ind.py','post.py','parse5.py','attach.py','c3.py','m2ind.py','narr44.py','stage_chain.py']
config=dict(service=dict(cfg,concurrency='see groups, per replica',salt='m2eng2-{group}-shared',enable_thinking={'C1':False,'C2':False,'C3':True,'C4':True},mtp_pre=None,max_num_seqs=1024,max_num_batched_tokens=8192),job=service['job'],step=service['step'],mtp=False,pass_id='pass1',groups=ccs,ordering='R4 order identical, C3 desc input tokens then C4 C1 C2, alternating replicas',timer_limit_s=1800,kv_sample_s=2,stop_if=['preemptions>0','max KV > 90%','slower than previous','invalid, truncated or empty'],budgets={'C3':4096,'C4':1024},scheduler_values='A800, v0.19.1 OPENAI_API_SERVER defaults in engine/arg_utils.py, token limit also checked in both server logs, unchanged from R4')
write(R/'CONFIG.json',config)
write(R/'FREEZE.json',dict(R4_freeze=basehash,R4_order=digest(prev/'R4/ORDER.json'),structure_sha=digest(R/'structure.py'),A5='8f058f12ef7026ae3513ac103abc08db6dc8c896',A6='a1cf97defe7f044fe5f1ce6396654f2371bb7f62',sha5=sha5,sha6=sha6,files={n:digest(R/n) for n in frozen_files+['CONFIG.json']},service_sha=digest(R/'serve_sep.sh'),messages_sha256={k:a['messages_sha256'] for k,a in old.items()}))
def idle():
    while True:
        snaps=b.metrics(relay)
        if all(s['num_requests_running']==s['num_requests_waiting']==0 for s in snaps):return snaps
        sleep(2)
class SealedJob(Job):
    def payload(self,n):
        a=old[self.spec['job_id']]
        x=dict(a['request'],cache_salt=self.spec['salt'])
        assert n==a['input_tokens'] and mh(x['messages'])==a['messages_sha256']
        return x
def limit(s,frame):
    write(R/'HALT.json',dict(reason='group >1800s',group=current,at=time()))
    os._exit(124)
signal.signal(signal.SIGALRM,limit)
results={}
def run(group,concurrency,shared=False,reorder=False):
    global current
    current=group
    d=R/group
    d.mkdir()
    tasks=[]
    for a in sorted(old.values(),key=schedule if reorder else original_sort):
        p=a['request']; col=int(a['job_id'][-1])
        salt='m2eng2-'+group+'-'+('shared' if shared else p['cache_salt'])
        spec={'pass':'pass1','tid':a['tid'],'column':col,'config':group,'job_id':a['job_id'],'rows':a['rows'],'salt':salt,'messages':p['messages']}
        job=SealedJob(spec,a['input_tokens'])
        assert job.payload(a['input_tokens'])==dict(p,cache_salt=salt)
        tasks.append(job)
    assert len(set(j.spec['salt'] for j in tasks))==(1 if shared else 687)
    assert [j.id for j in tasks]==prev_order
    write(d/'ORDER.json',[j.id for j in tasks])
    before=idle()
    print(group,concurrency,'start',time())
    rows=[]
    with Telemetry(relay) as tel:
        with ThreadPoolExecutor(concurrency) as left,ThreadPoolExecutor(concurrency) as right:
            signal.setitimer(signal.ITIMER_REAL,1800)
            fs=[(left,right)[i%2].submit(generate,relay,i%2,j,d) for i,j in enumerate(tasks)]
            for f in as_completed(fs):
                rows.append(f.result())
                if len(rows)%50==0 or len(rows)==687:print(group,len(rows),time())
            signal.setitimer(signal.ITIMER_REAL,0)
    after=idle()
    # Allow asynchronous vLLM statistics to settle before the next salt.
    for i in range(12):
        sleep(1)
        after=idle()
        if all(x['request_success_total']-y['request_success_total']==sum(a['valid'] and a['replica']==r for a in rows) for r,(x,y) in enumerate(zip(after,before))):break
    write(d/'SAMPLES.json',tel.snapshots)
    stats=tel.summary()
    for k in extra+['request_success_total','generation_tokens_total']:
        stats[k]=[int(y[k]-x[k]) for x,y in zip(before,after)]
    stats['cache_ratio']=sum(stats[extra[0]])/max(1,sum(stats[extra[1]]))
    stats['preemptions']=sum(stats[extra[2]])
    running=[[s['replicas'][i]['num_requests_running'] for s in tel.snapshots] for i in range(2)]
    stats['running_peak']=[int(max(v)) for v in running]
    stats['running_mean']=[st.mean(v) for v in running]
    stats['running_sum_peak']=int(max(a+b for a,b in zip(*running)))
    assert len(set(x['job_id'] for x in rows))==len(old)
    for a in rows:
        raw=read(d/'RAW_M2IND'/(a['call_id']+'.json'))
        x=old[a['job_id']]
        assert raw['request']==dict(x['request'],cache_salt='m2eng2-'+group+'-shared')
        assert mh(raw['request']['messages'])==raw['messages_sha256']==x['messages_sha256']
        assert a['messages_sha256']==x['messages_sha256'] and a['request']==dict(x['request'],cache_salt=a['cache_salt'])
    def pct(t):return sorted(t)[math.ceil(.95*len(t))-1]
    starts=[a['sent_at'] for a in rows]
    ends=[a['completed_at'] for a in rows]
    elapsed=[a['elapsed'] for a in rows]
    wall=max(ends)-min(starts)
    assert wall<=1800
    total=sum(a['usage'].get('completion_tokens',0) for a in rows)
    cols={}
    for i in range(1,5):
        sub=[a for a in rows if a['stage']==f'c{i}']
        cols[f'C{i}']=dict(count=len(sub),mean_s=st.mean(a['elapsed'] for a in sub),completion=sum(a['usage'].get('completion_tokens',0) for a in sub))
    abnormal=[]
    for a in rows:
        if a['stage'] in ('c3','c4'):
            ids=a.get('raw_response',{}).get('choices',[{}])[0].get('token_ids') or []
            bgt=a['request']['thinking_token_budget']
            if ids.count(248069)!=1 or ids.index(248069)>bgt or '</think>' in (a['content'] or '') or '<think>' in (a['content'] or ''):
                abnormal.append(a['call_id'])
    result=dict(group=group,post_hashes_matched=len(rows),pre_hashes_matched=len(tasks),invalid=687-sum(a["valid"] for a in rows),concurrency=concurrency,shared=shared,reorder=reorder,before=before,after=after,metrics=stats,columns=cols,calls=len(rows),valid=sum(a['valid'] for a in rows),retries=sum(a['retries'] for a in rows),empty=sum(not (a['content'] or '').strip() for a in rows),truncated=sum(a['finish_reason']=='length' for a in rows),marker_errors=abnormal,wall=wall,tps=total/wall,total=total,mean=st.mean(elapsed),median=st.median(elapsed),p95=pct(elapsed),maximum=max(elapsed),tail=max(ends)-pct(ends),start=min(starts),end=max(ends))
    write(d/'METRICS.json',result)
    results[group]=result
    print(group,'wall',wall,'preemptions',stats['preemptions'],'KV',stats['peak_kv_fraction'],'markers',len(abnormal))
    return result
def best(names):return min(names,key=lambda g:results[g]['wall'])
previous=None
stop=[]
for g,cc in ccs.items():
    x=run(g,cc,True,True)
    m=x['metrics']
    if m['preemptions']>0:stop.append('preemption')
    if max(m['peak_kv_fraction'])>.90:stop.append('kv')
    if previous is not None and x['wall']>previous['wall']:stop.append('wall')
    if x['invalid'] or x['empty'] or x['truncated']:stop.append('invalid/empty/truncated')
    if stop:break
    previous=x
ok=[g for g,x in results.items() if not (x['invalid'] or x['truncated'] or x['empty'])]
write(R/'END.json',dict(groups=list(results),fastest=best(ok) if ok else None,stop=stop,not_run=[g for g in ccs if g not in results]))
print('END',list(results),stop)

