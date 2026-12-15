from collections import Counter
from service_backend_m2ind import read,digest
from pathlib import Path
import re
import m2ind as m
from attach import attach
from parse5 import cog
from post import parse
mh=m.messages_sha
def original_sort(a):return (-len(a['request']['messages'][1]['content']),a['pass_id'],a['job_id'])
def schedule(a):
    c=int(a['job_id'][-1])
    return ([3,4,1,2].index(c),-a['input_tokens'] if c==3 else 0,original_sort(a))
class Ledger:
    def render(self):
        return '\n'.join(['### 证据']+[f"- [{e['id']}｜第{e['stage']}步｜{e['doc_id']}] {e['information']}" for e in self.x['evidence']]+[f"- 第{e['stage']}步 {e['text']}" for e in self.x['no_info']]+['','### 认知']+[f"- [{e['id']}｜{e['position']}｜{e['phase']}] {e['content']}" for e in self.x['cognition']])
from post import parse

def assemble(base,config,ps,cases,folder,paths):
    R=origroot=base/folder
    orig={4:origroot}
    title,a3,a4=paths
    def srcpath(p):
        return R/Path(*p.relative_to(R).parts[1:])
    def read(p):
        from service_backend_m2ind import read as load
        return load(srcpath(p))
    def sha(p):return digest(srcpath(p))
    reuse={};issues=[];links=[];chains={};ledgers={}
    z=Counter()
    for tid in cases:
        tr=m.load_traj(base/'inputs',tid)
        needs=m.load_needs(base/'NEEDS_REF',tid)
        led=Ledger()
        led.x=dict(evidence=[],no_info=[],cognition=[])
        res={}
        for k,st in enumerate(tr['stages'],1):
            z['stage']+=1
            for c,src in enumerate(['C1','C2',a3,a4],1):
                jid=f'{tid}/S{k:02}_c{c}'
                path=f'{src}/RAW_M2IND/{ps}/{jid}.json'
                if c<=2 and config.get(ps+'/'+jid,{}).get('skip'):
                    res[jid]=m.load_results([config[ps+'/'+jid]],R)[jid]
                    z['skip']+=1
                    continue
                if c<=2:
                    reuse[path]=sha(R/path)
                    r=read(R/path)
                elif c==4 and config[ps+'/'+jid]['skip']:
                    res[jid]=m.load_results([config[ps+'/'+jid]],orig[4]/'RAW_M2IND')[jid]
                    z['skip']+=1
                    continue
                else:r=read(R/path)
                if c==3:
                    ids=[d['id'] for d in st['docs']]
                    items,err,none=parse(k,r['content'],ids)
                    if err:issues.append(dict(src=path,error=err))
                    if none:led.x['no_info'].append(dict(stage=k,text=r['content']))
                    else:assert len(items)==sum(bool(s.strip()) for s in r['content'].splitlines())
                    led.x['evidence'].extend(items)
                body=r['content']
                assert r['valid'] and body==r['raw_response']['choices'][0]['message']['content']
                res[jid]=dict(skip=False,content=body)
                z['chars']+=len(body)
                if c==2:
                    x,e,y=attach(st['queries'],body)
                    links.append(dict(src=path,items=x,strict=e,remaining=y))
                    if e:issues.append(dict(src=path,strict=e,remaining=y))
                if c==4:
                    pos=m.fragment(tr,c,k)[1]['pos']
                    items,e=cog(body,k,pos,path)
                    if e:issues.append(dict(src=path,error=e))
                    z['cog']+=len(items)
                    z['final']+=int('＋正式作答' in pos)
                    # Classification is constrained by the actual source boundary. Retain the model's stray heading in RAW and the chain.
                    if '＋正式作答' not in pos:
                        for row in items:row['phase']='思考'
                    led.x['cognition'].extend(items)
        text=m.render_chain(tr,needs,res,led,ps).replace('M2 独立片段四列思维链',title+' '+a3+' '+a4+' 四列思维链',1)
        assert all(q in text for st in tr['stages'] for q in st['queries'])
        assert text.count('## 第 ')==len(tr['stages'])
        for jid,r in res.items():
            if not r['skip'] and r['content'] not in text:
                text=text.replace(r['content'].strip()+'\n\n### 第四列',r['content']+'\n\n### 第四列',1) if jid.endswith('_c3') else text
                assert r['content'].strip() in text
            if jid.endswith('_c3'):assert r['content'] in text
        chains[tid]=text
        ledgers[tid]=led.x
        z['evidence']+=len(led.x['evidence'])
    return z,chains,ledgers

def structure_all(R,tr,base,folder):
    def issues(v):
        counts=Counter()
        events={}
        for k,a in base.items():
            x=read(R/v/'RAW_M2IND'/'pass1'/(k+'.json'))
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
    return issues(folder)
