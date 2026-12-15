"""LedgerCredit fast tests. This worker never starts or stops inference servers."""
import argparse, concurrent.futures as cf, fcntl, json, os, re, statistics, subprocess
import tarfile, time, uuid, hashlib, shlex
from pathlib import Path
from urllib.request import build_opener, ProxyHandler
from importlib.metadata import version
from service_backend_m2ind import Relay, read, metrics, Sampler
import service_backend_m2ind as backend
from pipeline import save, mapped
from audit import inspect
from post import parse as evidence
from attach import attach
from parse5 import cog
from parse import parse as events

ROOT=Path(__file__).resolve().parents[1]
MODEL="Qwen3.8-27B"
CTX=98304
def require(ok,why):
    if not ok: raise ValueError(why)

def safe(name,data):
    require(not Path(name).is_absolute() and '..' not in Path(name).parts and len(data)<50000000,name)
    terms=[b'sk'+b'-',b'hf'+b'_',b'ghp'+b'_',b'github'+b'_pat_',b'api'+b'_key',b'Authorization'+b': Bearer',b'PRIVATE '+b'KEY-----']
    require(not any(t in data for t in terms),'secret scan failed: '+name)

def checkname(s):
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,95}',s),'invalid name')
    return s

def salts(groups):
    require(groups and len(groups)==len(set(groups)),'empty or duplicate group')
    return {checkname(g):uuid.uuid4().hex for g in groups}

def template(think,budget):
    args=dict(enable_thinking=think)
    if budget is not None:
        require(think and type(budget) is int and budget>=0,'budget requires thinking on')
        args['thinking_token_budget']=budget
    return args

def payload(system,question,n,salt,think,budget):
    kw=template(think,budget)
    require(0<n<CTX and (budget is None or n+budget+2<CTX),'invalid input or budget')
    p=dict(model=MODEL,messages=[dict(role='system',content=system),dict(role='user',content=question)],
           temperature=.6,top_p=.95,cache_salt=salt,return_token_ids=True,chat_template_kwargs=kw,max_tokens=CTX-n)
    # vLLM 0.19.1 reads the top-level field for SamplingParams.
    if budget is not None:p['thinking_token_budget']=budget
    return p

def issues(text,think,budget,marker,used,long):
    flags=[]
    if not text.strip():flags.append('empty')
    if long:flags.append('length')
    if marker:flags.append('marker')
    if not think and used:flags.append('unexpected_thinking')
    if budget is not None and used>budget:flags.append('over_budget')
    return flags

def health(service):
    ready=service/'runtime/READY_MODELS_M2IND.json'
    if not ready.is_file() or (service/'STOP_M2IND').exists() or (service/'runtime/GPU_IDLE_M2IND_SERVICE.json').exists():
        raise RuntimeError('No active resident service. No automatic start.')
    meta=read(ready)
    require(meta['job']==os.environ.get('SLURM_JOB_ID')=='214928','wrong allocation')
    require(meta['tp']==2 and version('vllm')=='0.19.1','unexpected service')
    urls=[r['url'].removesuffix('/v1') for r in meta['replicas']]
    require(len(set(urls))==len(urls)==2,'two replicas required')
    info=[]
    opener=build_opener(ProxyHandler({}))
    for i,url in enumerate(urls):
        require(re.fullmatch(r'http://127\.0\.0\.1:\d+',url),'nonlocal endpoint')
        args=shlex.split((service/f'runtime/replica-{i}/launch.txt').read_text())
        def flag(k):return args[args.index('--'+k)+1]
        require(flag('tensor-parallel-size')=='2' and flag('max-cudagraph-capture-size')=='512'
                and '--enable-prefix-caching' in args and flag('max-model-len')==str(CTX)
                and json.loads(flag('speculative-config'))==dict(method='qwen3_5_mtp',num_speculative_tokens=2),'launch mismatch')
        with opener.open(url+'/health',timeout=5) as f:code=f.status
        with opener.open(url+'/v1/models',timeout=5) as f:models=json.load(f)['data']
        require(code==200 and any(r['id']==MODEL and r['max_model_len']==CTX for r in models),'unhealthy service')
        info.append(dict(url=url+'/v1',health=code,model=MODEL))
    backend.ENDPOINTS[:]=urls
    backend.kv_gib[:]=[None,None]
    if 'num_preemptions_total' not in backend.METRICS:backend.METRICS+=('num_preemptions_total',)
    state=metrics(Relay())
    require(all(s['num_requests_running']==s['num_requests_waiting']==0 for s in state),'resident busy')
    cards=','.join(x.split(',')[0].strip() for x in (service/'runtime/GPU_BEFORE.csv').read_text().splitlines())
    gpu=subprocess.check_output(['nvidia-smi','--id='+cards,'--query-gpu=index,memory.used','--format=csv,noheader,nounits'],text=True)
    memory=dict(tuple(map(int,l.split(','))) for l in gpu.splitlines())
    require(len(memory)==4 and min(memory.values())>0,'missing GPU')
    return dict(job=meta['job'],step=meta['step'],replicas=info,memory_MiB=memory)

def user(stage,row):
    if stage=='needs':v=row.get('question')
    else:
        v=row.get('user')
        if v is None:
            msg=row.get('request',row).get('messages',[])
            values=[m['content'] for m in msg if m['role']=='user']
            require(len(values)==1,'expected one user message')
            v=values[0]
    require(isinstance(v,str) and v.strip(),'empty or missing user')
    return v

def parse(stage,body,row):
    if stage=='needs':
        a=inspect(body,row['user'])
        return dict(ok=a['format_ok'],data=a)
    errors=[]
    if stage=='m3':
        if row.get('location_log') and row.get('width',9)==9:
            data,check=mapped(body,row['key'],row['location_log'])
            errors=check['unparsed']+check['locations']
        else:
            data=events(body,row.get('width',9))
            errors=data['invalid']+data['failed']
            if not any(data[k] for k in ('headers','events','states','placeholders')):errors.append('no_table')
    elif stage=='m2':
        col=row['column'];k=row.get('stage',1)
        if col==3:
            items,errors,none=evidence(k,body,list(map(str,row.get('doc_ids',[]))))
            data=dict(items=items,no_info=none)
        elif col==4:data,errors=cog(body,k,row.get('position','T'+str(k)),row.get('key','output'))
        elif col==2 and row.get('queries'):
            data,strict,errors=attach(row['queries'],body)
            data=dict(items=data,strict=strict)
        elif col in (1,2):data=dict(text=body,lines=body.splitlines())
        else:raise ValueError('column required')
    else:raise ValueError('unknown stage')
    return dict(ok=bool(body.strip()) and not errors,data=data,errors=errors)


def records(a):
    p=Path(a.inputs)
    files=sorted(x for x in p.iterdir() if x.suffix in ('.json','.md','.txt')) if p.is_dir() else [p]
    rows={}
    for f in files:
        key=checkname(f.stem)
        require(key not in rows,'duplicate key')
        if f.suffix=='.json':r=read(f)
        else:r={'question' if a.stage=='needs' else 'user':f.read_bytes().decode()}
        r.update(key=key,user=user(a.stage,r))
        if a.stage=='m2':
            if a.column:r['column']=a.column
            require(r.get('column') in (1,2,3,4),'specify M2 column')
        if a.width:r['width']=a.width
        safe(key,r['user'].encode())
        rows[key]=r
    require(rows,'no inputs')
    return rows

def response(raw,req):
    ch=raw['choices'][0]
    msg=ch['message']
    body=msg.get('content') or ''
    ids=ch.get('token_ids') or []
    think=req['chat_template_kwargs']['enable_thinking']
    reason=msg.get('reasoning') or msg.get('reasoning_content') or ''
    n=ids.count(248069)
    tokens=raw['usage']['completion_tokens']
    used=ids.index(248069) if n else tokens if think or reason else 0
    flags=issues(body,think,req.get('thinking_token_budget'),n!=int(think),used,ch['finish_reason']=='length')
    if ch['finish_reason'] not in ('stop','length'):flags.append('stop_reason')
    if len(ids)!=tokens:flags.append('ids')
    if raw['usage']['prompt_tokens']+req['max_tokens']!=CTX:flags.append('input_size')
    return body,dict(input=raw['usage']['prompt_tokens'],completion=tokens,thinking=used,flags=flags)

def run(a,out,service):
    start_info=health(service)
    print('Ready',start_info,flush=True)
    groups=salts(a.groups)
    think=a.thinking=='on'
    kw=template(think,a.budget)
    systems={g:Path(a.system[g]).read_bytes() for g in groups}
    for g,b in systems.items():safe(g,b)
    rows=records(a)
    jobs=[(g,k,i%2) for i,k in enumerate(rows) for g in groups]
    relay=Relay()
    def prepare(job):
        g,k,i=job
        prompt=systems[g].decode('utf8')
        think=a.thinking_by_group[g]
        kw=template(think,a.budget)
        msg=payload(prompt,rows[k]['user'],1,groups[g],think,a.budget)['messages']
        n=relay.request(backend.ENDPOINTS[i]+'/tokenize',dict(model=MODEL,messages=msg,
             add_generation_prompt=True,chat_template_kwargs=kw),timeout=180)['count']
        req=payload(prompt,rows[k]['user'],n,groups[g],think,a.budget)
        if a.compare:
            old=read(Path(a.compare)/(k+'.json'))
            require(old['cache_salt']!=groups[g] and dict(old,cache_salt=groups[g])==req,'comparison failed '+k)
        return req
    with cf.ThreadPoolExecutor(max_workers=min(20,len(jobs))) as pool:
        requests=list(pool.map(prepare,jobs))
    validate_batch(jobs,requests,groups)
    print('Checked',len(jobs),'requests',flush=True)
    out.mkdir(parents=True,exist_ok=False)
    for g,b in systems.items():save(out/Path(a.system[g]).name,b)
    save(out/'CONFIG.json',dict(args=vars(a),groups=groups,model=MODEL,context=CTX,temperature=.6,
      top_p=.95,vllm='0.19.1',mtp=2,tp=2,graph=512,prefix_cache=True,health=start_info,
      sha256={g:hashlib.sha256(b).hexdigest() for g,b in systems.items()},matched_except_salt=len(jobs) if a.compare else None))
    for (g,k,i),req in zip(jobs,requests):
        save(out/'REQUESTS'/g/(k+'.json'),req)
    def send(pair):
        (g,k,i),req=pair
        start=time.monotonic()
        raw=relay.request(backend.ENDPOINTS[i]+'/v1/chat/completions',req,timeout=None)
        end=time.monotonic()
        save(out/'RAW'/g/(k+'.json'),dict(request=req,raw_response=raw,replica=i,elapsed=end-start))
        return start,end
    with Sampler(relay) as monitor, cf.ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        times=list(pool.map(send,zip(jobs,requests)))
    wall=max(t[1] for t in times)-min(t[0] for t in times)
    results=[]
    for (g,k,i),req in zip(jobs,requests):
        raw=read(out/'RAW'/g/(k+'.json'))
        require(req==raw['request']==read(out/'REQUESTS'/g/(k+'.json')),'saved mismatch')
        body,info=response(raw['raw_response'],req)
        try:parsed=parse(a.stage,body,rows[k])
        except Exception as ex:parsed=dict(ok=False,errors=[str(ex)])
        save(out/'PARSED'/g/(k+'.json'),parsed)
        results.append(dict(group=g,key=k,elapsed=raw['elapsed'],parsed=parsed['ok'],
          items=len(parsed.get('data',{}).get('items',[])) if a.stage=='needs' else None,**info))
    summary=monitor.summary()
    pre='num_preemptions_total'
    summary['preemptions']=sum(y.get(pre,0)-x.get(pre,0) for x,y in zip(monitor.before,monitor.after))
    good=sum(x['parsed'] and not x['flags'] for x in results)
    print('returned',len(results),'ok',good,'wall',round(wall,3),summary,flush=True)
    save(out/'STATS.json',dict(wall_seconds=wall,ok=good,requests=results,metrics=summary))
    lines=[f"{a.stage} 快测完成，{good}/{len(results)} 份通过结构和生成检查，整批耗时 {wall:.2f} 秒。","",
           '| 组 | 请求 | 解析通过 | 输入 token | 生成 token | 思考 token | 中位耗时（秒） | 生成异常 |',
           '|---|---:|---:|---:|---:|---:|---:|---:|']
    for g in groups:
        rr=[x for x in results if x['group']==g]
        nums=[sum(x[t] for x in rr) for t in ('parsed','input','completion','thinking')]
        lines.append('| '+' | '.join(map(str,[g,len(rr),*nums,round(statistics.median(x['elapsed'] for x in rr),3),sum(bool(x['flags']) for x in rr)]))+' |')
    if a.stage=='needs':lines+=['',f"需求条数共 {sum(x['items'] for x in results)} 条。"]
    if a.compare:lines+=['',f'除独立缓存盐外，{len(results)} 份请求与 {Path(a.compare).name} 的全部字段一致。']
    lines+=['',f"服务作业步 {start_info['job']}.{start_info['step']}，双 TP2，MTP 2，两个副本健康检查均返回 200。服务保留。",
            '',"MTP 下思考预算可能超限，按实际结束标记计数，超限标为 over_budget。未改写响应，未做语义评估。",
            '',"[配置](CONFIG.json) · [逐条统计](STATS.json) · [快测说明](README.md) · [原始响应](RAW/) · [解析](PARSED/)"]
    save(out/'REPORT.md','\n'.join(lines)+'\n')

def package(out):
    import shutil
    conf=read(out/'CONFIG.json')
    require(conf['args']['name']==out.name and (out/'REPORT.md').is_file(),'incomplete result')
    for p in [ROOT/'audit.py',ROOT/'README.md',ROOT/'QUICK_TESTS.log',*ROOT.glob('ledgercredit/*.py'),*ROOT.glob('tests/*.py')]:
        dest=out/p.relative_to(ROOT)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dest)
    if conf['args']['stage']=='needs':
        for p in sorted((out/'REQUESTS'/next(iter(conf['groups']))).glob('*.json')):
            save(out/'inputs'/p.name,{'question':read(p)['messages'][1]['content']})
    manifest=[]
    for p in sorted(out.rglob('*')):
        if p.is_dir() or p==out/'SHA256SUMS':continue
        d=p.read_bytes()
        n=p.relative_to(out).as_posix()
        safe(n,d)
        manifest.append(hashlib.sha256(d).hexdigest()+'  '+n+'\n')
    save(out/'SHA256SUMS',''.join(manifest))
    tmp=out.with_suffix('.part')
    with tarfile.open(tmp,'w') as tar:
        for p in sorted(out.rglob('*')):
            if p.is_file():tar.add(p,p.relative_to(out).as_posix())
    tmp.replace(out.with_suffix('.tar'))
    print('scan clean',len(manifest)+1,flush=True)

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--name',required=True,type=checkname)
    p.add_argument('--stage',choices=['needs','m2','m3'],required=True)
    p.add_argument('--groups',nargs='+',required=True)
    p.add_argument('--inputs',required=True)
    p.add_argument('--system',required=True)
    p.add_argument('--thinking',choices=['on','off'],required=True)
    p.add_argument('--budget',type=int)
    p.add_argument('--compare')
    p.add_argument('--column',choices=[1,2,3,4],type=int)
    p.add_argument('--width',choices=[6,9],type=int)
    a=p.parse_args()
    out=ROOT/'runs'/a.name
    require(not out.exists(),'name already used, no overwrite')
    with (ROOT/'quick.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        run(a,out,ROOT/'resident')
        package(out)

if __name__=='__main__':
    main()
