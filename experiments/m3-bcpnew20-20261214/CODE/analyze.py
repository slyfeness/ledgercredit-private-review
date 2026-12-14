from build import *
from statistics import median
from parse import parse,scope,TYPES
waves={'train17':primary,'extra3':extra}
metrics=P('METRICS')
def check():
    assert recheck()==read('SPLIT_AUDIT.json')
    seal=read('MESSAGE_SEAL.json')
    assert seal=={k:audit(k) for k in logs}
    attempts={};tele={};proof={}
    seen=set();last=0
    for w,keys in waves.items():
        m=metrics/w
        c=read(m/'COST.json')
        ts=read(m/'TELEMETRY.json')
        assert c['mode']=='mtp' and c['start']>last
        last=c['end']
        first=[];final=[];balance=Counter()
        assert all(z['num_requests_running']==z['num_requests_waiting']==0 for z in ts['before']+ts['after'])
        assert len(c['attempts'])==c['judge_calls']
        for g in groups:
            pre=read(metrics/g/'PRE.json')
            post=read(m/g/'POST.json')
            assert {k:pre[k] for k in keys}==post
            for k in keys:
                q=read(P('REQUESTS',g,k+'.json'))
                z=post[k]
                assert z==dict(request=sig(q),messages=sig(q['messages']),tokens=98304-q['max_tokens'],replica=route(k,g))
                assert q==payload(k,g,z['tokens']) and sig(q['messages'])==seal[k]['messages'][g]
                assert q['messages'][1]['content'].encode()==P('INPUTS',k+'.md').read_bytes()
                assert q['messages'][0]['content']==system(g)
                balance[z['replica']]+=1
                a=[x for x in c['attempts'] if x['key']==k and x['group']==g]
                assert len(a) in (1,2)
                assert (len(a)==2)==bool(a[0]['issues'] and not a[0]['truncated'] and not a[0]['context_limit'])
                for j,x in enumerate(a,1):
                    base=P('RAW') if j==len(a) else P('RAW/RETRIED')
                    r=read(base/g/(k+'.json'))
                    assert r['request']==q and r['replica']==x['replica']==z['replica']
                    assert j==x['attempt']==r['attempt'] and x['elapsed_s']==r['end']-r['start']<=2700
                    if j==1:first.append(r['start'])
                    final.append(r['end'])
                    o=r['raw_response']; ch=o['choices'][0]
                    assert o['id']==x['response_id'] and o['id'] not in seen
                    seen.add(o['id'])
                    assert o['usage']['prompt_tokens']==z['tokens']==x['input']
                    assert o['usage']['completion_tokens']==len(ch['token_ids'])==x['completion']
                    body=ch['message'].get('content') or ''
                    assert x['empty']==(not body.strip()) and x['truncated']==(ch['finish_reason']=='length')
                    assert x['marker_anomaly']==bool(ch['token_ids'].count(248069)!=1 or re.search('</?think>',body))
                    if j==len(a):assert P('OUTPUTS',g,k+'.md').read_bytes()==body.encode()
                proof.setdefault(g,{})[k]=dict(**z,attempts=len(a),pre_post_verified=True)
                if g.endswith('-2'):
                    other=read(P('REQUESTS',g[:-1]+'1',k+'.json'))
                    assert q['cache_salt']!=other['cache_salt'] and q==dict(other,cache_salt=q['cache_salt'])
        assert min(first)==c['start'] and max(final)==c['end'] and balance=={0:2*len(keys),1:2*len(keys)}
        assert len(final)==c['judge_calls']
        def delta(name):return sum(b.get(name,0)-a.get(name,0) for a,b in zip(ts['before'],ts['after']))
        assert delta('request_success_total')==len(final)
        sample=[s['rows'] for s in ts['samples'] if 'rows' in s]
        tele[w]=dict(begin=c['start'],end=c['end'],elapsed=c['judge_wall_s'],send_span=max(first)-min(first),
            replica_counts=dict(balance),samples=len(sample),sample_errors=len(ts['samples'])-len(sample),
            accepted=int(delta('spec_decode_num_accepted_tokens_total')),draft=int(delta('spec_decode_num_draft_tokens_total')),
            peaks=[max(x[i]['kv_cache_usage_perc'] for x in sample) for i in range(2)],
            running=[max(x[i]['num_requests_running'] for x in sample) for i in range(2)],
            preempt=int(delta('num_preemptions_total')))
        attempts[w]=c['attempts']
    assert len(seen)==sum(map(len,attempts.values()))
    save('REQUEST_AUDIT.json',dict(verified=True,requests=80,responses=len(seen),records=proof))
    s=read('SERVICE_mtp.json');idle=read('runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['allocation']==s['allocation']=='214928' and s['step']==idle['step']
    assert idle['model_stopped'] and idle['four_idle'] and idle['exit_code']==0
    assert s['driver']==sha(P('driver.py').read_bytes()) and s['message_seal']==sha(P('MESSAGE_SEAL.json').read_bytes())
    assert s['mtp'] and s['launcher']==json.loads(verified('CONFIG.json'))['launcher']
    save('CONFIG.json',dict(**s,system_files_sha256=hashes,cache_salts=salts,system_sha256={g:sha(system(g).encode()) for g in groups},
        waves=waves,authorized_exception_only=extra,per_wave_concurrency_per_replica=[34,6],gpu_idle_mib=[int(v[-1]) for v in idle['hardware']],
        policy='Identical retry once for empty or marker error except on context exhaustion. Two waves per user scope update.',
        mapping=False,telemetry=tele))
    return attempts,tele

def cost(attempts,tele,waves_selected):
    rows=sum([attempts[w] for w in waves_selected],[])
    frames=[tele[w] for w in waves_selected]
    def total(k):return sum(t[k] for t in frames)
    issues=[v for v in rows if v['attempt']==2 or v['truncated'] or v['context_limit'] or v['issues']]
    return dict(**{k:sum(r[k] for r in rows) for k in ('input','reasoning','content','completion','truncated','empty','marker_anomaly')},
        n=len(rows),wall=frames[-1]['end']-frames[0]['begin'],median_s=median(r['elapsed_s'] for r in rows),
        acceptance=total('accepted')/total('draft') if total('draft') else None,
        kv=[max(t['peaks'][i] for t in frames) for i in range(2)],preempt=total('preempt'),resends=sum(r['attempt']==2 for r in rows),
        long=sum(r['context_limit'] or r['truncated'] for r in rows),issues=issues)

def main():
    attempts,tele=check()
    docs={}
    for g in groups:
        for k in logs:
            b=P('OUTPUTS',g,k+'.md').read_bytes()
            doc=parse(b.decode(),g)
            doc.update(key=k,group=g,output_sha256=sha(b))
            save(P('PARSED',g,k+'.json'),doc)
            docs[g,k]=doc
    result={}
    for s,keys,ws in [('train17',primary,['train17']),('all20',logs,list(waves))]:
        result[s]=dict(**scope(docs,keys,groups),cost=cost(attempts,tele,ws))
    save('STATS.json',result)
    print('Requests, raw, measurements and config verified; parsed',len(docs))
if __name__=='__main__':main()
