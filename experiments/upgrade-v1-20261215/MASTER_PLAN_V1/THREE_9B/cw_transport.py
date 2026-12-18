"""Verify production CW Judge sampling at the SDK boundary without a model or network."""
import ast,hashlib,json,os,re,subprocess
from pathlib import Path
from types import SimpleNamespace as NS
root=Path(os.environ['j'])
out=Path(os.environ['OUT'])
base=Path(os.environ.get('src',str(root.parent.parent/'baselines-v1-20261215/src')))/'CW-GRPO'
rev='7c149aefbec844f5a374f6d0b3a0e09ac6b92994'
rel='verl/workers/reward_manager/llm_judge.py'
official=subprocess.check_output(['git','-C',str(base),'show',rev+':'+rel])
actual=(root/'work/CW-GRPO'/rel).read_bytes()
def sha(data):return hashlib.sha256(data).hexdigest()
def block(src):
    fn=next(t for t in ast.parse(src).body if isinstance(t,ast.FunctionDef) and t.name=='llm_judge')
    call=next(t for t in ast.walk(fn) if isinstance(t,ast.Call) and ast.unparse(t.func)=='client.chat.completions.create')
    text=b''.join(src.splitlines(keepends=True)[call.lineno-1:call.end_lineno])
    return text,dict(lines=[call.lineno,call.end_lineno],sha256=sha(text))
a,up=block(official)
b,live=block(actual)
assert a==b
assert official[official.index(b'JUDGE_PROMPT ='):]==actual[actual.index(b'JUDGE_PROMPT ='):]
before='3905af269c25f8440dd095bbe12f2975e0626661805c5f5321ae5c892ca1d4b0'
after='33b2754cd55ecd31cae1f26f83415c9380b2f5fea1e1b752f1c12696b30dd199'
hook=(root/'code/wire_hook.py').read_bytes()
assert sha(hook)==after
def capture(src,adapter=None):
    seen=[]
    def fake(**kwargs):
        seen.append(kwargs)
        return NS(choices=[NS(message=NS(content=chr(96)*3+'json {"retrieval_reward":1,"thinking_reward":1,"analysis":"unit"}'+chr(96)*3))])
    def forward(**kwargs):
        if adapter is None:return fake(**kwargs)
        f=next(n for n in ast.parse(adapter).body if isinstance(n,ast.FunctionDef) and n.name=='observe_judge')
        call=next(n for n in f.body if isinstance(n,ast.FunctionDef) and n.name=='call')
        ops=next(n for n in call.body if isinstance(n,ast.Try)).body
        env=dict(kw=kwargs,a=(),create=fake,os=NS(environ={'GO2_FAST_PROFILE':'master-v1/bench/verify'}))
        exec(compile(ast.Module(ops,type_ignores=[]),'offline_transport','exec'),env)
        return env['ans']
    env=dict(model_name='local',json=json,re=re,client=NS(chat=NS(completions=NS(create=forward))))
    exec(compile(src[src.index(b'JUDGE_PROMPT ='):],rel,'exec'),env)
    assert env['llm_judge']([{'role':'assistant','content':'unit'}])['thinking_reward']==1 and len(seen)==1
    return seen[0]
control=capture(official)
assert set(control)=={'model','messages','temperature'} and control['temperature']==0.0
assert capture(actual)==control
assert capture(actual,hook)==dict(control,extra_body=dict(return_token_ids=True))
replay=json.loads((out/'REPLAY_TEMP.json').read_bytes())
assert sum(v['n'] for v in replay.values())==900
stats={}
for side in ['T0','T1']:
    vs=[v[side] for v in replay.values()]
    stats[side]=dict(parsed=sum(v['parsed'] for v in vs),no_end=sum(v['no_end'] for v in vs),
                     seconds=round(sum(v['wall'] for v in vs),2))
assert stats['T0']==dict(parsed=864,no_end=1,seconds=1443.73)
assert stats['T1']==dict(parsed=850,no_end=4,seconds=1542.68)
evidence=dict(upstream=rev,file=rel,official_request=up,local_request=live,
              request_diff_bytes=0,identical_from_prompt_to_eof=True,
              before=before,after=after,restored_original_hook=True,
              sampling=dict(temperature=0.0),metadata_only=dict(return_token_ids=True),
              sdk_probe='offline, identical except response IDs requested for D',
              paired_inputs=900,first_responses=stats)
(out/'CW_TRANSPORT.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(evidence))
