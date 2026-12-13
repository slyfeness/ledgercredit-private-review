from prepare import *
from statistics import mean,median
from collections import Counter
from math import ceil
def pct(seq,p):return sorted(seq)[ceil(p*len(seq))-1]
def summary(rows,field):
    vals=[r[field] for r in rows]
    return dict(mean=mean(vals),median=median(vals),p90=pct(vals,.90),p95=pct(vals,.95),maximum=max(vals),total=sum(vals))
from request_m2ind import Job
groups={'b1':A0,'b2':A0,'b4':A1/'C4',**{a:R/a for a in arms}}
data={}
def measure(v,src):
    tok=read(src/('REASONING_TOKENS.json' if src in [O,A0] else 'TOKENS.json'))
    c=v[1]
    if v in arms:
        budgets=read(src/'BUDGETS.json')
        specs={j['pass']+'/'+j['job_id']:j for j in jobs(src)}
    idx={(t['call_id'],t['attempt']):t for t in tok}
    calls=[]
    for f in sorted((src/'RAW_M2IND').glob(f'*/*/*_c{c}.json')):
        a=read(f)
        id='/'.join(f.relative_to(src/'RAW_M2IND').with_suffix('').parts)
        parts=[idx[id,x['attempt']] for x in a['attempts']]
        reasoning=sum(t['reasoning_tokens'] for t in parts)
        content=sum(t['content_tokens'] for t in parts)
        completion=sum(x['usage']['completion_tokens'] for x in a['attempts'])
        lines=[line.strip() for line in (a['content'] or '').splitlines() if line.strip()]
        r=dict(id=id,input=sum(x['usage']['prompt_tokens'] for x in a['attempts']),reasoning=reasoning,content=content,completion=completion,delta=completion-reasoning-content,elapsed=a['elapsed'],attempts=len(parts),failed=not a['valid'],empty=not lines,truncated=a['finish_reason']=='length',duplicate_lines=len(lines)-len(set(lines)),lines=len(lines))
        if v in arms:
            msg=a['raw_response']['choices'][0]['message']
            assert (msg.get('reasoning') or msg.get('reasoning_content') or '')==(a['reasoning_content'] or '')
            assert a['request']==Job(specs[id],None).payload(budgets[id])
            assert a['request']['messages'][0]['content']==(R/f'PROMPT_C{c}.md').read_text()
            assert msg.get('content')==a['content']
            r.update(start=a['sent_at'],end=a['completed_at'],replica=a['replica'],budget=a['max_tokens'],thought=bool(a['reasoning_content']),tags_in_body=bool(re.search(r'</?think>',a['content'] or '')),finish=a['finish_reason'])
            assert r['budget']+r['input']==98304
        r['chars']=len(a['content'] or '')
        r['repeat80']=bool(re.search(r'(.{80,400}?)\1\1',a['content'] or '',re.S))
        calls.append(r)
    assert len(calls)==(336 if c=="4" else 346)
    result={k:summary(calls,k) for k in ['input','reasoning','content','completion','delta','elapsed']}
    result.update({k:sum(r[k] for r in calls) for k in ['attempts','truncated','empty','failed','duplicate_lines']})
    result.update(sources={k:dict(Counter(t[k] for t in tok if t['call_id'].endswith(f'_c{c}'))) for k in ['reasoning_tokens_source','content_tokens_source']})
    if src!=A0: result['wall']=read(src/'DONE.json')['wall']
    result['requests']=calls
    data[v]=result
    print(v,[result[k]['total'] for k in ['input','reasoning','content','completion','delta']],result['elapsed']['p95'],result['sources'])
    if v in arms:
        end=max(x['end'] for x in calls)
        result['tail']=sorted(calls,key=lambda a:-a['elapsed'])[:18]
        result['end_gap']=end-sorted(x['end'] for x in calls)[-2]
        result['after95']=end-sorted(x['end'] for x in calls)[ceil(.95*len(calls))-1]
        result['thought']=sum(x['thought'] for x in calls)
        result['tags_in_body']=sum(x['tags_in_body'] for x in calls)
        result['dups']=[x['id'] for x in calls if x['duplicate_lines']]
        result['seeds']=[re.findall(r'\bseed=(\d+)',f.read_text(errors='replace'))[:1] for f in sorted((R/'runtime').glob('replica-*/server.log'))]
        print(result['thought'],result['tags_in_body'],result['wall'])
if __name__=='__main__':
    for v,src in groups.items():
        if v=='C4-Think' and not (src/'DONE.json').exists():continue
        measure(v,src)
    write(R/'COST.json',data)
