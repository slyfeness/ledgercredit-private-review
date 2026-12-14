from baseline import *
from statistics import median
def stats(rows):
    res={t:sum(x[t] for x in rows) for t in ('input','reasoning','content','completion','empty','truncated','marker_anomaly','context_limit')}
    return dict(**res,n=len(rows),median_s=median(x['elapsed_s'] for x in rows))
def only_final(c):
    sel={x['key']:x for x in c['attempts']}
    assert len(sel)==20
    return sel
def verify(g,seal,seen):
    base=P('METRICS',g)
    pre=read(base/'PRE.json')
    post=read(base/'POST.json')
    c=read(base.parent/'COST.json')
    c['attempts']=[x for x in c['attempts'] if x['group']==g]
    assert pre==post and list(pre)==list(seal)
    assert c['judge_wall_s']<3600
    final=only_final(c)
    checks={};ends=[];starts=[];n=Counter()
    for k,z in seal.items():
        req=read(P('REQUESTS',g,k+'.json'))
        nt=pre[k]['tokens']
        assert pre[k]==dict(request=sig(req),messages=sig(req['messages']),tokens=nt,replica=z['replica'])
        assert req==payload(k,g,nt)
        assert req['messages'][0]['content'].encode()==rawsys[:-1]
        assert req['messages'][1]['content'].encode()==(BASE/'INPUTS'/(k+'.md')).read_bytes()
        assert sig(req['messages'])==z['messages']
        if g!=groups[0]:
            first=read(P('REQUESTS',groups[0],k+'.json'))
            assert first['cache_salt']!=req['cache_salt'] and dict(first,temperature=temps[g],cache_salt=req['cache_salt'])==req
        attempts=[x for x in c['attempts'] if x['key']==k]
        assert len(attempts) in (1,2)
        assert (len(attempts)==2)==bool(attempts[0]['issues'] and not attempts[0]['truncated'] and not attempts[0]['context_limit'])
        for j,item in enumerate(attempts,1):
            d=P('RAW') if j==len(attempts) else P('RAW/RETRIED')
            rec=read(d/g/(k+'.json'))
            assert rec['request']==req and rec['replica']==item['replica']==z['replica']
            assert rec['attempt']==item['attempt']==j
            o=rec['raw_response'];ch=o['choices'][0];m=ch['message']
            assert rec['elapsed_s']==item['elapsed_s']<=2700
            assert item['response_id']==o['id'] and o['id'] not in seen
            seen.add(o['id'])
            assert o['usage']['prompt_tokens']==nt==item['input']
            assert o['usage']['completion_tokens']==len(ch['token_ids'])==item['completion']
            body=(m.get('content') or '')
            assert item['marker_anomaly']==bool(ch['token_ids'].count(248069)!=1 or re.search('</?think>',body))
            assert item['empty']==(not body.strip()) and item['truncated']==(ch['finish_reason']=='length')
            if j==len(attempts):assert body.encode()==P('OUTPUTS',g,k+'.md').read_bytes()
            if j==1:starts.append(rec['start'])
            ends.append(rec['end']);n[rec['replica']]+=1
        checks[k]=dict(**z,request=sig(req),input_tokens=nt,max_tokens=req['max_tokens'],pre=pre[k]['messages'],saved=post[k]['messages'],calls=len(attempts),verified=True)
    sub=dict(**stats(c['attempts']),resends=len(c['attempts'])-20,final=stats(list(final.values())))
    return sub,checks,starts,ends,n
def main():
    seal=read('MESSAGE_SEAL.json')
    assert seal=={k:audit(k) for k in logs}
    seen=set();costs={};proof={};starts=[];ends=[];n=Counter()
    for g in groups:
        costs[g],proof[g],ts,te,cnt=verify(g,seal,seen)
        starts.extend(ts);ends.extend(te);n.update(cnt)
    base=P('METRICS')
    c=read(base/'COST.json')
    assert len(starts)==40 and min(starts)==c['start'] and max(ends)==c['end']
    assert len(seen)==len(c['attempts'])==c['judge_calls']
    t=read(base/'TELEMETRY.json')
    assert all(v['num_requests_running']==v['num_requests_waiting']==0 for v in t['before']+t['after'])
    def delta(f):return [int(b.get(f,0)-a.get(f,0)) for a,b in zip(t['before'],t['after'])]
    assert delta('request_success_total')==[n[0],n[1]]
    accepted=sum(delta('spec_decode_num_accepted_tokens_total'))
    draft=sum(delta('spec_decode_num_draft_tokens_total'))
    assert 0<=accepted<=draft and bool(draft)==(c['mode']=='mtp')
    frames=[s['rows'] for s in t['samples'] if 'rows' in s and s['t']<=c['end']]
    summary=dict(**stats(c['attempts']),start=c['start'],end=c['end'],wall=c['judge_wall_s'],mtp=c['mode']=='mtp',
        draft=draft,accepted=accepted,accept=accepted/draft if draft else None,peak_kv=[max(x[i]['kv_cache_usage_perc'] for x in frames) for i in range(2)],
        peak_running=[max(x[i]['num_requests_running'] for x in frames) for i in range(2)],resends=len(c['attempts'])-40,
        issues=[x for x in c['attempts'] if x['issues'] or x['truncated'] or x['context_limit']],
        preempt=sum(delta('num_preemptions_total')),sample_errors=sum('error' in s for s in t['samples']),initial_dispatch_span_s=max(starts)-min(starts))
    assert len(set(salts.values()))==2
    assert all(len({proof[g][k]['input_tokens'] for g in groups})==1 for k in seal)
    write('REQUEST_AUDIT.json',dict(verified=True,source=COMMIT,prompt_file=sha(rawsys),system=sha(system.encode()),user_exact=40,only_salt_differs_within_temperature=20,unique_responses=len(seen),records=proof))
    idle=read('runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['four_idle'] and idle['model_stopped'] and idle['allocation']=='214928' and idle['exit_code']==0
    s=read('SERVICE_'+('mtp' if summary['mtp'] else 'base')+'.json')
    assert s['step']==idle['step'] and s['driver']==sha(P('driver.py').read_bytes()) and s['message_seal']==sha(P('MESSAGE_SEAL.json').read_bytes())
    fb=read('FALLBACK.json') if P('FALLBACK.json').exists() else None
    conf=dict(**s,cache_salts=salts,fallback=fb,final_gpu_mib=[int(v[-1]) for v in idle['hardware']],location_program=sha(P('mapping.py').read_bytes()),input=sha(P('LOCATIONS.json').read_bytes()),template_suffix_ids=[248068,198],end_mark_id=248069,source15=src15,source14=src14,parser=h14['CODE/parse_simple.py'],retry='never on length or context limit; otherwise empty body or marker anomaly, once, identical request',routes={k:z['replica'] for k,z in seal.items()})
    assert conf['location_program']==hs['CODE/mapping.py'] and conf['input']==hs['LOCATIONS.json']
    previous=json.loads(orig14('CONFIG.json'))
    for field in ['launcher','model','vllm','tp','mtp','max_tokens','concurrency_per_replica','top_p','seed_omitted','thinking_token_budget_omitted','enable_thinking','read_timeout','routes','parser','location_program','input','driver']:
        assert previous[field]==conf[field],field
    assert conf['mtp'] and set(conf['temperature'].values())=={.6}
    summary['long_generations']=sum(x['truncated'] or x['context_limit'] for x in c['attempts'])
    write('CONFIG.json',conf)
    for g in recent:costs[g]=r15['costs'][g]
    for g in prev:costs[g]=r14['costs'][g]
    write('STATS.json',dict(**assemble_all(),costs=costs,combined=summary))
    print('40 exact, 20 pairs, 2 x 20, ids',len(seen),'combined',summary['wall'])
if __name__=='__main__':main()
