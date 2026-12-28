from bridge import *
name='B03_1'
a="""| Stage编号 | 类型 | 需求编号 | 具体事实或判断 | 责任位置 | 证据及历史位置 | 用途或判定理由 |
| --- | --- | --- | --- | --- | --- | --- |
| S001 | P-ret | C1 | PRIVATE_RET | Q1 | D1.2 | PRIVATE_REASON |
| S001 | W | C1 | PRIVATE_W | Q1 | Q1 | PRIVATE_W2 |
| S001 | J | C1 | 测试判断 | T1 | 原题 | 继续核实 |
| S002 | J | C2 | 判断2 | T2 | D1.3、D1.4 | 测试 |
"""
r=parse(a,'A')
t,j,m=build(name,r)
assert [x['id'] for x in j]==['J001','J002']
assert 'PRIVATE' not in t and 'J002' in t
assert {'D1.2','D1.3','D1.4'}<=set(m['selected'])
assert m['behavior_ok'] and len(m['docs'])>=5
assert parse('| S001 | J001 | 无 | — | — | — | — | — |','B')['rows'][0]['jid']=='J001'
assert parse('| S001 | 新增 | E | C1 | x | T1 | — | y |','B')['rows'][0]['kind']=='E'
assert not parse('', 'A')['rows']
assert 'D1.3' in drefs('D1.1–3')
print('bridge fixtures OK')
