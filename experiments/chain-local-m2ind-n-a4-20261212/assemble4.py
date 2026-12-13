from prepare import A0,A1,A2,R,read,write,sha,jobs
import m2ind as m
from post import parse
from collections import Counter
from pathlib import Path
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    write(p,x)
class Ledger(m.Ledger):
    def _grouped(self,entries,kind):
        if kind=='ev':
            return '\n'.join(f"- [{e['id']}｜第{e['stage']}步｜{e['doc_id'] or '未解析'}] {e['information']}" for e in entries) or '（暂无记录）'
        return super()._grouped(entries,kind)
def main():
    for n,h in read(R/'FREEZE.json').items():assert sha(R/n)==h
    assert len(list((R/'C3/RAW_M2IND').glob('*/*/*.json')))==346
    recs={}
    for work in (A0,A1,R):
        for j in jobs(work):recs[j['pass'],j['job_id']]=(j,work if work==A0 else work/f"C{j['column']}")
    errors=[]
    stats=Counter()
    checks=[]
    reuse={}
    for ps in ('pass1','pass2'):
        for tid in m.CASES:
            tr=m.load_traj(A1/'inputs',tid)
            needs=m.load_needs(A1/'NEEDS_REF',tid)
            led=Ledger(needs)
            outputs={}
            for k,st in enumerate(tr['stages'],1):
                key=f'{tid}/S{k:02d}'
                for c in range(1,5):
                    jid=f'{key}_c{c}'
                    j,src=recs[ps,jid]
                    assert (j['skip'] and c==4 and src==A0) or src=={1:A0,2:A0,3:R/'C3',4:A1/'C4'}[c]
                    a=m.load_results([j],src/'RAW_M2IND')[jid]
                    if not j['skip']:
                        p=src/'RAW_M2IND'/ps/(jid+'.json')
                        assert (a['valid'] or c==3) and not a.get('missing')
                        if c!=3:reuse[ps+'/'+jid]=sha(p)
                        else:
                            raw=read(p)
                            old=read(A2/p.relative_to(R))['request']
                            assert raw['request']==dict(old,cache_salt=j['salt'],chat_template_kwargs={'enable_thinking':True},max_tokens=98304-raw['input_tokens'])
                            if not a['valid']:
                                errors.append(dict(trajectory=tid,stage=k,pass_id=ps,finish=raw['finish_reason'],raw=raw['content']))
                                a['content']=raw['content'] or ''
                            assert not raw.get('reasoning_content') or raw['reasoning_content'] not in a['content']
                            assert raw['request']['messages']==j['messages'] and raw['request']['chat_template_kwargs']=={'enable_thinking':True}
                            assert len(raw['attempts'])==1 and raw['content']==raw['raw_response']['choices'][0]['message']['content']
                            assert (raw['content'] or '')==a['content']
                    outputs[jid]=a
                body=outputs[key+'_c3']['content']
                ids=[d['id'] for d in st['docs']]
                items,err,none=parse(k,body,ids)
                if err:errors.append(dict(trajectory=tid,stage=k,pass_id=ps,errors=err,raw=body,ids=ids))
                if none:led.no_info.append(dict(stage=k,text=body))
                else:assert len(items)==sum(bool(s.strip()) for s in body.splitlines())
                led.evidence.extend(items)
                led.add_cognition(k,outputs[key+'_c4']['content'],m.fragment(tr,4,k)[1]['pos'])
                stats.update(stages=1,lines=len(items),no_info=int(none),issues=len(err),correct_id=sum(e['doc_id'] in ids for e in items))
                checks.append(dict(pass_id=ps,trajectory=tid,stage=k,actual_doc_ids=ids,lines=len(items),none=none,problems=err))
            old=read(A1/'DERIVED/COMBINED/LEDGERS'/ps/(tid+'.json'))
            assert old['cognition']==led.cognition and old['unknowns']==led.unknowns
            dst=R/'CHAINS'/ps/(tid+'.md')
            dst.parent.mkdir(parents=True,exist_ok=True)
            text=m.render_chain(tr,needs,outputs,led,ps).replace('M2 独立片段四列思维链','A4-C3-Think 四列思维链',1)
            assert all(q in text for s in tr['stages'] for q in s['queries'])
            assert text.count('## 第 ')==len(tr['stages'])
            for j,y in outputs.items():
                if y['skip']:continue
                assert y['content'].strip() in text
                if j.endswith('_c3') and y['content'] not in text:
                    text=text.replace(y['content'].strip()+'\n\n### 第四列',y['content']+'\n\n### 第四列',1)
                    assert y['content'] in text
            dst.write_text(text)
            save(R/'LEDGERS'/ps/(tid+'.json'),led.to_json())
    assert len(reuse)==1028 and len(checks)==346
    assert reuse==read(A2/'REUSED.json')
    write(R/'REUSED.json',reuse)
    write(R/'CHECKS.json',dict(summary=stats,steps=checks))
    write(R/'ANOMALIES.json',errors)
    idle=read(R/'runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert idle['four_idle'] and idle['exit_code']==0
    write(R/'GPU_IDLE.json',dict(job=idle['allocation'],step=idle['step'],four_idle=True,idle_mib=[int(s[-1]) for s in idle['hardware']]))
    print(stats,len(errors))
if __name__=='__main__':main()
