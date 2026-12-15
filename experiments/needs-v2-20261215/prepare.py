import json,hashlib,difflib
from pathlib import Path as P
def read(n):return json.loads(P(n).read_bytes())
def sha(n):return hashlib.sha256(P(n).read_bytes()).hexdigest()
v=read('V1_AUDIT.json')
assert v['commit']=='7c8b622f3d78cda6fd8e41ab9fbb67f146bc2169'
for n,h in v['original_code'].items():assert sha(n)==h,n
assert sha('PROMPT_NEEDS_V2.md')=='1324c2f9aa68fe2de96cb66173e5664b6657406a11e654f18a1e3987b77ac124'
assert len(v['inputs'])==20
for k,x in v['inputs'].items():
 q=read('inputs/'+k+'.json')
 assert list(q)==['question'] and hashlib.sha256(q['question'].encode()).hexdigest()==x['sha256']
p=P('ledgercredit/live.py')
a=b=p.read_text()
for old,new in [
('n=tokenize(relay,0,messages,True)',"thinking=j or cfg.get('needs_thinking',True)\n        n=tokenize(relay,0,messages,thinking)"),
('salt=salts[g],think=True','salt=salts[g],think=thinking'),
("again=attempt==1 and (not body.strip() or marker) and not long",
 """if not q['chat_template_kwargs']['enable_thinking']:
                marker=248069 in ids or bool(msg.get('reasoning') or msg.get('reasoning_content') or re.search(r'</?think>',body))
            again=(g in cfg['judge'] or cfg.get('needs_retry',True)) and attempt==1 and (not body.strip() or marker) and not long""")]:
 assert b.count(old)==1
 b=b.replace(old,new)
p.write_text(b)
P('needs.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/ledgercredit/live.py','b/ledgercredit/live.py')))
print('PRECHECK PASS',flush=True)
