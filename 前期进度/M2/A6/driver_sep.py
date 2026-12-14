from prepare import *
from request_m2ind import Job,b,MODEL
import run_m2ind as runner
import time
from concurrent.futures import ThreadPoolExecutor
phase,mode=sys.argv[1:]
assert b.wait_ready()['job']=='214928'
relay=b.Relay()
def token(rep,**kw):return relay.request(b.ENDPOINTS[rep]+'/tokenize',dict(model=MODEL,**kw),timeout=180)
hist=read(R/'HISTORY.json')
sfx='<|im_start|>assistant\n<think>\n'
def enc(s):return token(0,prompt=s,add_special_tokens=False)['tokens']
end,=enc('</think>')
start,=enc('<think>')
suffix=enc(sfx)
assert enc('</think>\n\n')==[end,271]
assert start in suffix
def check(pair):
    i,j=pair
    job=Job(j,None)
    n=hist[job.id][0]
    p=job.payload(n)
    assert p['chat_template_kwargs']=={'enable_thinking':True}
    assert p['messages'][0]['content']==(R/prompts[j['column']]).read_text()
    t=token(i%2,messages=p['messages'],chat_template_kwargs=p['chat_template_kwargs'],add_generation_prompt=True)
    assert t['tokens'][-len(suffix):]==suffix and t['count']==n
    assert p['max_tokens']==98304-n and p['temperature']==0.6 and p['top_p']==0.95
def stats(a):
    ch=a.get('raw_response',{}).get('choices',[{}])[0]
    ids=ch.get('token_ids') or []
    idx=ids.index(end) if end in ids else None
    return dict(id=a['call_id'],valid=a['valid'],history=hist[a['call_id']],budget=a['request'].get('thinking_token_budget'),end_index=idx,num_end=ids.count(end),markers=[i for i,x in enumerate(ids) if x==end],after_end=ids[idx+1:idx+3] if idx!=None else [],finish=a['finish_reason'],content_chars=len(a['content'] or ''),elapsed=round(a['elapsed'],2),n=len(ids),total=a['usage'].get('completion_tokens'))
def do(name,jobs0,budget):
    dst=R/name
    dst.mkdir(parents=True)
    g=sorted([dict(j,config=name,salt='a6-'+name+'-'+j['salt'],budget=budget) for j in jobs0],key=lambda j:(-len(j['messages'][1]['content']),j['pass'],j['job_id']))
    with ThreadPoolExecutor(max_workers=12) as ex:list(ex.map(check,enumerate(g)))
    print(name,len(g),'input verified',flush=True)
    with runner.Telemetry(relay) as tel:
        rows,resumed=runner.run(relay,g,root=dst,log=lambda s:print(name,s,flush=True))
    assert not resumed
    stats0=[stats(a) for a in rows]
    write(dst/'MARKERS.json',stats0)
    write(dst/'DONE.json',dict(arm=name,calls=len(rows),mode=mode,start=start,end=end,suffix=suffix,wall=max(a['completed_at'] for a in rows)-min(a['sent_at'] for a in rows),metrics=tel.summary()))
    write(dst/'TOKENS.json',runner.reasoning_counts(relay,rows))
    print(name,'done',len(rows),'fail',sum(not a['valid'] for a in rows),'max',max([s['end_index'] or 0 for s in stats0]),flush=True)
    if phase=='pre':print(stats0,flush=True)
    return stats0
def subset(c):
    g=group(c)
    ids=sorted(g,key=lambda j:abs(hist[Job(j,None).id][1]-{3:8000,4:5300}[c]))
    return [ids[0],max(g,key=lambda j:hist[Job(j,None).id][0])]
if phase=='pre':
    base='M0/'+mode+'/'
    g=[j for c in (3,4) for j in subset(c)]
    tiny=do(base+'tiny',g,64)
    def good(s):
        return s['valid'] and s['end_index'] is not None and s['end_index']>0 and s['num_end']==1 and (not s['budget'] or s['end_index']<=s['budget'] and (s['end_index']<s['budget']-1 or s['after_end'][:1]==[271]))
    outcomes={'tiny':tiny}
    if all(map(good,tiny)):
        for c,bud in [(3,4096),(3,2048),(4,2048),(4,1024)]:
            name=f'C{c}-{bud}'
            outcomes[name]=do(base+name,subset(c),bud)
    if mode=='sep':
        outcomes['unlimited']=do(base+'unlimited',g,None)
    ok=all(good(s) for cases in outcomes.values() for s in cases) and all(any(s['end_index']>=s['budget']-1 for s in cases) for k,cases in outcomes.items() if k!='unlimited')
    write(R/base/'M0.json',dict(ok=ok,groups=outcomes))
    print('preflight',ok,flush=True)
else:
    assert read(R/'M0'/mode/'M0.json')['ok']
    for f,h in read(R/'FREEZE.json').items():assert sha(R/f)==h
    for c,n in ([(3,0),(4,0)] if mode=='sep' else [])+[(3,4),(3,2),(4,2),(4,1)]:
        result=do('C%d-'%c+(f'{n}K' if n else 'Unlimited'),group(c),n*1024 or None)
        if n:assert all(s['end_index'] is None or s['end_index']<=n*1024+3 for s in result)

