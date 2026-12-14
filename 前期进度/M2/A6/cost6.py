from prepare import *
from statistics import mean,median
from collections import Counter
from math import ceil
def pct(seq,p):return sorted(seq)[ceil(p*len(seq))-1]
def summary(rows,field):
    vals=[r[field] for r in rows]
    return dict(mean=mean(vals),median=median(vals),p90=pct(vals,.90),p95=pct(vals,.95),maximum=max(vals),total=sum(vals))
from request_m2ind import Job
import m2ind as m
from post import parse
from parse5 import cog
def arms():
    return ['C3-4K','C3-2K','C4-2K','C4-1K']+(['C3-Unlimited','C4-Unlimited'] if read(R/'CONFIG.json')['formal_mode']=='base' else [])
def measure(src):
    name=str(src.relative_to(R))
    done=read(src/'DONE.json')
    tok={t['call_id']:t for t in read(src/'TOKENS.json')}
    calls=[]
    for s in read(src/'MARKERS.json'):
        key=s['id']
        c=int(key[-1])
        a=read(src/'RAW_M2IND'/(key+'.json'))
        old=read(orig[c]/'RAW_M2IND'/(key+'.json'))
        q=dict(old['request'],cache_salt='a6-'+name+'-'+old['cache_salt'],return_token_ids=True)
        if s['budget']:q['thinking_token_budget']=s['budget']
        assert q==a['request'] and q['messages'][0]['content']==(R/prompts[c]).read_text()
        assert q['max_tokens']+a['input_tokens']==98304
        msg=a['raw_response']['choices'][0]['message']
        assert (msg.get('reasoning') or msg.get('reasoning_content') or '')==(a['reasoning_content'] or '')
        body=a['content'] or ''
        assert (msg['content'] or '')==body and a['usage']['prompt_tokens']==a['input_tokens']
        lines=[l.strip() for l in body.splitlines() if l.strip()]
        r=tok[key]
        idx=s['end_index']; budget=s['budget']
        cat='unlimited' if not budget else 'absent' if idx==None else 'early' if idx<budget-1 else 'boundary' if idx<=budget+3 else 'over'
        entry=dict(s,input=a['input_tokens'],reasoning=r['reasoning_tokens'],content=r['content_tokens'],completion=s['total'],delta=s['total']-r['reasoning_tokens']-r['content_tokens'],elapsed=a['elapsed'],start=a['sent_at'],end=a['completed_at'],replica=a['replica'],budget_class=cat,empty=not lines,truncated=a['finish_reason']=='length',failed=not a['valid'],retries=a['retries'],duplicate_lines=len(lines)-len(set(lines)),repeat80=bool(re.search(r'(.{80,400}?)\1\1',body,re.S)),tags_in_body=bool(re.search(r'</?think>',body)))
        tr=m.load_traj(A1/'inputs',a['tid'])
        k=a['rows'][0]
        if c==3:
            ids=[d['id'] for d in tr['stages'][k-1]['docs']]
            items,err,none=parse(k,body,ids)
            entry.update(no_info=none,docs=len(ids),valid_id=sum(x['doc_id'] in ids for x in items))
        else:
            items,err=cog(body,k,m.fragment(tr,4,k)[1]['pos'],key)
        entry.update(records=len(items),issues=err)
        calls.append(entry)
    assert len(calls)==done['calls']
    res={k:summary(calls,k) for k in ['input','reasoning','content','completion','delta','elapsed']}
    res.update({k:sum(r.get(k,0) for r in calls) for k in ('truncated','empty','failed','retries','duplicate_lines','repeat80','tags_in_body','records','valid_id','no_info')})
    res.update(done)
    res['tail']=sorted(calls,key=lambda a:-a['elapsed'])[:ceil(.05*len(calls))]
    res['after95']=max(r['end'] for r in calls)-pct([r['end'] for r in calls],.95)
    res['tokens_per_sec']=res['completion']['total']/res['wall']
    res['boundary']=Counter(r['budget_class'] for r in calls)
    res['over_nominal']=Counter(r['end_index']-r['budget'] for r in calls if r['budget'] and r['end_index'] and r['end_index']>r['budget'])
    res['failed_after_limit']=sum(r['failed'] and r['budget_class']=='boundary' for r in calls)
    res['anomalies']=[r for r in calls if r['issues'] or r['duplicate_lines'] or r['repeat80'] or r['tags_in_body'] or r['failed'] or r['num_end']!=1 or r['budget_class'] in ['over','absent']]
    res['requests']=calls
    print(name,round(res['wall'],2),res['boundary'],res['over_nominal'],len(res['anomalies']))
    return res
if __name__=='__main__':
    data={str(f.relative_to(R)):measure(f) for f in [*sorted(R.glob('M0/*/*')),*[R/k for k in arms()]] if (f/'DONE.json').exists()}
    write(R/'COST.json',data)
