"""One first-response sample per archived task. No training and no fallback reward."""
from pathlib import Path
import ast,os,json,hashlib,time,re,sys,threading
from types import SimpleNamespace as NS
from concurrent.futures import ThreadPoolExecutor,as_completed
from collections import Counter
from http.client import HTTPConnection
from statistics import median
sys.path.insert(0,"code")
from judge_d import from_choice,tokenizer
p=Path('staging/master_plan_v1/THREE_9B')
raw=p/'private'
root=Path('cases/fast/master-v1/bench')
judge=Path('work/CW-GRPO/verl/workers/reward_manager/llm_judge.py')
tree=ast.parse(judge.read_text())
keep=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ("llm_judge","_trace_to_text","_parse_round_response") or isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name) and x.targets[0].id=='JUDGE_PROMPT']
ns=dict(re=re,json=json,print=lambda *a,**kw:None,model_name="Qwen3.8-27B")
exec(compile(ast.Module(keep,type_ignores=[]),str(judge),'exec'),ns)
parse=ns['_parse_round_response']
tok=tokenizer()
params=dict(temperature=1.0,top_p=.95,top_k=20,min_p=0.0,presence_penalty=0.0,repetition_penalty=1.0)
model=Path(os.environ['b'])/'models/Qwen3.8-27B'
gen=json.loads((model/'generation_config.json').read_text())
assert all(gen[k]==params[k] for k in ('temperature','top_p','top_k'))
line=(model/'README.md').read_text().splitlines()[251]
assert 'Thinking Mode' in line and all(f'{k}={v}' in line for k,v in params.items())
def request(trace):
    body={}
    def grab(**kw):
        body.update(kw)
        return NS(choices=[NS(message=NS(content=chr(96)*3+'json {"retrieval_reward":1,"thinking_reward":1,"analysis":"probe"}'+chr(96)*3))])
    ns['client']=NS(chat=NS(completions=NS(create=grab)))
    ns['llm_judge'](trace)
    assert set(body)=={'messages','model','temperature'} and body['temperature']==0 and body['model']=='Qwen3.8-27B'
    body.update(params,return_token_ids=True,chat_template_kwargs={'enable_thinking':True})
    return body
def prepare(label,i):
    rows=json.loads((raw/f'{label}-traces-{i}.json').read_text())
    bank={(a['row'],a['rnd']):a['trace'] for a in rows}
    old=[a for a in map(json.loads,(root/label/'CW-GRPO-9B/attempt-1/judge-events.jsonl').open()) if a['step']==i]
    old.sort(key=lambda a:(a['reward_batch_row'],a['round_index']))
    assert len(bank)==len(old)
    for x in old:
        trace=bank[x['reward_batch_row'],x['round_index']]
        assert hashlib.sha256(json.dumps(trace,sort_keys=True,ensure_ascii=False).encode()).hexdigest()==x['trace_sha256']
        x['body']=request(trace)
    return old
def run(label,i):
    tasks=prepare(label,i)
    print(label,i,len(tasks),'verified',flush=True)
    if '--check' in sys.argv:return
    destination=raw/f't1-{label}-{i}.jsonl'
    if destination.exists():raise FileExistsError()
    def call(x):
        conn=HTTPConnection("127.0.0.1",18613,timeout=None)
        record={k:x[k] for k in ('reward_batch_row','round_index','trace_sha256')}
        record['body']=x['body']
        try:
            record['start']=time.time()
            conn.request("POST","/v1/chat/completions",json.dumps(x['body'],ensure_ascii=False).encode(),{'Content-Type':'application/json'})
            res=conn.getresponse()
            record['http']=res.status
            record['response']=json.loads(res.read())
            record['seconds']=time.time()-record['start']
        except Exception as e:record.update(error=type(e).__name__,seconds=time.time()-record['start'])
        finally:conn.close()
        return record
    with destination.open('x') as f, ThreadPoolExecutor(max_workers=128) as pool:
        start=time.monotonic()
        group=[pool.submit(call,t) for t in tasks]
        for k,future in enumerate(as_completed(group),1):
            r=future.result()
            f.write(json.dumps(r,ensure_ascii=False)+'\n')
            f.flush()
            if not k%32 or k==len(tasks):print(label,i,k,round(time.monotonic()-start,2),flush=True)
    print('end',label,i,flush=True)
if __name__=='__main__':
    for label in ('cw9four','cycle-cw9'):
        for i in (1,2):run(label,i)
