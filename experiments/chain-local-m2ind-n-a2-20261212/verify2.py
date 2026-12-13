from prepare import *
import m2ind as m
import c3, post
from sample2 import sample
from collections import Counter
c3.test()
b=jobs(A0)
full={(j['pass'],j['job_id']):j for j in b}
rows=jobs(R)
p=(R/'PROMPT_A2_C3.md').read_text()
assert sha(R/'PROMPT_A2_C3.md')=='9f5cf162699d2fc9e19252b7dc2307cd9e57c99eb77e6ff58f5ae5c21ef94899'
seen=set()
for r in rows:
    key=r['pass'],r['job_id']
    assert key not in seen
    seen.add(key)
    a=read(R/'C3/RAW_M2IND'/r['pass']/(r['job_id']+'.json'))
    assert a['request']['messages']==[dict(role='system',content=p),full[key]['messages'][1]]
    assert a['request']['chat_template_kwargs']=={'enable_thinking':False}
    assert a['valid'] and len(a['attempts'])==1 and a['finish_reason']=='stop'
    assert a['request']['max_tokens']==98304-a['usage']['prompt_tokens']
    assert not a['reasoning_chars']
    led=read(R/'LEDGERS'/r['pass']/(r['tid']+'.json'))
    chain=(R/'CHAINS'/r['pass']/(r['tid']+'.md')).read_text()
    k=r['stage_n']
    assert a['content'] in chain.split(f'## 第 {k} 个 Stage\n',1)[1].split('## 第 ',1)[0]
    tr=m.load_traj(A1/'inputs',r['tid'])
    ids=[d['id'] for d in tr['stages'][k-1]['docs']]
    items,exceptions,none=post.parse(k,a['content'],ids)
    assert items==[e for e in led['evidence'] if e['stage']==k]
    assert all(set(i)=={'id','stage','doc_id','information'} for i in items)
    assert none==any(e['stage']==k for e in led['no_info'])
assert len(seen)==346
assert sample(read(R/'review.local.json'))==read(R/'SPOT_CHECKS.json')
assert len(read(R/'SPOT_CHECKS.json'))==80
assert all(len(g['details'])==173 for g in read(R/'METRICS.json').values())
print('FINAL PASS: requests=346, raw C3 in correct stage=346, ledgers=40, spot checks=80')
