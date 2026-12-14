from baseline import *
import m2ind as m
from attach import attach
from post import parse
from parse5 import cog
import re,sys
from statistics import mean
tr={tid:m.load_traj(R.parent/'chain-m2ind-n-a1-20261212'/'inputs',tid) for tid in m.CASES}
base=frozen()
def issues(v):
    counts=Counter()
    events={}
    for k,a in base.items():
        x=read(R/v/'RAW_M2IND'/'pass1'/(k+'.json')) if v!='A6' else a
        assert x['messages_sha256']==mh(x['request']['messages'])==a['messages_sha256']
        assert x['request']==dict(a['request'],cache_salt=x['cache_salt'])
        b=x['content'] or ''
        if x['valid']:assert x['usage']['prompt_tokens']==a['input_tokens']
        s=x['rows'][0]
        t=tr[x['tid']]
        u=t['stages'][s-1]
        c=int(k[-1])
        assert k==x['job_id'] and x['pass_id']=='pass1'
        err=[]
        if c==2:
            items,err,res=attach(u['queries'],b)
            counts['C2_remaining']+=len(res)
            counts['C2_remaining_calls']+=bool(res)
        if c==3:
            ids=[d['id'] for d in u['docs']]
            items,err,none=parse(s,b,ids)
            counts['C3_records']+=len(items)
            counts['C3_bad_doc']+=sum(i['doc_id'] not in ids for i in items)
            counts['C3_no_info']+=none
        if c==4:
            items,err=cog(b,s,m.fragment(t,4,s)[1]['pos'],k)
            counts['C4_records']+=len(items)
        counts[f'C{c}_calls']+=1
        counts[f'C{c}_alert']+=len(err)
        counts['prompted']+=bool(err)
        counts['alerts']+=len(err)
        if err:events[k]=err
        lines=[l.strip() for l in b.splitlines() if l.strip()]
        counts['dup_lines']+=len(lines)-len(set(lines))
        counts['repeat80']+=bool(re.search(r'(.{80,400}?)\1\1',b,re.S))
        counts['tags']+=bool(re.search(r'</?think>',b))
        counts['empty']+=not b.strip()
        counts['invalid']+=not x['valid']
        counts['truncated']+=x['finish_reason']=='length'
        counts['retries']+=x['retries']
        if c>=3:
            ids=x.get('raw_response',{}).get('choices',[{}])[0].get('token_ids') or []
            bad=ids.count(248069)!=1 or ids.index(248069)>x['request']['thinking_token_budget'] or bool(re.search(r'</?think>',b))
            counts['end_errors']+=bad
        else:assert not x['reasoning_content']
    print(v,dict(counts),flush=True)
    return dict(counts=counts,issues=events)
if __name__=='__main__':
    d={'A6':issues('A6')}
    if len(sys.argv)==1:
        for v in read(R/'END.json')['groups']:
            d[v]=issues(v)
            a=d[v]['counts']
            x=read(R/v/'METRICS.json')
            assert a['end_errors']==len(x['marker_errors'])
            assert a['invalid']==687-x['valid'] and a['truncated']==x['truncated'] and a['empty']==x['empty']
            assert sum(x['metrics']['request_success_total'])==x['valid']
        write(R/'STRUCTURE.json',d)

