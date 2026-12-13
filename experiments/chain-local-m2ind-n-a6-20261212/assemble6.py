from prepare import *
from attach import attach
from parse5 import cog
import m2ind as m
from collections import Counter
class Ledger:
    def render(self):
        return '\n'.join(['### 证据']+[f"- [{e['id']}｜第{e['stage']}步｜{e['doc_id']}] {e['information']}" for e in self.x['evidence']]+[f"- 第{e['stage']}步 {e['text']}" for e in self.x['no_info']]+['','### 认知']+[f"- [{e['id']}｜{e['position']}｜{e['phase']}] {e['content']}" for e in self.x['cognition']])
from post import parse
v='COMBINED'
a3,a4=sys.argv[1:3]
write(R/'COMBINATION.json',dict(C1='A5/C1',C2='A5/C2',C3=a3,C4=a4))
for n,h in read(R/'FREEZE.json').items():assert sha(R/n)==h,n
reuse={}
config={j['pass']+'/'+j['job_id']:j for j in jobs(orig[4])}
issues=[]
links=[]
if True:
    z=Counter()
    for ps in ['pass1','pass2']:
        for tid in m.CASES:
            tr=m.load_traj(A1/'inputs',tid)
            needs=m.load_needs(A1/'NEEDS_REF',tid)
            led=Ledger()
            led.x=dict(evidence=[],no_info=[],cognition=[])
            res={}
            for k,st in enumerate(tr['stages'],1):
                z['stage']+=1
                for c,src in enumerate(['C1','C2',a3,a4],1):
                    jid=f'{tid}/S{k:02}_c{c}'
                    path=f'{src}/RAW_M2IND/{ps}/{jid}.json'
                    if c<=2:
                        reuse[path]=sha(A5/path)
                        r=read(A5/path)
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
            text=m.render_chain(tr,needs,res,led,ps).replace('M2 独立片段四列思维链','A6 '+a3+' '+a4+' 四列思维链',1)
            assert all(q in text for st in tr['stages'] for q in st['queries'])
            assert text.count('## 第 ')==len(tr['stages'])
            for jid,r in res.items():
                if not r['skip'] and r['content'] not in text:
                    text=text.replace(r['content'].strip()+'\n\n### 第四列',r['content']+'\n\n### 第四列',1) if jid.endswith('_c3') else text
                    assert r['content'].strip() in text
                if jid.endswith('_c3'):assert r['content'] in text
            for folder in ('LEDGERS','CHAINS'):(R/v/folder/ps).mkdir(exist_ok=True,parents=True)
            write(R/v/'LEDGERS'/ps/(tid+'.json'),led.x)
            (R/v/'CHAINS'/ps/(tid+'.md')).write_text(text)
            z['evidence']+=len(led.x['evidence'])
    assert z['stage']==346 and z['skip']==10
assert len(reuse)==692 and sum(len(v['items']) for v in links)==380
write(R/'REUSED_C12.json',reuse)
write(R/'CALL_MAP.json',links)
write(R/'ISSUES.json',issues)
write(R/'ASSEMBLY.json',z)
print(z,Counter(x['src'].split('/')[0] for x in issues))
