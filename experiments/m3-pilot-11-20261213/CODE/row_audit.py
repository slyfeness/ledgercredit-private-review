from pathlib import Path as P
from service_backend_m2ind import read,write,digest
import re
from collections import Counter
data={}; cnt=Counter()
for f in sorted(P('OUTPUTS').glob('*.md')):
    k=f.stem
    v=f.read_text()
    s=read(P('STAGE_ANALYSIS')/(k+'.json'))
    c=read(P('CONVERSION_LOGS')/(k+'.json'))
    mapped=read(P('MAPPED_OUTPUTS')/(k+'.json'))
    endings=[z for z in s['sections'] if z['stage']=='end']
    assert s['preamble']+''.join(z['raw'] for z in s['sections'])==v
    typed={i:m[1] for i,r in enumerate(v.splitlines(),1) if (m:=re.match(r'^\s*\|?\s*(P-ret|P-use|E|W|O|STATE)\s*\|',r))}
    assert {r['original_line']:r['kind'] for r in c['history']}==typed
    assert {r['original_line'] for r in mapped['events']}=={i for i,t in typed.items() if t!='STATE'}
    assert {r['original_line'] for r in mapped['states']}=={i for i,t in typed.items() if t in ('P-ret','P-use','STATE')}
    assert all(r['raw']==v.splitlines()[r['original_line']-1] for r in c['history'])
    end='\n'.join(endings[0]['raw'].splitlines()[1:])
    note=dict(opportunity_word=bool(re.search('待定|遗漏|核验机会|机会|未处理',end)),termination_word=bool(re.search('终止|空转|结束|终局|提交|交卷|未完成生成|耗尽|无后续生成',end)))
    cnt.update(note)
    data[k]=dict(typed_lines=typed,**note,applied=sum(r['applied'] for r in c['history']))
print(cnt,'typed',sum(len(d['typed_lines']) for d in data.values()),[k for k,r in data.items() if not r['opportunity_word'] or not r['termination_word']])
write(P('ROW_AUDIT.json'),data)
