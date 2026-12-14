from build import *
from statistics import median
from parse import parse,TYPES
from final_stage import extract
from split import EVENTS
waves={'batch':logs}
metrics=P('METRICS')
def check():
    assert recheck()==read('INPUT_AUDIT.json')
    seal=read('MESSAGE_SEAL.json')
    assert seal=={k:audit(k) for k in logs}
    attempts={};tele={};proof={}
    seen=set();last=0
    for w in waves:
        m=metrics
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
            assert pre==post and set(post)==set(keys(g))
            for k in keys(g):
                q=read(P('REQUESTS',g,k+'.json'))
                z=post[k]
                assert z==dict(request=sig(q),messages=sig(q['messages']),tokens=98304-q['max_tokens'],replica=route(k,g))
                assert q==payload(k,g,z['tokens']) and sig(q['messages'])==seal[k]['messages'][g]
                assert q['messages'][1]['content'].encode()==user(k).encode()
                assert q['messages'][0]['content']==system()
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
        assert min(first)==c['start'] and max(final)==c['end'] and balance=={0:40,1:40}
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
    save('CONFIG.json',dict(**s,files_sha256=files,cache_salts=salts,system_sha256={g:sha(system().encode()) for g in groups},
        source_commits=sources,BCP_only_for_Judge={'BCPNEW20_09':78,'BCPNEW20_16':92,'BCPNEW20_17':317},per_wave_concurrency_per_replica=[40],gpu_idle_mib=[int(v[-1]) for v in idle['hardware']],
        policy='Identical retry once for empty or marker error except on context exhaustion.',
        mapping=groups[2:],parser_only=groups[:2],telemetry=tele))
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


locs=read('LOCATIONS.json')
def process(k,g):
    body=P('OUTPUTS',g,k+'.md').read_bytes().decode()
    log=locs[k]
    analysis,text,m,conv=extract(body,log)
    m.update(key=k,output_sha256=sha(body.encode()),log_sha256=log['log_sha'],compatible_sha256=sha(text.encode()))
    save(f'MAPPED_OUTPUTS/{g}/{k}.json',m)
    lines=body.splitlines()
    summary=analysis['summary']
    bad=set(summary['unparsed'])
    invalid={i['original_line'] for i in conv['issues'] if i['code']=='invalid_type'}
    assert invalid<=bad
    issues=[]
    for n in sorted(bad):
        issues.append(dict(key=k,line=n,problem='invalid' if n in invalid else 'failed',raw=lines[n-1]))
    for row in conv['rows']:
        loc=row.get('location')
        if not loc or row['cells'][0] not in EVENTS|{'STATE'}:continue
        if not loc['unit']:
            issues.append(dict(key=k,line=row['original_line'],problem='unmapped_state' if row['cells'][0]=='STATE' else 'unmapped',place=loc['raw'],raw=row['raw'],reason=loc['issues']))
    state_count=sum(x['original_cells'][0]=='STATE' for x in m['states'])
    assert state_count==sum(r.get('cells',[''])[0]=='STATE' and 'location' in r for r in conv['rows'])
    assert len(m['events'])==sum(r.get('cells',[''])[0] in EVENTS and 'location' in r for r in conv['rows'])
    return dict(events=m['events'],issues=issues,states=state_count,
                structure={n:summary[n] for n in ('expected','covered','missing','duplicate','nonexistent','possible_non_table','terminal_count','unparsed')})

def summarize(g):
    issues=[];counts=Counter();states=0;info={}
    for k in keys(g):
        if g.startswith('B'):
            b=P('OUTPUTS',g,k+'.md').read_bytes()
            # N17 selects the original nine-column BCPNEW20 parser.
            doc=parse(b.decode(),'N17')
            doc.update(key=k,group=g,output_sha256=sha(b))
            save(P('PARSED',g,k+'.json'),doc)
            counts.update(x['label'] for x in doc['events'])
            states+=len(doc['states'])
            for f in ('failed','invalid'):
                issues.extend(dict(key=k,problem=f,**x) for x in doc[f])
            info[k]={f:len(doc[f]) for f in ('events','states','placeholders','other_table','failed','invalid')}
        else:
            doc=process(k,g)
            counts.update(e['cells'][0] for e in doc['events'])
            states+=doc['states']
            issues.extend(doc['issues'])
            info[k]=doc['structure']
    issues_n=Counter(i['problem'] for i in issues)
    assert set(counts)<=set(TYPES)
    return dict(counts={k:counts[k] for k in TYPES},total=sum(counts.values()),states=states,
        failed=issues_n['failed'],invalid=issues_n['invalid'],
        unmapped=issues_n['unmapped'] if g[0]=='C' else None,unmapped_state=issues_n['unmapped_state'] if g[0]=='C' else None,
        issues=issues,structure=info)
def main():
    attempts,tele=check()
    counts={g:summarize(g) for g in groups}
    z=cost(attempts,tele,['batch'])
    z['over_threshold']=max(z['kv'])>.85 or z['preempt']>0
    z['by_group']={}
    for g in groups:
        rows=[x for x in attempts['batch'] if x['group']==g]
        z['by_group'][g]=dict(n=len(rows),median_s=median(x['elapsed_s'] for x in rows),**{k:sum(x[k] for x in rows) for k in ('input','reasoning','content','completion')})
    save('STATS.json',dict(events=counts,cost=z))
    print('Verified all prompts, requests, responses, and cost. Parsed B20 x 40 and mapped C20 x 40.')
if __name__=='__main__':main()

