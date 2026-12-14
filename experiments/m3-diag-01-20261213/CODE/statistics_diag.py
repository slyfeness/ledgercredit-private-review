from build import *
from statistics import mean,median
from collections import defaultdict
from final_stage import extract,field,title
from split import convert,EVENTS,STATES
from mapping import tables
import itertools,sys
def load(p):return json.loads(P(p).read_bytes())
def read0(path):return json.loads(verified(path))
def put(path,v):
    f=P(path);f.parent.mkdir(exist_ok=True,parents=True)
    if isinstance(v,str):f.write_bytes(v.encode())
    else:dump(f,v)
def ratio(n,d):return dict(n=n,d=d,p=n/d if d else None)
def tokens(a):return {f:sum(r[f] for r in a.values()) for f in ('input','reasoning','content','completion','empty','truncated','marker_anomaly','context_limit')}
allg=('A0',*groups)
types=['P-ret','P-use','E','W']
def signature(key,thought,k):
    terminal=verified('INPUTS/'+key+'.md').split('## 终局\n',1)[1]
    m=re.search(r'(?m)^正式交卷[:：][ \t]*\n',terminal)
    answer=terminal[m.end():].strip() if m else ''
    # Literal occurrences only. No recovery of a short entity from a long reply.
    numbers={int(t) for t in re.findall(r'(?<![a-zA-Z0-9])S(\d+)(?!\d)',thought) if int(t)>k}
    words=['正式交卷','最终答案','最终提交']
    return dict(future_row=bool(numbers),later_ids=sorted(numbers),terminal_words=any(t in thought for t in words),
        terminal_hits=[w for w in words if w in thought],answer_available=bool(answer),
        answer_literal=bool(answer and answer in thought),answer_chars=len(answer),last=k==logs[key]['steps'])
def aligned_parts(lines,start=1):
    spans=[];starts=[]
    for i,ln in enumerate(lines,start):
        f=field(ln)
        if f:starts.append((i,f[0]))
    for j,(i,f) in enumerate(starts):
        r=starts[j+1][0]-1 if j+1<len(starts) else start+len(lines)-1
        spans.append(dict(index=f,line=i,last_line=r))
    return spans
def eventlist(mapped):
    return [(v['original_line'],v['cells'][0],v['cells'][1],v['cells'][2],v['location']['unit']) for v in mapped['events']]
def parse_one(s,k,log):
    # Pilot-11 parser sees the original, unmodified response. The expected stage number is external.
    a,txt,m,c=extract(s,log)
    arr=s.splitlines(keepends=True);summary=a['summary']
    nums=[t['stage'] for t in a['sections'] if t['stage']!='end']
    spans=aligned_parts(arr)
    idx=[v['index'] for v in spans]
    empty=[v['index'] for v in spans if len(''.join(arr[v['line']-1:v['last_line']]).strip().splitlines())==1]
    blanks=[n for t in a['sections'] for n in t.get('missing_analysis',[])]
    flags=dict(empty=not s.strip(),headings=nums,missing_fields=[x for x in range(1,7) if x not in idx],
         duplicate_fields=[x for x,f in Counter(idx).items() if f>1],field_order=idx==[1,2,3,4,5,6],
         missing_analysis=blanks,unparsed=summary['unparsed'],possible_non_table=summary['possible_non_table'],
         extra_terminal=summary['terminal_count'],issues=c['counts'],alerts=summary['alerts'])
    flags['parse_failed']=bool(not s.strip() or flags['unparsed'] or not idx or not 6 in idx or m['unparsed'] or m['outside'])
    flags['unparsed_lines']=[dict(line=l,raw=arr[l-1].rstrip('\r\n'),first=arr[l-1].strip().strip('|').split('|')[0].strip()) for l in flags['unparsed']]
    flags['heading_warning']=nums!=[k]
    flags['events']=len(m['events'])
    return flags,spans,m,c
def assemble(g,key):
    log=logs[key];n=log['steps']
    detail={}; records={k:[] for k in range(1,n+1)}
    blocks={};rowtext={};side={};owners={};idx={};terminal=set()
    def save(k,spans,raw):
        side[k]=[(''.join(raw[v['line']-1:v['last_line']])) for v in spans if v['index'] in (3,4,5)]
    if g=='A0':
        full=verified('OUTPUTS/'+key+'.md')
        lines=full.splitlines(keepends=True)
        m=read0('MAPPED_OUTPUTS/'+key+'.json')
        a=read0('STAGE_ANALYSIS/'+key+'.json')
        for sec in a['sections']:
            k=sec['stage']
            for i in range(sec['first_line'],sec['last_line']+1):
                owners[i]=k if k!='end' else n
                if k=='end':terminal.add(i)
            if k!='end':save(k,sec['fields'],lines)
        cv=read0('CONVERSION_LOGS/'+key+'.json')
    else:
        lines=[]; expected=[]
        for k in range(1,n+1):
            fid=name(key,k)
            body=P('OUTPUTS',g,fid+'.md').read_bytes().decode()
            meta,spans,mm,cc=parse_one(body,k,log)
            detail[fid]=meta
            src=body.splitlines(keepends=True)
            save(k,spans,src)
            delta=len(lines)
            for i,line in enumerate(src,1):
                owners[i+delta]=k
                idx[i+delta]=dict(request=fid,local_line=i)
                lines.append(line if line.endswith(('\n','\r')) else line+'\n')
            lines.append('\n')
            expected.extend([(i+delta,*r) for i,*r in eventlist(mm)])
        full=''.join(lines)
        a,txt,m,cv=extract(full,log)
        assert eventlist(m)==expected,(g,key)
        assert len(tables(txt,log)['events'])==len(expected)
        mapped=dict(m,key=key,output_sha256=sha(full.encode()),log_sha256=log['log_sha'],compatible_sha256=sha(txt.encode()))
        put(f'MAPPED_OUTPUTS/{g}/{key}.json',mapped)
        put(f'OUT/COMPATIBLE/{g}/{key}.md',txt)
        put(f'OUT/ASSEMBLED/{g}/{key}.md',full)
        put(f'OUT/PARSE/{g}/{key}.json',dict(requests=detail,issues=cv['issues'],history=cv['history'],origin={str(i):idx[i] for i in cv['source_lines']}))
    for item in m['events']:
        i=item['original_line']
        typ,need,obj=item['cells'][:3];unit=item['location']['unit']
        owner=owners[i]
        records[owner].append(dict(kind=typ,need=need,candidate=obj,position=unit,line=i,terminal=i in terminal,
                                   raw=lines[i-1].rstrip('\r\n')))
    return dict(records=records,analyses=side,detail=detail,issues=cv['counts'],states=len(m['states']))
def render(key,combined):
    out=['# '+key+' · 同行对照\n','按原展示行或请求行分节，保留原文。终局单列在末行下。A0 的 O 只展示，不参与对比。表格在代码块中逐行照录。\n']
    for k in range(1,logs[key]['steps']+1):
        out+=['## S'+str(k)+('（末行）' if k==logs[key]['steps'] else ''),'']
        for g,d in combined.items():
            out+=['### '+g,'']
            for term in (False,True):
                rows=[e['raw'] for e in d['records'][k] if e['terminal']==term]
                if term and not rows:continue
                if term:out+=['A0 终局记录','']
                if rows:out+=['~~~~text',*rows,'~~~~','']
                else:out+=['（未解析到事件行）','']
            if d['detail'].get(name(key,k),{}).get('empty'):out+=['（该请求正文为空，无 ③④⑤ 原文。）','']
            missed=d['detail'].get(name(key,k),{}).get('unparsed_lines',[])
            if missed:out+=['程序未识别的原始表行（不补判）','','~~~~text',*[r['raw'] for r in missed],'~~~~','']
            out+=[''.join(d['analyses'][k]),'']
    put('OUT/SIDE_BY_SIDE/'+key+'.md','\n'.join(out))
def pairscores(d,x,y,require_body=False):
    pairs={};inter=union=0;has=0;den=0;whole=[]
    for key,dd in d.items():
        slots={k for k in range(1,logs[key]['steps']+1) if not require_body or not any(dd[g]['detail'].get(name(key,k),{}).get('empty') for g in (x,y))}
        def valid(g,k):
            return [r for r in dd[g]['records'][k] if r['kind'] in types]
        matches=sum(bool(valid(x,k))==bool(valid(y,k)) for k in slots)
        has+=matches;den+=len(slots)
        def keys(g):
            return {(r['kind'],r['need'],r['position']) for k in slots for r in valid(g,k) if r['position'] is not None}
        l=keys(x);r=keys(y)
        item={'presence':ratio(matches,len(slots))}
        for typ in ['overall']+types:
            common={z for z in l&r if typ=='overall' or z[0]==typ}
            both={z for z in l|r if typ=='overall' or z[0]==typ}
            item[typ]=ratio(len(common),len(both))
        pairs[key]=item
    def agg(typ):
        a=[item[typ] for item in pairs.values()]
        non=[s['p'] for s in a if s['d']]
        return dict(**ratio(sum(z['n'] for z in a),sum(z['d'] for z in a)),macro=mean(non) if non else None,nonempty=len(non),double_empty=len(a)-len(non))
    return dict(by_trajectory=pairs,presence=ratio(has,den),**{t:agg(t) for t in ['overall']+types})
def eventstats(d,g):
    counts=Counter();warnings=Counter();multi=[];unmapped=0;states=0;bad=Counter();events={};failures=[]
    for key,dd in d.items():
        z=dd[g];seen=defaultdict(set)
        warnings.update(z['issues']);states+=z['states']
        events[key]=z['records']
        for k,arr in z['records'].items():
            for e in arr:
                t=e['kind'];counts[t]+=1
                if not e['position']:unmapped+=1
                if t in ('P-ret','P-use'):seen[(t,e['need'],e['candidate'])].add(k)
        for (t,need,obj),rows in seen.items():
            if len(rows)>1:multi.append(dict(trajectory=key,kind=t,need=need,candidate=obj,rows=sorted(rows),extra_rows=len(rows)-1))
        for reqid,r in z['detail'].items():
            if r['parse_failed']:failures.append(dict(request=reqid,missing=r['missing_fields'],unparsed_rows=len(r['unparsed']),none_rows=sum(w['first'] in ['无','无。'] for w in r['unparsed_lines'])))
            for t in ('parse_failed','heading_warning','missing_fields','missing_analysis','duplicate_fields','possible_non_table','extra_terminal','unparsed'):
                bad[t]+=bool(r[t])
    put('OUT/EVENTS/'+g+'.json',events)
    return dict(counts=dict(counts),comparable=sum(counts[t] for t in types),states=states,
       duplicate_keys=len(multi),extra_rows=sum(e['extra_rows'] for e in multi),
       repeated={t:sum(e['extra_rows'] for e in multi if e['kind']==t) for t in types[:2]},
       failures=failures,repeat_detail=multi,position_unmapped=unmapped,issues=warnings,parse=bad)

def compare_cost(g):
    old=g=='A0'
    cost=read0('COST.json')['arms']['11'] if old else load(f'METRICS/{g}/COST.json')
    req=cost['requests']
    t=tokens(req)
    metrics=dict(**t,wall=cost['judge_wall_s'],median_s=median(v['elapsed_s'] for v in req.values()),calls=len(req),mtp=False if old else cost['mode']=='mtp',accept=None,kv=None,preempt=None)
    if old:return metrics
    m=load(f'METRICS/{g}/TELEMETRY.json')
    assert all(r['num_requests_running']==r['num_requests_waiting']==0 for r in m['before']+m['after'])
    def delta(f):return [int(b.get(f,0)-a.get(f,0)) for a,b in zip(m['before'],m['after'])]
    drafts=delta('spec_decode_num_draft_tokens_total')
    accepted=delta('spec_decode_num_accepted_tokens_total')
    v=[s['rows'] for s in m['samples'] if 'rows' in s and s['t']<=cost['end']]
    assert delta('request_success_total')==[87,86] and len(req)==173
    assert 0<=sum(accepted)<=sum(drafts) and bool(sum(drafts))==metrics['mtp']
    metrics.update(accepted=accepted,draft=drafts,accept=ratio(sum(accepted),sum(drafts))['p'],
       kv=[max(s[i]['kv_cache_usage_perc'] for s in v) for i in [0,1]],
       peak_running=[max(s[i]['num_requests_running'] for s in v) for i in [0,1]],
       preempt=sum(delta('num_preemptions_total')),sample_count=len(v),sample_errors=sum('error' in s for s in m['samples']))
    return metrics
def verify_and_find():
    seals=load('MESSAGE_SEAL.json')
    assert seals['A1']==seals['A2']
    seen=set();salts=set();signals={};requests=load('ORDER.json')
    for g in groups:
        plan=requests[g]
        assert len(plan)==173 and [j['tokens'] for j in plan]==sorted([j['tokens'] for j in plan],reverse=True)
        expected={f:q['messages'] for f,q in seals[g].items()}
        assert load(f'METRICS/{g}/PRE.json')==expected==load(f'METRICS/{g}/POST.json')
        info={};one_salt=set();co=load(f'METRICS/{g}/COST.json')['requests']
        for i,j in enumerate(plan):
            f=j['key'];rec=seals[g][f];key=rec['trajectory'];k=rec['stage']
            request=load(f'REQUESTS/{g}/{f}.json')
            raw=load(f'RAW/{g}/{f}.json')
            assert raw['replica']==j['replica']==i%2 and request==raw['request'] and sig(request)==j['request']
            assert audit(key,k,g,request['messages'])==rec
            if g=='A2':
                ref=load(f'REQUESTS/A1/{f}.json')
                assert dict(request,cache_salt=ref['cache_salt'])==ref
            o=raw['raw_response'];ch=o['choices'][0];m=ch['message']
            assert o['id'] not in seen;seen.add(o['id'])
            assert o['usage']['prompt_tokens']==98304-request['max_tokens']==j['tokens']
            assert len(ch['token_ids'])==co[f]['completion']==o['usage']['completion_tokens']
            assert (m.get('content') or '').encode()==P(f'OUTPUTS/{g}/{f}.md').read_bytes()
            assert request['chat_template_kwargs']==dict(enable_thinking=True) and request['top_p']==.95 and request['temperature']==.6
            assert 'seed' not in request and 'thinking_token_budget' not in request
            one_salt.add(request['cache_salt'])
            info[f]=signature(key,m.get('reasoning') or m.get('reasoning_content') or '',k)
        assert len(one_salt)==1 and not salts.intersection(one_salt);salts.update(one_salt)
        put(f'OUT/SIGNALS/{g}.json',info)
        signals[g]={}
        for last in (False,True):
            rows=[r for r in info.values() if r['last']==last]
            assert len(rows)==(20 if last else 153)
            s={key:ratio(sum(r[key] for r in rows),len(rows)) for key in ('future_row','terminal_words','answer_literal','answer_available')}
            s['among_submitted']=ratio(s['answer_literal']['n'],s['answer_available']['n'])
            signals[g]['last' if last else 'other']=s
    assert len(seen)==519
    return signals
def main():
    idle=load('runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['four_idle'] and idle['model_stopped'] and idle['allocation']=='214928' and idle['exit_code']==0
    auditdata=verify_and_find()
    srv=[load(p) for p in sorted(P('.').glob('SERVICE_*.json'))]
    assert all(x['allocation']=='214928' and x['message_seal']==sha(P('MESSAGE_SEAL.json').read_bytes()) for x in srv)
    put('CONFIG.json',dict(services=srv,mode_by_group={g:load(f"METRICS/{g}/COST.json")["mode"] for g in groups},fallback=load('FALLBACK.json') if P('FALLBACK.json').exists() else None,final_gpu_mib=[int(i[-1]) for i in idle['hardware']],A0=COMMIT,parser={n:sha(P(n).read_bytes()) for n in ['final_stage.py','split.py','mapping.py']}))
    data={}
    for key in sorted(logs):
        data[key]={g:assemble(g,key) for g in allg}
        render(key,data[key])
    event={g:eventstats(data,g) for g in allg}
    cost={g:compare_cost(g) for g in allg}
    scores={x+'-'+y:pairscores(data,x,y) for x,y in [('A1','A2'),('A1','B'),('A2','B'),('A1','A0'),('A2','A0')]}
    observed={nm:pairscores(data,*nm.split('-'),require_body=True) for nm in scores}
    put('STATS.json',dict(events=event,signals=auditdata,costs=cost,jaccard=scores,paired_nonempty_bodies=observed))
    for g in allg:print(g,event[g]['counts'],event[g]['parse'],event[g]['issues'])
if __name__=='__main__':main()
