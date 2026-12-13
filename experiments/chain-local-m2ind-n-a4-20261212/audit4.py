from prepare import *
import m2ind as m
from post import parse
from collections import Counter,defaultdict
import re,statistics as st
sys.path.append(str(A1))
from parser_patch import repair
OLD=A1.parent/'chain-local-m2ind-20261212'
arms={'M2IND':OLD,'A0':A0,'A1-C3':A1/'C3','A2-C3':A2/'C3','Low':A3/'Low/C3','Greedy':A3/'Greedy/C3','A4':R/'C3'}
def records(t,ids):
    blocks=m.parse_blocks(repair(t,ids)[0],'ev')[0]
    for z in blocks:
        d=z.get('文档编号','')
        idlist=[i for i in ids if re.search(r'(?<!\w)'+re.escape(i)+r'(?!\w)',d)]
        yield dict(doc_id=idlist[0] if len(idlist)==1 else d or None,information=z.get('材料实际表达的具体事实',''))
def years(s):
    return set(re.findall(r'(?<!\d)(?:1[0-9]{3}|20[0-9]{2})(?!\d)',s))
def ref_index():
    ref=A1/'REF20_CHAINS.local.md'
    assert sha(ref)=='6d41dbeeA82132597c85761f2f0b9c9a19fa3b5bb1910886030dc51646db9f3b'.lower()
    refs={}
    for part in re.split(r'(?m)^## (?=new20c_)',ref.read_text())[1:]:
        tid=part.splitlines()[0].strip()
        for line in part.splitlines():
            if re.match(r'^\| \d+ \|',line):
                cells=line.strip('|').split(' | ')
                refs[tid,int(cells[0])]=cells[3]
    assert len(refs)==173
    return refs
def main():
    refs=ref_index()
    result={}
    cache={}
    base_jobs={j['job_id']:j for j in jobs(A0)}
    for arm,src in arms.items():
        tall=Counter()
        details=[]
        track=defaultdict(Counter)
        for (tid,k),ref in refs.items():
            tr=m.load_traj(A1/'inputs',tid)
            s=tr['stages'][k-1]
            ids=[d['id'] for d in s['docs']]
            seg=m.render_docs(tr,k)[0]
            docs={i:seg.split('### 文档 '+i,1)[1].split('### 文档 ',1)[0] for i in ids}
            pair=[]
            for ps in ['pass1','pass2']:
                key=f'{tid}/S{k:02d}_c3'
                row=read(src/'RAW_M2IND'/ps/(key+'.json'))
                msg=base_jobs[key]['messages']
                if 'request' in row:assert row['request']['messages'][1]==msg[1]
                else:assert row['messages_sha256']==m.messages_sha(msg)
                assert msg[1]['content'].endswith(seg+'\n\n'+m.ASK[3])
                text=row['content'] or ''
                new=arm in ('A2-C3','Low','Greedy','A4')
                items=parse(k,text,ids)[0] if new else list(records(text,ids))
                cited={e['doc_id'] for e in items if e['doc_id'] in ids}
                data='\n'.join(e['information'] for e in items)
                yy=years(ref)&years(seg)
                flags=[]
                for i,e in enumerate(items):
                    if e['doc_id'] not in docs:flags.append([i+1,'doc_id',e['doc_id']])
                    else:
                        err=years(e['information'])-years(docs[e['doc_id']])
                        if err:flags.append([i+1,'year_check',sorted(err)])
                stats=Counter(calls=1,attempts=len(row['attempts']),retries=row['retries'],latency=row['elapsed'],failed=int(not row['valid']),records=len(items),cited=len(cited),same_step_ids=sum(e['doc_id'] in ids for e in items),no_record=int(not items),year_review=sum(f[1]=='year_check' for f in flags),ref_years=len(yy),years_present=len(yy&years(data)))
                for a in row['attempts']:
                    stats.update(input=a['usage'].get('prompt_tokens',0),output=a['usage'].get('completion_tokens',0),truncated=int(a['finish_reason']=='length'))
                tall.update(stats)
                track[ps+'/'+tid].update(stats)
                pair.append(dict(pass_id=ps,documents=sorted(cited),counts=stats,missing_years=sorted(yy-years(data)),flags=flags))
                cache.setdefault(key,dict(question=tr['question'],docs=docs,ref=ref,outputs={} ))['outputs'][arm+ps[-1]]=dict(text=text,items=items)
            x,y=[set(v['documents']) for v in pair]
            a,b=[v['counts']['records'] for v in pair]
            txt=[o['text'] for o in list(cache[key]['outputs'].values())[-2:]]
            tall.update(exact=int(txt[0]==txt[1]),one_empty=int(bool(a)!=bool(b)),abs_delta=abs(b-a),count_change=int(a!=b),same_docs=int(x==y),both_empty=int(not (x|y)),changed_docs=int(x!=y),large_swing=int(max(a,b)>=3 and max(a,b)>=2*min(a,b)))
            details.append(dict(exact=txt[0]==txt[1],tid=tid,stage=k,passes=pair,doc_sets_equal=x==y,count_delta=b-a,jaccard=len(x&y)/len(x|y) if x|y else None))
        tall['mean_doc_jaccard']=st.mean(d['jaccard'] for d in details if d['jaccard'] is not None)
        if arm in ('A2-C3','Low','Greedy','A4'):
            tall['wall']=read(src/'DONE.json')['wall']
            tall['thinking']=sum(x['reasoning_tokens'] for x in read(src/'TOKENS.json'))
        else:
            orig=read(A1/'RESULTS.json')[arm]['by_column']['3']
            assert orig['input']==tall['input'] and orig['output']==tall['output']
            tall['thinking']=orig['thinking_tokens']
            if arm=='A1-C3':tall['wall']=read(src/'DONE.json')['wall']
        result[arm]=dict(total=tall,by_track_pass=track,details=details)
        print(arm,dict(tall))
    assert {k:v for k,v in result.items() if k!='A4'}==read(A3/'METRICS.json')
    write(R/'METRICS.json',result)
    write(R/'review.local.json',cache)
if __name__=='__main__':main()
