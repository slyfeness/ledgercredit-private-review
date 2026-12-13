from pathlib import Path
import json,re,time,hashlib
from service_backend_m2ind import read,write,digest
root=Path('.')
c=read(root/'COST.json')
assert len(c['requests'])==c['judge_calls']==20
assert read(root/'SEAL.json')['at']<c['start']
for f,h in read(root/'SEAL.json')['files'].items():assert digest(Path(f))==h
for k,v in c['requests'].items():
    a=read(root/'RAW'/(k+'.json'))
    req=a['request']
    assert req['messages']==[{'role':'system','content':Path('PROMPT_M3.md').read_text()},{'role':'user','content':(root/'INPUTS'/(k+'.md')).read_text()}]
    assert req['thinking_token_budget']==8192 and req['chat_template_kwargs']=={'enable_thinking':True} and req['max_tokens']==98304-v['input']
    t=(root/'OUTPUTS'/(k+'.md')).read_text()
    assert t==a['raw_response']['choices'][0]['message']['content']
    print(k,v['input'],v['reasoning'],v['content'],v['markers'],v['elapsed_s'],len(t),len(t.splitlines()))
print(c['judge_wall_s'])

