from layout import normalize_layout
from bridge import parse
s='| S003 | W | C1 | repeated | Q3；Q2/D1.1 | again |'
b='| S001 | P-ret | C2 | found | Q1/D1.1 | new |'
t=parse(b+'\n'+s+'\n| S002 | J | C1 | text | T1 | text |','A')
v=normalize_layout(t,'A')
assert len(t['rows'])==0 and len(v['rows'])==2
assert v['rows'][0]['raw']==b and v['rows'][1]['raw']==s
assert v['rows'][0]['where']=='Q1/D1.1' and v['rows'][0]['evidence']=='—'
assert len([x for x in v['issues'] if x['code']=='unparsed'])==1
assert normalize_layout(t,'B')==t
print('Combined fields retained')
assert normalize_layout(parse(s.replace('Q3；Q2/D1.1','Q4；Q2/Q3/T4'),'A'),'A')['rows'][0]['kind']=='W'
