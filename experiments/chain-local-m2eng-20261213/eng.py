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
old=frozen()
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
frozen_files=['eng.py','baseline.py','request_m2ind.py','service_backend_m2ind.py','post.py','parse5.py','attach.py','c3.py','m2ind.py','narr44.py','stage_chain.py']
write(R/'CONFIG.json',dict(service=cfg,job=service['job'],step=service['step'],mtp=False,pass_id='pass1',groups={'R0':16,'R1':32,'R2':48,'R3':'fastest concurrency + shared salt','R4':'R3 + C3(desc tokens),C4,C1,C2'},ordering='descending user chars, pass, job_id; alternate replicas; ties or other columns of R4 in baseline order',timer_limit_s=1800,kv_sample_s=2))
write(R/'FREEZE.json',dict(A5='8f058f12ef7026ae3513ac103abc08db6dc8c896',A6='a1cf97defe7f044fe5f1ce6396654f2371bb7f62',sha5=sha5,sha6=sha6,files={n:digest(R/n) for n in frozen_files+['CONFIG.json']},service_sha=digest(R/'serve_sep.sh'),messages_sha256={k:a['messages_sha256'] for k,a in old.items()}))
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
        salt='m2eng-'+group+'-'+('shared' if shared else p['cache_salt'])
        spec={'pass':'pass1','tid':a['tid'],'column':col,'config':group,'job_id':a['job_id'],'rows':a['rows'],'salt':salt,'messages':p['messages']}
        job=SealedJob(spec,a['input_tokens'])
        assert job.payload(a['input_tokens'])==dict(p,cache_salt=salt)
        tasks.append(job)
    assert len(set(j.spec['salt'] for j in tasks))==(1 if shared else 687)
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
    assert len(set(x['job_id'] for x in rows))==len(old)
    for a in rows:
        x=old[a['job_id']]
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
    result=dict(group=group,concurrency=concurrency,shared=shared,reorder=reorder,before=before,after=after,metrics=stats,columns=cols,calls=len(rows),valid=sum(a['valid'] for a in rows),retries=sum(a['retries'] for a in rows),empty=sum(not (a['content'] or '').strip() for a in rows),truncated=sum(a['finish_reason']=='length' for a in rows),marker_errors=abnormal,wall=wall,tps=total/wall,total=total,mean=st.mean(elapsed),median=st.median(elapsed),p95=pct(elapsed),maximum=max(elapsed),tail=max(ends)-pct(ends),start=min(starts),end=max(ends))
    write(d/'METRICS.json',result)
    results[group]=result
    print(group,'wall',wall,'preemptions',stats['preemptions'],'KV',stats['peak_kv_fraction'],'markers',len(abnormal))
    return result
def best(names):return min(names,key=lambda g:results[g]['wall'])
run('R0',16)
m=run('R1',32)['metrics']
if m['preemptions']>0 or max(m['peak_kv_fraction'])>.85:write(R/'SKIPPED.json',dict(group='R2',R1=m))
else:run('R2',48)
cc=results[best(results)]['concurrency']
run('R3',cc,True)
run('R4',cc,True,True)
top=best(results)
runner=best([g for g in results if g!='R0'])
if results[top]['wall']>.9*results['R0']['wall']:
    run('R0_repeat',16)
    t=results[runner]
    run(runner+'_repeat',t['concurrency'],t['shared'],t['reorder'])
write(R/'END.json',dict(groups=list(results),fastest=top,fastest_variant=runner))

