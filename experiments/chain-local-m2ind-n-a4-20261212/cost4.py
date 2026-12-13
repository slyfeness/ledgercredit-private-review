from prepare import *
from statistics import mean,median
from collections import Counter
from math import ceil
def pct(seq,p):return sorted(seq)[ceil(p*len(seq))-1]
def summary(rows,field):
    vals=[r[field] for r in rows]
    return dict(mean=mean(vals),median=median(vals),p90=pct(vals,.90),p95=pct(vals,.95),maximum=max(vals),total=sum(vals))
arms={'M2IND':O,'A0':A0,'A1-C3':A1/'C3','A2-C3':A2/'C3','Low':A3/'Low/C3','Greedy':A3/'Greedy/C3','A4':R/'C3'}
data={}
def measure(v,src):
    tok=read(src/('REASONING_TOKENS.json' if src in [O,A0] else 'TOKENS.json'))
    idx={(t['call_id'],t['attempt']):t for t in tok}
    calls=[]
    for f in sorted((src/'RAW_M2IND').glob('*/*/*_c3.json')):
        a=read(f)
        id='/'.join(f.relative_to(src/'RAW_M2IND').with_suffix('').parts)
        parts=[idx[id,x['attempt']] for x in a['attempts']]
        reasoning=sum(t['reasoning_tokens'] for t in parts)
        content=sum(t['content_tokens'] for t in parts)
        completion=sum(x['usage']['completion_tokens'] for x in a['attempts'])
        lines=[line.strip() for line in (a['content'] or '').splitlines() if line.strip()]
        r=dict(id=id,input=sum(x['usage']['prompt_tokens'] for x in a['attempts']),reasoning=reasoning,content=content,completion=completion,delta=completion-reasoning-content,elapsed=a['elapsed'],attempts=len(parts),failed=not a['valid'],empty=not lines,truncated=a['finish_reason']=='length',duplicate_lines=len(lines)-len(set(lines)),lines=len(lines))
        if v=='A4':
            msg=a['raw_response']['choices'][0]['message']
            assert (msg.get('reasoning') or msg.get('reasoning_content'))==a['reasoning_content']
            assert msg.get('content')==a['content']
            r.update(start=a['sent_at'],end=a['completed_at'],replica=a['replica'],budget=a['max_tokens'],thought=bool(a['reasoning_content']),tags_in_body=bool(re.search(r'</?think>',a['content'] or '')),finish=a['finish_reason'])
            assert r['budget']+r['input']==98304
        calls.append(r)
    assert len(calls)==346
    result={k:summary(calls,k) for k in ['input','reasoning','content','completion','delta','elapsed']}
    result.update({k:sum(r[k] for r in calls) for k in ['attempts','truncated','empty','failed','duplicate_lines']})
    result.update(sources={k:dict(Counter(t[k] for t in tok if t['call_id'].endswith('_c3'))) for k in ['reasoning_tokens_source','content_tokens_source']})
    if v not in ['M2IND','A0']: result['wall']=read(src/'DONE.json')['wall']
    result['requests']=calls
    data[v]=result
    print(v,[result[k]['total'] for k in ['input','reasoning','content','completion','delta']],result['elapsed']['p95'],result['sources'])
    if v=='A4':
        end=max(x['end'] for x in calls)
        result['tail']=sorted(calls,key=lambda a:-a['elapsed'])[:18]
        result['end_gap']=end-sorted(x['end'] for x in calls)[-2]
        result['after95']=end-sorted(x['end'] for x in calls)[ceil(.95*len(calls))-1]
        result['thought']=sum(x['thought'] for x in calls)
        result['tags_in_body']=sum(x['tags_in_body'] for x in calls)
        result['dups']=[x['id'] for x in calls if x['duplicate_lines']]
        result['seeds']=[re.findall(r'\bseed=(\d+)',f.read_text(errors='replace'))[:1] for f in sorted((R/'runtime').glob('replica-*/server.log'))]
        print({k:x for k,x in result.items() if k not in ['requests','tail']},result['tail'][:2])
if __name__=='__main__':
    for v,src in arms.items():
        if v=='A4' and len(sys.argv)>1:break
        measure(v,src)
    if 'A4' in data:write(R/'COST.json',data)
