"""CW Judge transport adapter. Only evaluate against a local, verified model card."""
import os,sys,json,ast,difflib,hashlib
from pathlib import Path
from types import SimpleNamespace as NS
from cw_replay9 import params,request
out=Path(os.environ['OUT'])
file=Path('code/wire_hook.py')
before='                kw["extra_body"]=dict(kw.get("extra_body") or {},return_token_ids=True)'
after='''                assert kw.get("temperature")==0.0
                kw.update(temperature=1.0,top_p=0.95,presence_penalty=0.0)
                kw["extra_body"]=dict(kw.get("extra_body") or {},return_token_ids=True,
                    top_k=20,min_p=0.0,repetition_penalty=1.0,chat_template_kwargs={"enable_thinking":True})'''
code=file.read_text()
if after in code:
    assert code.count(after)==1
    a=code.replace(after,before)
else:a=code
assert a.count(before)==1
b=a.replace(before,after)
compile(b,str(file),'exec')
# Exercise the actual transport body up to the SDK boundary, no network.
func=next(n for n in ast.parse(b).body if isinstance(n,ast.FunctionDef) and n.name=='observe_judge')
inner=next(n for n in func.body if isinstance(n,ast.FunctionDef) and n.name=='call')
probe=next(n for n in inner.body if isinstance(n,ast.Try))
captured={}
def save(*args,**kw):
    extra=kw.pop('extra_body',{})
    captured.update(**kw,**extra)
frame={'create':save,'kw':{'messages':['original'],'temperature':0.0,'model':'local'},'a':(), 'os':os}
os.environ['GO2_FAST_PROFILE']='master-v1/bench/unit'
exec(compile(ast.Module(probe.body,type_ignores=[]),'wire-test','exec'),frame)
assert captured==dict(params,messages=['original'],model='local',return_token_ids=True,chat_template_kwargs=dict(enable_thinking=True))
expected={k:v for k,v in request([{'role':'assistant','content':'unit'}]).items() if k not in ('model','messages')}
assert expected=={k:v for k,v in captured.items() if k not in ('model','messages')}
assert not {'max_tokens','seed'}&set(captured)
def digest(data):return hashlib.sha256(data.encode()).hexdigest()
change=''.join(difflib.unified_diff(a.splitlines(keepends=True),b.splitlines(keepends=True),'a/code/wire_hook.py','b/code/wire_hook.py'))
if '--apply' in sys.argv:
    assert file.read_text()==code
    if code!=b:
        t=file.with_suffix('.transport-tmp')
        with t.open('x') as f:f.write(b)
        t.chmod(file.stat().st_mode)
        t.replace(file)
    assert file.read_text()==b
    (out/'cw-temperature.patch').write_text(change)
    (out/'CW_TRANSPORT.json').write_text(json.dumps(dict(before=digest(a),after=digest(b),sampling=expected,transport_matches_replay=True),indent=2)+'\n')
print('tested',digest(a),digest(b),'active',file.read_text()==b)
