"""Deterministic trajectory adaptation, request construction, rendering and mapping."""
import json,sys,re,hashlib,html,uuid
from pathlib import Path
from collections import Counter
import m2ind as m, rules
from service_backend_m2ind import read,write,digest
from request_m2ind import Job
from plain_request import Job as Plain
from final_stage import extract
from parse import parse
HOME=Path(__file__).resolve().parent.parent
def sha(data):return hashlib.sha256(data).hexdigest()
def save(p,x):
    p.parent.mkdir(exist_ok=True,parents=True)
    if isinstance(x,(bytes,str)):
        tmp=p.with_suffix(p.suffix+'.part')
        tmp.write_bytes(x.encode() if isinstance(x,str) else x)
        tmp.replace(p)
    else:write(p,x)
def files(src):
    if src.is_file():return [src]
    return sorted(p for p in src.rglob('*') if p.is_file() and not p.name.endswith('.part'))
def record(root,stage,ins,outs):
    def snap(seq):
        result={}
        for path in seq:
            if not path.exists():raise FileNotFoundError(path)
            for p in files(path):
                result[str(p.relative_to(root) if p.is_relative_to(root) else p)]=digest(p)
        return result
    save(root/'MANIFESTS'/(stage+'.json'),dict(inputs=snap(ins),outputs=snap(outs)))
def validate(data,q):
    if not isinstance(data,dict) or not isinstance(data.get('needs'),list) or not data['needs']:raise ValueError('missing needs')
    if data.get('question',q)!=q:raise ValueError('question mismatch')
    items=[]
    for i,row in enumerate(data['needs'],1):
        if not isinstance(row,dict) or row.get('id')!=f'C{i}' or not isinstance(row.get('text'),str) or not row['text'].strip():raise ValueError('invalid need '+str(i))
        items.append(dict(id=row['id'],text=row['text'],budget='1/'+str(len(data['needs']))))
    return dict(question=q,needs=items)
def adapt_json(o):
    steps=o['stages']
    if not steps or not o['question'].strip() or not o['stop']:raise ValueError('empty log')
    if o['answer'] is not None and not isinstance(o['answer'],str):raise ValueError('answer')
    t=dict(id=o['id'],question=o['question'],stages=[],final=dict(submitted=o['answer'] is not None,text=o['answer'] or ''),docs={})
    for i,s in enumerate(steps,1):
        if i>1 and s['before']!=steps[i-2]['after']:raise ValueError('two different copies of one generation')
        if not isinstance(s['queries'],list) or not all(isinstance(q,str) for q in s['queries']):raise ValueError('queries')
        docs=[]
        for d in s['documents']:
            did=str(d['id'])
            if not did or not isinstance(d['text'],str):raise ValueError('document')
            first=d.get('first_step',i)
            if first!=i and (not 1<=first<i or d['text'] or not any(a['id']==did for a in t['stages'][first-1]['docs'])):raise ValueError('old document pointer')
            x=dict(id=did,title=d.get('title',''),text=d['text'],first_step=first,new=i==first)
            if first==i and d['text'] and '@' not in did and any(m.sc.doc_key(a)==m.sc.doc_key(did) for a in t['docs']):
                raise ValueError('reopened document needs its actual fragment id')
            docs.append(x);t['docs'].setdefault(did,x)
        t['stages'].append(dict(n=i,pre=s['before'],after=s['after'],queries=s['queries'],query=' ‖ '.join(s['queries']),docs=docs))
    return t
def locations(t,log_sha,meta):
    rows={}
    for i,s in enumerate(t['stages'],1):
        assert i==s['n']
        k=f'S{i}'
        u=m.N.unit_of(t,i)
        rows[k]=dict(c1=k,c2=k,c3=k,c4='Final' if u=='F' else u,after_present=bool(s['after'].strip()))
    return dict(steps=len(rows),input_sha=meta.get('input_sha'),log_sha=log_sha,stop=meta.get('stop'),rows=rows,tail=rows[k]['c4'])
def adapt(root,source,meta=None):
    logs={}
    md=read(meta) if meta else {}
    src=sorted(p for p in source.iterdir() if p.suffix in ('.md','.json'))
    if not src:raise ValueError('no trajectories')
    for p in src:
        if p.suffix=='.json':
            info=read(p);t=adapt_json(info)
        else:
            t=m.sc.parse_traj(p.read_text(encoding='utf8'));info=md.get(p.stem,{})
        k=t['id']
        if not re.fullmatch(r'[\w.-]+',k) or k in ('.','..') or k!=p.stem or k in logs:raise ValueError(k)
        logs[k]=locations(t,digest(p),info)
        save(root/'inputs'/(k+'.json'),t)
    save(root/'LOCATIONS.json',logs)
    record(root,'adapt',src+([meta] if meta else []),[root/'inputs',root/'LOCATIONS.json'])
    return logs
def given(root,source):
    used=[]
    for k in read(root/'LOCATIONS.json'):
        p=source/(k+'.json')
        d=read(p)
        validate({'needs':d['needs']},m.load_traj(root/'inputs',k)['question'])
        save(root/'NEEDS_REF'/p.name,p.read_bytes())
        used.append(p)
    record(root,'needs',used+[root/'inputs'],[root/'NEEDS_REF'])
def specs(root,ps,salt):
    cfg=read(HOME/'CONFIG_M2_V1.json')
    prompts={}
    for name,column in cfg['columns'].items():
        p=HOME/'PROMPTS'/column['prompt']
        assert digest(p)==column['sha256']
        prompts[int(name[1:])]=p.read_bytes().decode()
    jobs={};lookup={};tr={}
    for tid in read(root/'LOCATIONS.json'):
        t=m.load_traj(root/'inputs',tid);tr[tid]=t
        needs=m.load_needs(root/'NEEDS_REF',tid)
        for k in range(1,len(t['stages'])+1):
            for c in range(1,5):
                s=m.make_spec(prompts,t,needs,ps,c,k)
                key=s['job_id'];lookup[ps+'/'+key]=s
                if s['skip']:continue
                if c!=3:
                    user=s['messages'][1]
                    assert user['content'].endswith(m.ASK[c])
                    user['content']=user['content'].removesuffix(m.ASK[c])
                col=cfg['columns'][f'C{c}']
                s.update(salt=salt,think=col['enable_thinking'],budget=col['thinking_token_budget'])
                jobs[key]=s
    return jobs,lookup,tr
def payload(s,n):return (Job if s['think'] else Plain)(s,n).payload(n)
def order(specs,lengths):
    def key(k):
        s=specs[k]
        return rules.schedule(dict(job_id=k,pass_id=s['pass'],input_tokens=lengths[k],request=s))
    return sorted(specs,key=key)
def assemble(root,cfg,lookup,tr,folder):
    z,chains,ledgers=rules.assemble(root,lookup,'pass1',tr,folder,cfg['paths'])
    for k,chain in chains.items():
        save(root/'CHAINS'/(k+'.md'),chain)
        save(root/'LEDGERS'/(k+'.json'),ledgers[k])
    return z
def escape(s):
    return html.escape(s,quote=False).replace('|','&#124;').replace('；','&#65307;').replace('\n','<br>').replace('\r','&#13;')
def pack(entries):return '；'.join(map(escape,entries))
def unpack(cell):return [html.unescape(x.replace('<br>','\n')) for x in cell.split('；')]
def table(q,needs,rows,log,end):
    out=['## 原题','',q,'','## 原题信息需求','','| 编号 | 需求 |','|---|---|']
    for x in needs['needs']:out.append('| '+escape(x['id'])+' | '+escape(x['text'])+' |')
    out+=['','## 四列思维链','','第四列在展示行内对应本次返回后的思考，实际生成归属见括号。','',
          '| 次 | 为什么准备这样搜 | 实际搜了什么 → 在追什么 | 搜索得到了什么 | 怎样理解这次返回 |','|---|---|---|---|---|']
    start=len(out);tails=[]
    assert len(rows)==len(log['rows'])
    for i,cols in enumerate(rows,1):
        u=log['rows'][f'S{i}']['c4']
        suffix='（'+('F' if u=='Final' else u or '无后续生成')+'）'
        tails.append(suffix)
        out.append('| S'+str(i)+' | '+' | '.join(pack(x) for x in cols)+suffix+' |')
    out+=['','## 终局','',end]
    body='\n'.join(out)
    # Re-read final table by line and ordinal, preserving even identical duplicate lines.
    actual=body.split('\n')[start:start+len(rows)]
    seen=[];want=[]
    for i,(line,cols,suffix) in enumerate(zip(actual,rows,tails,strict=True),1):
        fields=line[2:-2].split(' | ')
        assert fields[0]==f'S{i}' and len(fields)==5 and fields[-1].endswith(suffix)
        fields[-1]=fields[-1].removesuffix(suffix)
        for c,(field,items) in enumerate(zip(fields[1:],cols,strict=True),1):
            seen.extend((i,c,j,v) for j,v in enumerate(unpack(field)))
            want.extend((i,c,j,v) for j,v in enumerate(items))
    assert want==seen and body.endswith('\n## 终局\n\n'+end)
    return body,dict(stages=len(rows),items=len(want),missing=0,duplicates=0,items_sha256=sha(json.dumps(want,ensure_ascii=False).encode()),terminal_sha256=sha(end.encode()))
def render(root):
    checks={}
    for k,log in read(root/'LOCATIONS.json').items():
        t=m.load_traj(root/'inputs',k)
        needs=m.load_needs(root/'NEEDS_REF',k)
        chain=(root/'CHAINS'/(k+'.md')).read_bytes().decode()
        # Match the exact headings emitted by the frozen chain writer.
        raw,end=chain.rsplit('\n## 结束\n\n',1)
        end=end.rsplit('\n## 证据与认知账本（',1)[0]
        rows=[]
        stages=re.split(r'(?m)^## 第 \d+ 个 Stage\n\n',raw)[1:]
        assert len(stages)==log['steps']
        for i,s in enumerate(stages,1):
            cols=re.split(r'(?m)^### 第[一二三四]列：[^\n]*\n\n',s)
            assert len(cols)==5 and not cols[0]
            row=[]
            for j,col in enumerate(cols[1:],1):
                # One blank line separates the heading blocks. Retain other whitespace.
                x=col.removesuffix('\n\n' if j<4 or i<len(stages) else '\n')
                items=x.split('\n') if '\n\n' not in x else re.split(r'(?<!\n)\n(?!\n)',x)
                assert '\n'.join(items)==x
                row.append(items)
            rows.append(row)
        verified=0
        for i,cols in enumerate(rows,1):
            for j,items in enumerate(cols,1):
                src=root/'run/RAW_M2IND/pass1'/k/f'S{i:02d}_c{j}.json'
                if src.exists():
                    raw=read(src)['content']
                    cell='\n'.join(items)
                    assert raw.strip() in cell and (j!=3 or raw in chain),(k,i,j)
                    verified+=1
            for query in t['stages'][i-1]['queries']:
                assert query in '\n'.join(cols[1])
        body,checks[k]=table(t['question'],needs,rows,log,end)
        checks[k]['raw_bodies']=verified
        save(root/'RENDERED'/(k+'.md'),body)
    save(root/'COVERAGE.json',checks)
    record(root,'render',[root/p for p in ['inputs','LOCATIONS.json','CHAINS','NEEDS_REF']],[root/'RENDERED',root/'COVERAGE.json'])
def mapped(body,key,log):
    analysis,compatible,obj,conv=extract(body,log)
    obj.update(key=key,output_sha256=sha(body.encode()),log_sha256=log['log_sha'],compatible_sha256=sha(compatible.encode()))
    invalid={x['original_line'] for x in conv['issues'] if x['code']=='invalid_type'}
    bad=analysis['summary']['unparsed']
    return obj,dict(invalid=len(invalid),failed=len(set(bad)-invalid),
        unmapped=sum(not x['location']['unit'] for x in obj['events']),
        unmapped_state=sum(not x['location']['unit'] for x in obj['states'] if x['original_cells'][0]=='STATE'),
        unparsed=[dict(line=i,raw=body.splitlines()[i-1],kind='invalid' if i in invalid else 'failed') for i in bad],
        locations=[dict(line=x['original_line'],place=x['location']['raw'],kind=x['original_cells'][0]) for x in obj['events']+obj['states'] if not x['location']['unit'] and x['original_cells'][0] in ('P-ret','P-use','E','O','W','STATE')])
def mapping(root,cfg):
    results={}
    for g in cfg['judge']:
        stats=Counter();issues={}
        for k,log in read(root/'LOCATIONS.json').items():
            body=(root/'OUTPUTS'/g/(k+'.md')).read_bytes().decode()
            obj,checks=mapped(body,k,log)
            save(root/'MAPPED_OUTPUTS'/g/(k+'.json'),obj)
            stats.update(x['original_cells'][0] for x in obj['events'])
            stats['STATE']+=sum(x['original_cells'][0]=='STATE' for x in obj['states'])
            stats.update({n:v for n,v in checks.items() if isinstance(v,int)})
            issues[k]=checks
        results[g]=dict(counts=stats,issues=issues)
    save(root/'EVENTS.json',results)
    record(root,'map',[root/'LOCATIONS.json']+[root/'OUTPUTS'/g for g in cfg['judge']],[root/'EVENTS.json',root/'MAPPED_OUTPUTS'])
