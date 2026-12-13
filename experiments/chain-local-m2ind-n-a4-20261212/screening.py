"""Review aids only. No edits to responses, scores, or ledgers."""
from prepare import *
from collections import Counter
messages={j['job_id']:j['messages'][1]['content'] for j in jobs(R)}
src=read(R/'review.local.json')
anchors={p['key'] for p in read(R/'PROPOSITIONS.json')}
focus={x.split()[0]:x.split(' ',2)[1:] for x in Path('focus.txt').read_text().splitlines()}
out={}
flags=Counter()
for k,y in src.items():
    key=k[7:9]+'.'+str(int(k[11:13]))
    tid,s=k.split('/')
    obj={'frozen_probe':key in anchors,'screen':focus.get(key, None if key in anchors else ['-','只有旧引用，检查是否补写']),'passes':[]}
    out[key]=obj
    for n in (1,2):
        z=y['outputs']['A4'+str(n)]
        chain=(R/'CHAINS'/f'pass{n}'/(tid+'.md')).read_text()
        ledger=read(R/'LEDGERS'/f'pass{n}'/(tid+'.json'))
        assert z['text'].strip() in chain
        evidence=[r for r in ledger['evidence'] if r['stage']==int(s[1:3])]
        assert evidence==z['items']
        badyears=[]
        repeat=[]
        for i,item in enumerate(evidence,1):
            doc=y['docs'].get(item['doc_id'])
            if doc is not None:
                header='### 文档 '+item['doc_id']+' '
                doc=messages[k].split(header,1)[1].split('### 文档 ',1)[0] if header in messages[k] else doc
            body=item['information']
            if doc:
                for yr in set(re.findall(r'(?<!\d)[12]\d{3}(?!\d)',body)):
                    if yr not in doc and yr not in doc.replace(',',''):
                        badyears.append((i,yr))
            if re.search(r'(.{8,}?)\1{2}',body):
                repeat.append(i)
        obj['passes'].append(dict(records=len(evidence),chars=len(z['text']),line_repeat3=repeat,digit4_not_literal=sorted(badyears)))
        flags.update(repeat3=len(repeat),digit4=len(badyears))
assert len(out)==173 and len(anchors)==38
print(flags)
for k,y in out.items():
    for n,r in enumerate(y['passes'],1):
        if r['line_repeat3'] or r['digit4_not_literal']: print(k,n,r['line_repeat3'],r['digit4_not_literal'][:6])
write(R/'SCREENING.json', out)
