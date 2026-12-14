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
    c=read(base/'COST.json')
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
            starts.append(rec['start']);ends.append(rec['end']);n[rec['replica']]+=1
        checks[k]=dict(**z,request=sig(req),input_tokens=nt,max_tokens=req['max_tokens'],pre=pre[k]['messages'],saved=post[k]['messages'],calls=len(attempts),verified=True)
    assert min(starts)==c['start'] and max(ends)==c['end']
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
        peak_running=[max(x[i]['num_requests_running'] for x in frames) for i in range(2)],resends=len(c['attempts'])-20,
        issues=[x for x in c['attempts'] if x['issues'] or x['truncated'] or x['context_limit']],final=stats(list(final.values())),
        preempt=sum(delta('num_preemptions_total')),sample_errors=sum('error' in s for s in t['samples']),initial_dispatch_span_s=max(read(P('RAW/RETRIED' if final[k]['attempt']==2 else 'RAW',g,k+'.json'))['start'] for k in seal)-min(starts))
    return summary,checks
def main():
    seal=read('MESSAGE_SEAL.json')
    assert seal=={k:audit(k) for k in logs}
    seen=set();costs={};proof={}
    for g in groups:costs[g],proof[g]=verify(g,seal,seen)
    assert all(costs[a]['end']<=costs[b]['start'] and costs[a]['mtp']==costs[b]['mtp'] for a,b in zip(groups,groups[1:]))
    assert len(set(salts.values()))==4
    assert all(len({proof[g][k]['input_tokens'] for g in groups})==1 for k in seal)
    write('REQUEST_AUDIT.json',dict(verified=True,source=COMMIT,prompt_file=sha(rawsys),system=sha(system.encode()),user_exact=80,only_salt_differs_within_temperature=40,only_salt_and_temperature_differ_across_temperatures=True,unique_responses=len(seen),records=proof))
    src=ref('COST.json')['arms']['11']
    costs['A0']=dict(**stats(list(src['requests'].values())),wall=src['judge_wall_s'],mtp=False,accept=None,peak_kv=None,preempt=None,resends=0)
    idle=read('runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['four_idle'] and idle['model_stopped'] and idle['allocation']=='214928' and idle['exit_code']==0
    s=read('SERVICE_'+('mtp' if costs[groups[0]]['mtp'] else 'base')+'.json')
    assert s['step']==idle['step'] and s['driver']==sha(P('driver.py').read_bytes()) and s['message_seal']==sha(P('MESSAGE_SEAL.json').read_bytes())
    fb=read('FALLBACK.json') if P('FALLBACK.json').exists() else None
    conf=dict(**s,cache_salts=salts,fallback=fb,final_gpu_mib=[int(v[-1]) for v in idle['hardware']],location_program=sha(P('mapping.py').read_bytes()),input=sha(P('LOCATIONS.json').read_bytes()),template_suffix_ids=[248068,198],end_mark_id=248069,source12=src12,parser=h12['CODE/parse_simple.py'],retry='never on length or context limit; otherwise empty body or marker anomaly, once, identical request',routes={k:z['replica'] for k,z in seal.items()})
    assert conf['location_program']==hs['CODE/mapping.py'] and conf['input']==hs['LOCATIONS.json']
    write('CONFIG.json',conf)
    assert sha((DIAG/'STATS.json').read_bytes())==diag_hash
    baseline=read(DIAG/'STATS.json')['jaccard']['A1-A2']
    for g in prev:costs[g]=json.loads(orig12('STATS.json'))['costs'][g]
    results=dict(**assemble_all(),costs=costs,diag01_ref=dict(commit='b58c9c9ab1d0ad8e96902b4aa3a4df918dd4c35d',sha256=diag_hash,overall=baseline['overall']))
    write('STATS.json',results)
    print('verified 80 requests, 40 pairs, 2 x 10, ids',len(seen))
if __name__=='__main__':main()
