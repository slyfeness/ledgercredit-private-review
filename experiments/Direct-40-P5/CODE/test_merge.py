from merge import *
n='B03_1'
a=parse("""| S001 | J | C1 | 甲 | T1 | 原题 | 选 |
| S001 | W | C1 | 搜 | Q1 | T1 | 重 |
| S001 | P-ret | C1 | 证 | Q1 | D1.1 | 取 |
| S002 | J | C1 | 乙 | T2 | D1.1 | 查 |
| S003 | 无 | — | — | — | — | — |""",'A')
b=parse("""| S001 | J001 | E | C1 | 甲 | T1 | 原题 | 有偏差 |
| S001 | J001 | P-use | C1 | 甲 | T1 | D1.1 | 引 |
| S002 | J002 | 待核 | C1 | 乙 | T2 | D1.2 | 缺 |
| S002 | 新增 | E | C1 | 新 | T2 | D2.1 | 错 |
| S003 | 新增 | 待核 | C1 | 未知 | T3 | D1.4 | 缺 |
""",'B')
_,js,mp=build(n,a)
out=combine(n,a,b,js,mp)
assert {r['kind'] for r in out['formal']}=={'W','P-ret','P-use','E'}
assert len(out['formal'])==5 and len(out['pending'])==2
assert out['stage'][0]['types']==['P-ret','W','E','P-use'] or set(out['stage'][0]['types'])=={'P-ret','W','E','P-use'}
assert not out['stage'][2]['none']
assert out['stage'][2]['pending']==1
assert {'same_J_use_E','new_E','pending','not_yet_visible_D'}<={x['code'] for x in out['flags']}
assert len(out['links']['J001'])==2
assert 'J002' in out['links']
assert not combine(n,parse('','A'),parse('','B'),[],mp)['stage'][0]['none']
print('merge test OK')
v=combine(n,a,parse('| S002 | 新增2 | E | C1 | 新 | T2 | D2.1 | 错 |','B'),js,mp)
assert len(v['new'])==1 and v['new'][0]['jid']=='新增2' and 'numbered_new' in [k['code'] for k in v['flags']]
