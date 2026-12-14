from parse_simple import *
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
    assert c['judge_wall_s']<1500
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
        if g=='S2':
            first=read(P('REQUESTS','S1',k+'.json'))
            assert first['cache_salt']!=req['cache_salt'] and dict(first,cache_salt=req['cache_salt'])==req
        attempts=[x for x in c['attempts'] if x['key']==k]
        assert len(attempts) in (1,2)
        assert (len(attempts)==2)==bool(attempts[0]['issues'])
        for j,item in enumerate(attempts,1):
            d=P('RAW') if j==len(attempts) else P('RAW/RETRIED')
            rec=read(d/g/(k+'.json'))
            assert rec['request']==req and rec['replica']==item['replica']==z['replica']
            assert rec['attempt']==item['attempt']==j
            o=rec['raw_response'];ch=o['choices'][0];m=ch['message']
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
        issues=[x for x in c['attempts'] if x['issues'] or x['truncated']],final=stats(list(final.values())),
        preempt=sum(delta('num_preemptions_total')),sample_errors=sum('error' in s for s in t['samples']),initial_dispatch_span_s=max(read(P('RAW/RETRIED' if final[k]['attempt']==2 else 'RAW',g,k+'.json'))['start'] for k in seal)-min(starts))
    return summary,checks
from partial_cost import old_metrics,k04
def recover(seal,seen):
    import tokenizers
    os.environ['TOKENIZERS_PARALLELISM']='false'
    tkpath=P(os.environ.get('LOCAL_QWEN_DIR',P.cwd().parents[2]/'models'/'Qwen3.8-27B'))/'tokenizer.json'
    tok=tokenizers.Tokenizer.from_file(str(tkpath))
    def count(t):return len(tok.encode(t,add_special_tokens=False).ids)
    old=old_metrics()
    b=P('METRICS/S2');w=P('RESUME')
    pre=read(b/'PRE.json')
    assert read(w/'PRE.json')==read(w/'POST.json')=={k04:pre[k04]}
    assert read(w/'DISPATCH.json')['request']==pre[k04]['request']
    r=read(w/'COST.json')
    assert r['judge_calls']==1 and r['judge_wall_s']<=2700 and r['attempts'][0]['attempt']==2
    first={x['key']:x for x in read('METRICS/S1/COST.json')['attempts']}
    starts=[];ends=[];rows=[];checks={};post={}
    for k,z in seal.items():
        q=read(P('REQUESTS/S2')/(k+'.json'))
        raw=read(P('RAW/S2')/(k+'.json'))
        s1=read(P('REQUESTS/S1')/(k+'.json'))
        assert dict(s1,cache_salt=salts['S2'])==q and s1['cache_salt']!=q['cache_salt']
        assert q==payload(k,'S2',pre[k]['tokens'])==raw['request'] and q['messages'][0]['content'].encode()==rawsys[:-1]
        assert q['messages'][1]['content'].encode()==(BASE/'INPUTS'/(k+'.md')).read_bytes()
        assert raw['attempt']==1+int(k==k04) and raw['replica']==z['replica']
        out=raw['raw_response'];ch=out['choices'][0];ids=ch['token_ids'];m=ch['message']
        body=m.get('content') or '';thought=m.get('reasoning') or m.get('reasoning_content') or ''
        assert body.encode()==P('OUTPUTS/S2',k+'.md').read_bytes()
        assert out['id'] not in seen and len(ids)==out['usage']['completion_tokens']
        seen.add(out['id'])
        nt=out['usage']['prompt_tokens']
        post[k]=dict(request=sig(raw['request']),messages=sig(raw['request']['messages']),tokens=nt,replica=raw['replica'])
        assert pre[k]==post[k] and nt==98304-q['max_tokens'] and z['messages']==post[k]['messages']
        markers=[i for i,x in enumerate(ids) if x==248069]
        assert markers==raw['markers']
        item=dict(key=k,attempt=raw['attempt'],input=nt,reasoning=count(thought),content=count(body),completion=len(ids),elapsed_s=raw['elapsed_s'],finish=ch['finish_reason'],truncated=ch['finish_reason']=='length',empty=not body.strip(),markers=markers,marker_anomaly=bool(len(markers)!=1 or re.search('</?think>',body)),context_limit=len(ids)>=q['max_tokens'],replica=raw['replica'],issues=raw['issues'],response_id=out['id'])
        rows.append(item)
        assert item['elapsed_s']==raw['end']-raw['start']
        if k==k04:
            assert item==r['attempts'][0] and item['elapsed_s']==r['judge_wall_s']
        else:
            starts.append(raw['start']);ends.append(raw['end'])
        prev=read(P('RAW/S1',k+'.json'))['raw_response']['choices'][0]['message']
        assert first[k]['reasoning']==count(prev.get('reasoning') or prev.get('reasoning_content') or '') and first[k]['content']==count(prev.get('content') or '')
        checks[k]=dict(**z,request=sig(q),input_tokens=nt,max_tokens=q['max_tokens'],pre=pre[k]['messages'],saved=post[k]['messages'],calls=raw['attempt'],verified=True)
    assert old['group_start']<=min(starts)<max(ends)<old['timeout']['t']<r['start']
    write(b/'POST.json',post)
    tele=read(w/'TELEMETRY.json')
    assert all(x['num_requests_running']==x['num_requests_waiting']==0 for x in tele['before']+tele['after'])
    def delta(f):return [int(b.get(f,0)-a.get(f,0)) for a,b in zip(tele['before'],tele['after'])]
    assert delta('request_success_total')==[1,0]
    a=sum(delta('spec_decode_num_accepted_tokens_total'));d=sum(delta('spec_decode_num_draft_tokens_total'))
    assert 0<=a<=d and bool(d)==(r['mode']=='mtp')
    frames=[s['rows'] for s in tele['samples'] if 'rows' in s and s['t']<=r['end']]
    resume=dict(wall=r['judge_wall_s'],accepted=a,draft=d,accept=a/d if d else None,peak_kv=[max((x[i]['kv_cache_usage_perc'] for x in frames),default=0) for i in range(2)],preempt=sum(delta('num_preemptions_total')),sample_errors=sum('error' in s for s in tele['samples']),**r['attempts'][0])
    write(b/'TELEMETRY.json',dict(resume_only=tele,original_partial='INTERRUPTED.json'))
    wall=old['active_s']+r['judge_wall_s']
    write(b/'COST.json',dict(attempts=rows,complete_responses=20,interrupted='INTERRUPTED.json',active_inference_s=wall,judge_calls=21,initial_19_span_s=max(ends)-min(starts),replay=resume))
    return dict(**stats(rows),wall=wall,start=old['group_start'],end=r['end'],resends=1,partial_telemetry=True,mtp=True,accept=None,peak_kv=None,preempt=None,interrupted=1,replay=resume,original_log_accept=old['partial_log_acceptance'],original_log_peak_kv=[i['log_peak_kv_pct']/100 for i in old['replicas']],original_log_preempt_mentions=sum(i['log_lines_mentioning_preemption'] for i in old['replicas']),original_s=old['active_s'],first19_s=max(ends)-min(starts),issued=21),checks
def main():
    seal=read('MESSAGE_SEAL.json')
    assert seal=={k:audit(k) for k in logs}
    seen=set();costs={};proof={}
    costs['S1'],proof['S1']=verify('S1',seal,seen)
    costs['S2'],proof['S2']=recover(seal,seen)
    assert costs['S1']['end']<=costs['S2']['start'] and costs['S1']['mtp']==costs['S2']['mtp']
    write('REQUEST_AUDIT.json',dict(verified=True,source=COMMIT,prompt_file=sha(rawsys),system=sha(system.encode()),user_exact=40,only_salt_differs=20,unique_responses=len(seen),records=proof))
    src=ref('COST.json')['arms']['11']
    costs['A0']=dict(**stats(list(src['requests'].values())),wall=src['judge_wall_s'],mtp=False,accept=None,peak_kv=None,preempt=None,resends=0)
    idle=read('runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['four_idle'] and idle['model_stopped'] and idle['allocation']=='214928' and idle['exit_code']==0
    s=read('SERVICE_'+('mtp' if costs['S1']['mtp'] else 'base')+'.json')
    assert s['step']==idle['step'] and s['driver']==sha(P('driver.py').read_bytes()) and s['message_seal']==sha(P('MESSAGE_SEAL.json').read_bytes())
    fb=read('FALLBACK.json') if P('FALLBACK.json').exists() else None
    conf=dict(**s,cache_salts=salts,fallback=fb,final_gpu_mib=[int(v[-1]) for v in idle['hardware']],location_program=sha(P('mapping.py').read_bytes()),input=sha(P('LOCATIONS.json').read_bytes()),template_suffix_ids=[248068,198],end_mark_id=248069,retry='empty body or marker anomaly, once, identical request',routes={k:z['replica'] for k,z in seal.items()})
    assert conf['location_program']==hs['CODE/mapping.py'] and conf['input']==hs['LOCATIONS.json']
    resume=read('RESUME/SERVICE_'+('mtp' if costs['S2']['replay']['draft'] else 'base')+'.json')
    end=read('RESUME/runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert end['four_idle'] and end['model_stopped'] and end['allocation']=='214928' and end['exit_code']==0 and end['step']==resume['step']
    assert resume['driver']==sha(P('resume.py').read_bytes()) and resume['message_seal']==s['message_seal']
    if resume['mtp']:assert resume['launcher']==s['launcher']
    conf.update(original_final_gpu_mib=conf['final_gpu_mib'],final_gpu_mib=[int(v[-1]) for v in end['hardware']],resume=resume,protocol_change='Prior deadline remains in original service metadata. Resume once only, same S2 request. 3600s per batch and 2700s per request. Natural length finish retained, no retry.',resume_fallback=read('RESUME/FALLBACK.json') if P('RESUME/FALLBACK.json').exists() else None)
    write('CONFIG.json',conf)
    assert sha((DIAG/'STATS.json').read_bytes())==diag_hash
    baseline=read(DIAG/'STATS.json')['jaccard']['A1-A2']
    results=dict(**pairs(),costs=costs,diag01_ref=dict(commit='b58c9c9ab1d0ad8e96902b4aa3a4df918dd4c35d',sha256=diag_hash,overall=baseline['overall']))
    d={k:{g:read(P('MAPPED_OUTPUTS',g,k+'.json')) for g in groups} for k in logs if k!=k04}
    results['without04']=compare(d,*groups)
    results['unmapped_original']={g:[r for r in results['events'][g]['issues'] if r['problem']=='unmapped' and not(g=='S2' and r['key']==k04)] for g in groups}
    assert [len(results['unmapped_original'][g]) for g in groups]==[19,33]
    results['unmapped_resumed']=[r for r in results['events']['S2']['issues'] if r['problem']=='unmapped' and r['key']==k04]
    results['long']=[dict(group=g,**x) for g in groups for x in read(P('METRICS',g,'COST.json'))['attempts'] if x['truncated'] or x['context_limit']]
    write('STATS.json',results)
    print('verified 40 requests, 20 pairs, 2 x 10, ids',len(seen))
if __name__=='__main__':main()
