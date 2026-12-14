from baseline import *
import statistics as st
from math import ceil
from collections import Counter
prev=R.parent/'chain-local-m2eng-20261213'
mhist=(prev/'SHA256SUMS').read_bytes()
assert hashlib.sha1(b'blob '+str(len(mhist)).encode()+b'\0'+mhist).hexdigest()=='b1fe073f0c51de3c9914b93afdb73c4dd7608a25'
prior={n:h for h,n in (line.split('  ',1) for line in mhist.decode().splitlines())}
for n in ['FREEZE.json','STRUCTURE.json','R4/ORDER.json','structure.py']+[f'R{i}/METRICS.json' for i in range(5)]:assert digest(prev/n)==prior[n]
assert digest(R/'structure.py')==prior['structure.py']
ref=read(prev/'FREEZE.json')
freeze=read(R/'FREEZE.json')
assert ref['messages_sha256']==freeze['messages_sha256']
assert ref['service_sha']==freeze['service_sha']==digest(R/'serve_sep.sh')
for n,h in freeze['files'].items():assert digest(R/n)==h
order=read(prev/'R4/ORDER.json')
def fmtrow(x):
    print(x['group'],x['concurrency'],x['wall'],x['metrics']['running_peak'],x['total'],x['tps'],x['p95'],x['tail'],x['metrics']['peak_kv_fraction'],x['metrics']['preemptions'],x['invalid'],x['truncated'],x['empty'],len(x['marker_errors']))
def verify(g):
    d=R/g
    x=read(d/'METRICS.json')
    assert x['shared'] and x['reorder'] and x['calls']==x['pre_hashes_matched']==x['post_hashes_matched']==len(order)==687
    assert read(d/'ORDER.json')==order and len(set(order))==687
    assert all(z['num_requests_running']==z['num_requests_waiting']==0 for z in x['before']+x['after'])
    samples=read(d/'SAMPLES.json')
    met=x['metrics']
    assert len(samples)==met['telemetry_samples']
    for i in range(2):
        series=[p['replicas'][i] for p in samples]
        run=[y['num_requests_running'] for y in series]
        kv=[y['kv_cache_usage_perc'] for y in series]
        assert max(run)==met['running_peak'][i] and st.mean(run)==met['running_mean'][i]
        assert max(kv)==met['peak_kv_fraction'][i] and abs(st.mean(kv)-met['mean_kv_fraction'][i])<1e-8
    for f in ['prefix_cache_hits_total','prefix_cache_queries_total','num_preemptions_total']:
        assert [int(b[f]-a[f]) for a,b in zip(x['before'],x['after'])]==met[f]
    elapsed=[];starts=[];ends=[];out=0;call_counts=Counter()
    for i,job in enumerate(order):
        a=read(d/'RAW_M2IND'/(job+'.json'))
        assert a['call_id']==job and a['replica']==i%2
        q=a['request']
        assert ref['messages_sha256'][a['job_id']]==mh(q['messages'])==a['messages_sha256']
        assert q['cache_salt']=='m2eng2-'+g+'-shared'
        assert q['max_tokens']==98304-a['input_tokens'] and q['top_p']==.95 and q['temperature']==.6
        assert q['chat_template_kwargs']=={'enable_thinking':a['stage'] in ('c3','c4')}
        assert q.get('thinking_token_budget')=={'c3':4096,'c4':1024}.get(a['stage'])
        call_counts[a['stage']]+=1
        starts.append(a['sent_at']); ends.append(a['completed_at']);elapsed.append(a['elapsed'])
        out+=a['usage'].get('completion_tokens',0)
    assert call_counts==dict(c1=173,c2=173,c3=173,c4=168)
    p=ceil(.95*len(ends))-1
    assert x['wall']==max(ends)-min(starts) and x['tail']==max(ends)-sorted(ends)[p]
    assert x['total']==out and x['tps']==out/x['wall'] and x['p95']==sorted(elapsed)[p]
    assert x['mean']==st.mean(elapsed) and x['median']==st.median(elapsed) and x['maximum']==max(elapsed)
    fmtrow(x)
    return x
if __name__=='__main__':
    end=read(R/'END.json')
    gs=end['groups']
    assert list(read(R/'CONFIG.json')['groups'])==gs+end['not_run']
    tests=[verify(g) for g in gs]
    for i,x in enumerate(tests):
        assert x['concurrency']==[48,96,128,192,256][i]
        if i:assert tests[i-1]['end']<x['start']
        stopped=x['metrics']['preemptions']>0 or max(x['metrics']['peak_kv_fraction'])>.90 or (i>0 and x['wall']>tests[i-1]['wall']) or x['invalid'] or x['empty'] or x['truncated']
        assert bool(stopped)==(i==len(tests)-1 and bool(end['stop']))
    eligible=[x for x in tests if not (x['invalid'] or x['empty'] or x['truncated'])]
    assert end['fastest']==(min(eligible,key=lambda x:x['wall'])['group'] if eligible else None)
    print('PASS R4 manifest, schedule, idle, raw hashes, metrics and stop rules')

