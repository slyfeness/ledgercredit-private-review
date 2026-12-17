"""Isolated latency replay. Never imported by an actor or a reward manager."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from http.client import HTTPConnection
from pathlib import Path
from time import monotonic
import json,os,sys,hashlib
out=Path(__file__).resolve().parent
sys.path.insert(0,str(Path.cwd()/'code'))
from judge_d import from_choice,tokenizer
priv=out/'private'
port=int(sys.argv[1])
assert port==18613
raw=(priv/'requests.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()==json.loads((out/'SOURCE.json').read_text())['request_set_sha']
jobs=json.loads(raw)
assert len(jobs)==128 and not (priv/'no_think').exists()
(priv/'no_think').mkdir(mode=0o700)
def score(text,n):
    # Structure check only. No comparison to any reference answer.
    section=text.rsplit('Final JSON-format Summary',1)[-1]
    if '{' not in section:return None
    try:data,_=json.JSONDecoder().raw_decode(section[section.index('{'):])
    except ValueError:return None
    if not isinstance(data,dict) or set(data)!={f'E{i+1}' for i in range(n)}:return None
    if any(not isinstance(v,list) or not all(type(i) is int for i in v) for v in data.values()):return None
    return data
assert score('{"E1":[],"E2":[1]}',2) is not None
assert score('{"E1":[]}',2) is None
tokenizer()
def run(x):
    record={k:v for k,v in x.items() if k!='prompt'}
    body={"model":"Qwen3.8-27B","temperature":0.0,"messages":[{"role":"user","content":x["prompt"]}],"return_token_ids":True,"chat_template_kwargs":{"enable_thinking":False}}
    client=HTTPConnection('127.0.0.1',port,timeout=None)
    start=monotonic()
    raw=b''
    try:
        try:
            client.request('POST','/v1/chat/completions',json.dumps(body).encode(),{'Content-Type':'application/json'})
            res=client.getresponse()
            raw=res.read()
            record['http']=res.status
            if res.status!=200:raise RuntimeError('invalid status')
            response=json.loads(raw)
            ch=response['choices'][0]
            record['finish']=ch.get('finish_reason')
            record['prompt_tokens']=response['usage']['prompt_tokens']
            record['completion_tokens']=response['usage']['completion_tokens']
            assert not (ch["message"].get("reasoning") or ch["message"].get("reasoning_content"))
            ids=ch['token_ids']
            assert ids
            text=tokenizer().decode(ids,skip_special_tokens=False)
            info={"status":"incomplete" if ch["finish_reason"]!="stop" else ("ok" if score(text,x["n_claims"]) is not None else "unparsed")}
            record['status']=info['status']
        except Exception as e:
            record.update(status='transport_or_schema',error=type(e).__name__)
        record.update(start=start-t0,end=monotonic()-t0)
        record['seconds']=record['end']-record['start']
    finally:
        client.close()
    (priv/'no_think'/('%03d.json'%x['index'])).write_bytes(raw)
    return record
t0=monotonic()
rows=[]
with ThreadPoolExecutor(max_workers=32) as pool:
    for f in as_completed([pool.submit(run,j) for j in jobs]):
        rows.append(f.result())
        if len(rows)%16==0:print(len(rows),'returned',round(monotonic()-t0,3),flush=True)
result=dict(wall=max(x['end'] for x in rows)-min(x['start'] for x in rows),concurrency=32,rows=sorted(rows,key=lambda v:v['index']))
(out/'OFF.json').write_text(json.dumps(result,indent=2)+'\n')
print('batch_s',result['wall'],flush=True)
