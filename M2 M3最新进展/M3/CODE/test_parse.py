from parse import *
g=('N17-1','N17-2','N14-1','N14-2')
s=r"""| 记录类型 | 需求ID | 候选或关系 | 真实发生位置 | h | s | 具体行为或变化 | 证据及历史位置 | 成立依据 |
|----|----|----|----|-|-|-|-|-|
| P-ret | r1 | u\|v | S2 第三列 | - | - | z | a | b |
| STATE | r1 | u | S2 第三列 | 1 | 0 | z | a | b |
| P-ret | r1 | v | S2第三列 | - | - | z | a | b |
| X | r1 | u | END | - | - | z | a | b |
| W | broken |
| 无 | - | - | - | - | - | - | - | - |
"""
a=parse(s,g[0])
assert [len(a[k]) for k in ('headers','events','states','failed','invalid','placeholders')]==[1,2,1,1,1,1]
assert a['events'][0]['cells'][2]==r' u\|v ' and a['events'][0]['position']=='S2 第三列'
assert eventkey(a['events'][0])==eventkey(a['events'][1])
assert a['events'][0]['raw']==s.splitlines()[2]
b=parse('| 标签 | 信息需求ID | 候选 | 发生位置 | 具体行为 | 判定依据 |\nW | X | v | 终局 | a | b\n| E | Y | y | S8-4 | a | b |',g[2])
assert len(b['events'])==2 and b['events'][0]['position']=='终局'
d={(u,k):(a if u in g[:2] else b) for u in g for k in 'ab'}
x=scope(d,'ab',g)
assert x['counts'][g[0]]['total']==4 and x['counts'][g[2]]['total']==4
assert [y['n'] for y in x['jaccard'].values()]==[2,4]
assert not parse('',g[0])['events']
blank=parse('| 无 | r1 | u | S2 | - | - | z | a | b |',g[0])
assert not blank['invalid'] and blank['placeholders'][0]['need_id']=='r1'
print('Parser, separate states, whole cells, exact positions, scoped event sets PASS')
extra=parse('| header | info | info | info |\n|--|--|--|--|\n| q | u | y | z |\n| W | u | y | z |',g[0])
assert len(extra['other_table'])==2 and len(extra['failed'])==1
