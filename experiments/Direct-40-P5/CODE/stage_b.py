from wire_b import *
from bridge import build,parse
p5b=P('PROMPT_P5_B.md').read_text()
assert sha(p5b.encode())=='bb359b891aae7c964a2fca02180bfcdc285fcd5559d98726ff1658ad77c57557'
def body_for(n,t,L):
    old=read(f'A/REQUESTS/{n}.json')
    assert L<98304
    return dict(old,messages=[dict(role='system',content=p5b),dict(role='user',content=t)],max_tokens=98304-L),dict(alias=n,input=L)
def prep(n,tok):
    cost=read(f'A/COST/{n}.json')
    raw=P(f'A/RAW/{n}.json').read_bytes()
    assert sha(raw)==cost['raw_sha']
    saved=P(f'A/OUTPUTS/{n}.md').read_text()
    assert saved==(json.loads(raw)['choices'][0]['message']['content'] or '')
    a=parse(saved,'A')
    text,js,mapping=build(n,a)
    assert len(js)==sum(x['kind']=='J' for x in a['rows'])
    mark(f'A/PARSED/{n}.json',a)
    mark(f'J/{n}.json',js)
    mark(f'EVIDENCE/{n}.json',mapping)
    save(f'B/RENDERED/{n}.md',text.encode())
    tmp,_=body_for(n,text,1)
    ids=tok.apply_chat_template(tmp['messages'],tokenize=True,enable_thinking=True,add_generation_prompt=True,return_dict=False)
    assert tok.decode(ids[-8:]).endswith('<think>\n')
    body,r=body_for(n,text,len(ids))
    i=cost['replica']
    check=requests.post(urls[i][:-3]+'/tokenize',json={k:body[k] for k in ('model','messages','chat_template_kwargs')},timeout=120)
    check.raise_for_status()
    back=check.json()
    assert back['count']==len(ids) and back['tokens']==ids
    path=P(f'B/REQUESTS/{n}.json')
    mark(path,body)
    r.update(prompt_ids_sha=sha(json.dumps(ids,separators=(',',':')).encode()),request_sha256=sha(path.read_bytes()),replica=i,remaining=body['max_tokens'],J=len(js),full=mapping['full'],original=mapping['original'])
    mark(f'B/VERIFY/{n}.json',r)
    print(utc(),'prepared',n,i,len(js),mapping['full'],mapping['original'],len(ids),flush=True)
    return r
def main():
    from transformers import AutoTokenizer
    lock=open('B/VERIFY/.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    tok=AutoTokenizer.from_pretrained(str(model),local_files_only=True)
    assert tok.chat_template==(model/'chat_template.jinja').read_text()
    todo={x['alias'] for x in manifest if not P('B/COST/'+x['alias']+'.json').exists()}
    event=threading.Event()
    th=threading.Thread(target=monitor,args=(event,),daemon=True);th.start()
    with cf.ThreadPoolExecutor(40) as pool:
        jobs={}
        while todo or jobs:
            if list(P('VERIFY').glob('*.failure')):raise RuntimeError('inspect A')
            for future in list(jobs):
                if future.done():
                    n=jobs.pop(future)
                    try:future.result()
                    except Exception:
                        save('B/VERIFY/'+n+'.failure',traceback.format_exc().encode())
                        print('ERROR',n,flush=True)
            for n in sorted(todo):
                if not P(f'A/COST/{n}.json').exists():continue
                r=prep(n,tok)
                todo.remove(n)
                jobs[pool.submit(process,r,r['replica'])]=n
            if todo or jobs:time.sleep(1)
    event.set();th.join(12)
    assert len(list(P('B/COST').glob('B*.json')))==40
    mark('B/MANIFEST.json',[read('B/VERIFY/'+m['alias']+'.json') for m in manifest])
    mark('B/VERIFY/INFERENCE_DONE.json',dict(ended=utc(),n=40,after=[stat(i) for i in range(2)]))
if __name__=='__main__':main()
