from prepare import *
from attach import attach
from parse5 import cog
import m2ind as m
from collections import Counter
class Ledger:
    def render(self):
        return '\n'.join(['### 证据']+[f"- [{e['id']}｜第{e['stage']}步｜{e['doc_id']}] {e['information']}" for e in self.x['evidence']]+[f"- 第{e['stage']}步 {e['text']}" for e in self.x['no_info']]+['','### 认知']+[f"- [{e['id']}｜{e['position']}｜{e['phase']}] {e['content']}" for e in self.x['cognition']])
for f in ('FREEZE.json','SEAL.json'):
    for n,h in read(R/f).items():assert sha(R/n)==h,n
a4files={k:h for h,k in (row.split('  ',1) for row in (A4/'SHA256SUMS').read_text().splitlines())}
reuse={}
config={a:{(j['pass'],j['job_id']):j for j in jobs(R/a)} for a in arms}
issues=[]
links=[]
stat={}
for a,v in [('C4','A5-N'),('C4-Think','A5-T')]:
    if not (R/a/'DONE.json').is_file():continue
    z=Counter()
    for ps in ['pass1','pass2']:
        for tid in m.CASES:
            tr=traj(tid)
            needs=m.load_needs(A1/'NEEDS_REF',tid)
            old=read(A4/'LEDGERS'/ps/(tid+'.json'))
            led=Ledger()
            led.x={k:old[k] for k in ('evidence','no_info')}
            led.x['cognition']=[]
            res={}
            for k,st in enumerate(tr['stages'],1):
                z['stage']+=1
                for c,src in enumerate(['C1','C2','C3',a],1):
                    jid=f'{tid}/S{k:02}_c{c}'
                    path=f'{src}/RAW_M2IND/{ps}/{jid}.json'
                    if c==3:
                        reuse[path]=sha(A4/path)
                        assert reuse[path]==a4files[path]
                        r=read(A4/path)
                        assert r['content'] in (A4/'CHAINS'/ps/(tid+'.md')).read_text()
                    else:
                        j=config[src][ps,jid]
                        if j['skip']:
                            assert c==4
                            res[jid]=m.load_results([j],R/a/'RAW_M2IND')[jid]
                            z['skip']+=1
                            continue
                        r=read(R/path)
                    body=r['content']
                    assert r['valid'] and body==r['raw_response']['choices'][0]['message']['content']
                    res[jid]=dict(skip=False,content=body)
                    z['chars']+=len(body)
                    if c==2 and a=='C4':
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
            text=m.render_chain(tr,needs,res,led,ps).replace('M2 独立片段四列思维链',v+' 四列思维链',1)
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
    stat[v]=z
assert len(reuse)==346 and sum(len(v['items']) for v in links)==380
write(R/'REUSED_C3.json',reuse)
write(R/'CALL_MAP.json',links)
write(R/'ISSUES.json',issues)
write(R/'ASSEMBLY.json',stat)
print(stat,Counter(x['src'].split('/')[0] for x in issues))
for x in issues:
    if x.get('remaining') or x.get('error'):print(str(x)[:180])
if len(stat)==2:
    idle=read(R/'runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['four_idle'] and idle['exit_code']==0
    write(R/'GPU_IDLE.json',dict(job=idle['allocation'],step=idle['step'],four_idle=True,idle_mib=[int(s[-1]) for s in idle['hardware']]))

