import re,sys,hashlib,json,os,csv,io,tarfile,collections,shutil
from pathlib import Path
from collections import Counter,defaultdict
root=Path(__file__).resolve().parent
arm=sys.argv[1]
d=root/arm
base=root.parent/'chain-local-m2ind-20261212'
sys.path.insert(0,str(d if d.is_dir() else root/'A'))
import m2ind as M
def rd(p):
    return json.loads(p.read_bytes())
def dump(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')
def cost(p):
    tok={(r['call_id'],r['attempt']):r for r in rd(p/'REASONING_TOKENS.json')}
    out=defaultdict(Counter)
    files=sorted((p/'RAW_M2IND').rglob('*.json'))
    events=[]
    ids=set()
    isnew=p!=base
    if isnew:
        budgets={(x['pass_id'],x['job']):x for x in rd(p/'BUDGETS.json')}
        jobs={(x['pass'],x['job_id']):x for x in map(json.loads,(p/'JOBS.jsonl').read_text().splitlines()) if not x['skip']}
        assert len(files)==len(jobs)==len(budgets)
    for f in files:
        r=rd(f)
        key=(r['pass_id'],r['tid'])
        v=out[key]
        v.update(dict(calls=1,valid=int(r['valid']),retries=r['retries'],failed=int(not r['valid']),seconds=r['elapsed']))
        if isnew:
            pair=(key[0],r['job_id'])
            spec=jobs[pair]
            req=r['request']
            assert spec['messages']==req['messages'] and req['cache_salt']==spec['salt']
            assert req['chat_template_kwargs']=={'enable_thinking':False}
            assert req['top_p']==.95 and req['temperature']==.6 and req['model']=='Qwen3.8-27B'
            assert req['max_tokens']==budgets[pair]['output_space']
        for a in r['attempts']:
            t=tok.pop((r['call_id'],a['attempt']))
            u=a['usage']
            if isnew and 'raw_response' in a:
                assert u['prompt_tokens']==budgets[pair]['input_tokens']
                assert a['content']==a['raw_response']['choices'][0]['message'].get('content')
                rid=a['raw_response']['id']
                assert rid not in ids
                ids.add(rid)
            c=dict(attempts=1,input=u.get('prompt_tokens',0),output=u.get('completion_tokens',0),thinking=t['reasoning_tokens'] or 0,body=t['content_tokens'] or 0,unmetered=int(t['content_tokens']==None or t['reasoning_tokens']==None),truncated=int(a['finish_reason']=='length'),empty=int(not (a.get('content') or '').strip()))
            v.update(c)
            if a['reasons'] or r['retries'] or c['truncated'] or c['empty']:
                events.append(dict(call_id=r['call_id'],attempt=a['attempt'],reasons=a['reasons'],finish=a['finish_reason'],elapsed=a['elapsed'],cost=c))
    assert not tok
    total=Counter()
    for v in out.values():total.update(v)
    total['wall']=rd(p/'DONE.json')['wall'] if isnew else rd(p/'RUN_DONE.json')['formal_wall_seconds']
    return total,out,events
if arm=='baseline':
    print(cost(base)[0]);sys.exit()
stage=re.compile(r'(?im)^[ \t#*]*第\s*(\d+)\s*个?\s*Stage\b[^\n]*$')
column=re.compile(r'(?m)^[ \t#*]*第\s*([一二三四1234])\s*列[^\n]*$')
def split_full(tid,n,raw):
    s=raw.get('content') or ''
    other=list(re.finditer(r'(?im)^##[ \t]+(?:Final\b|Partial\b|正式作答|末尾未完成)[^\n]*$',s))
    idx=list(stage.finditer(s))
    seen=[int(i[1]) for i in idx]
    order={}
    fields=defaultdict(list)
    for z,m in enumerate(idx):
        k=int(m[1])
        end=idx[z+1].start() if z+1<len(idx) else len(s)
        end=min([end]+[x.start() for x in other if m.end()<=x.start()<end])
        body=s[m.end():end]
        hdr=list(column.finditer(body))
        order[str(k)]=[]
        for j,h in enumerate(hdr):
            c='一二三四1234'.index(h[1])%4+1
            order[str(k)].append(c)
            text=body[h.end():hdr[j+1].start() if j+1<len(hdr) else len(body)].strip()
            fields[k,c].append(text)
    res={}
    errors=[]
    for k in range(1,n+1):
        for c in range(1,5):
            parts=fields[k,c]
            ok=seen.count(k)==1 and len(parts)==1 and bool(parts[0])
            if not ok:errors.append(dict(k=k,c=c,stage_count=seen.count(k),column_count=len(parts),nonempty=sum(bool(x) for x in parts)))
            res[f'{tid}/S{k:02d}_c{c}']=dict(valid=ok and raw['valid'],skip=False,missing=not ok,content=parts[0] if ok else None,finish_reason=raw['finish_reason'])
    return res,dict(headings=seen,columns=order,additional_sections=[m[0] for m in other],extra_numbered=[k for k in seen if k>n or k<1],order_ok=not other and seen==list(range(1,n+1)) and all(v==[1,2,3,4] for v in order.values()),errors=errors)
if arm=='test':
    toy=dict(content='## 第 1 个 Stage\n'+''.join('### '+M.COL_NAMES[c]+'\ntext\n' for c in range(1,5)),valid=True,finish_reason='stop')
    assert split_full('t',1,toy)[1]['order_ok']
    assert len(split_full('t',2,toy)[1]['errors'])==4
    assert len(split_full('t',1,dict(toy,content=toy['content']*2))[1]['errors'])==4
    print('parser tests passed');sys.exit()

name={'A':'M2IND-N','B':'M2FULL-N'}[arm]
cfg=rd(d/'CONFIG.json')
for f,h in cfg['files'].items():assert hashlib.sha256((d/f).read_bytes()).hexdigest()==h
total,costs,events=cost(d)
old,_,_=cost(base)
jobs=list(map(json.loads,(d/'JOBS.jsonl').read_text().splitlines()))
tot=Counter()
quotes=defaultdict(Counter)
report={}
issues=[]
locs=[]
scoped=defaultdict(Counter)
for ps in ('pass1','pass2'):
    for tid in M.CASES:
        tr=M.load_traj(d/'inputs',tid)
        needs=M.load_needs(d/'NEEDS_REF',tid)
        n=len(tr['stages'])
        jid=f'{ps}/{tid}'
        extra={}
        if arm=='A':
            res=M.load_results([j for j in jobs if j['pass']==ps and j['tid']==tid],d/'RAW_M2IND')
        else:
            res,extra=split_full(tid,n,rd(d/'RAW_M2IND'/ps/(tid+'.json')))
            tot['bad_layouts']+=int(not extra['order_ok'] or bool(extra['errors']))
            tot['extra_numbered']+=len(extra['extra_numbered'])
            tot['additional_sections']+=len(extra['additional_sections'])
            if not extra['order_ok'] or extra['errors']:issues.append(dict(id=jid,reason='stage_or_column_structure',details=extra,cost=costs[ps,tid]))
        led=M.build(tr,needs,res)
        out=M.check_one(tr,res,led)
        chain=M.render_chain(tr,needs,res,led,ps).replace('M2 独立片段四列思维链',name+' 四列思维链',1)
        if arm=='B' and (not extra['order_ok'] or extra['errors'] or out['invalid']):
            chain+='\n## 未拆分的整条原始输出（结构异常时保留）\n\n'+(rd(d/'RAW_M2IND'/ps/(tid+'.json'))['content'] or '')+'\n'
        target=d/'CHAINS'/ps
        target.mkdir(parents=True,exist_ok=True)
        (target/(tid+'.md')).write_text(chain)
        dump(d/'LEDGERS'/ps/(tid+'.json'),led.to_json())
        complete=0
        qs=0
        badst=[]
        for k,st in enumerate(tr['stages'],1):
            if all((r['skip'] or r['valid']) for r in [res[f'{tid}/S{k:02d}_c{c}'] for c in range(1,5)]):complete+=1
            else:badst.append(k)
            for i,q in enumerate(st['queries'],1):
                assert f'- 工具调用 {i}：'+chr(96)+q+chr(96) in chain
                qs+=1
        assert len(re.findall(r'^## 第 \d+ 个 Stage$',chain,flags=re.M))>=n
        out.update(stages_complete=complete,stages=n,queries_preserved=qs,incomplete_stages=badst,structure=extra)
        for group,records,c in [('evidence',led.evidence,3),('cognition',led.cognition,4),('no_info',led.no_info,3)]:
            for rec in records:
                if rec.get('parsed'):continue
                k=rec['stage']
                call=jid+(f'/S{k:02d}_c{c}' if arm=='A' else '')
                raw=rd(d/'RAW_M2IND'/(call+'.json'))
                issues.append(dict(id=call,stage=k,column=c,reason='short_without_fields_no_info' if group=='no_info' else 'no_recognized_ledger_fields',record=rec.get('id'),request_usage=raw['usage'],request_seconds=raw['elapsed']))
        seg=M.N.segments(tr)
        for col,records,field in [(3,led.evidence,'对应原文片段'),(4,led.cognition,'对应思考原话')]:
            for rec in records:
                k=rec['stage']
                if not rec['parsed']:continue
                val=rec['fields'].get(field)
                frags=M._quotes(val)
                host=M.fragment(tr,3,k)[0] if col==3 else seg[f'T{k}']
                for q in frags or [None]:
                    m=M.sc.found_in(q,host) if q else None
                    tag=(m or 'not_found') if q else 'no_extracted_quote'
                    detail=dict(trajectory=jid,stage=k,column=col,record=rec['id'],source=f'O{k}' if col==3 else f'T{k}',match=tag)
                    if q:
                        detail['quote']=q
                        detail['literal']=q in host
                        if col==4 and k==n and tr['final']['submitted']:
                            detail['final_separate']=M.sc.found_in(q,tr['final']['text']) or 'not_found'
                    locs.append(detail)
                    scoped[col][tag]+=1
        for key,v in out.items():
            if type(v)==int:tot[key]+=v
            if key in ('col3_quotes','col4_quotes','col3_doc_ids'):quotes[key].update(v)
            if key in ('invalid','skipped','missing'):tot[key]+=len(v)
        report[jid]=dict(cost=costs[ps,tid],checks=out)
assert tot['stages']==346 and len(report)==40
assert total['calls']==(1374 if arm=='A' else 40)
if arm=='B':assert total['attempts']==40
done=rd(d/'DONE.json')
dump(d/'QUOTE_INDEX.json',locs)
dump(d/'CHECKS.json',dict(scoped=scoped,arm=name,total=total,baseline=old,stages=tot,quotes=quotes,per_trajectory=report))
dump(d/'EXCEPTIONS.json',dict(requests=events,structure_and_ledger=issues))
print(name,total,tot,dict(quotes))
budget=rd(d/'BUDGETS.json')
smoke=rd(d/'SMOKE.json')
def row(label,t):
    return '|'+label+'|'+ '|'.join(format(t[k],',') for k in ('calls','attempts','input','thinking','body','output'))+f"|{t['wall']:.2f}|"
lines=[
f'# {name} 运行报告','',
'20 条 NEW20C，每遍 173 个 Stage，独立运行两遍。未使用参考链或其他模型维护账本，未运行训练。','',
'## 运行消耗','',
'|配置|正式任务|实际请求|输入 token|思考 token|正文 token|生成总 token|墙钟秒|',
'|---|---:|---:|---:|---:|---:|---:|---:|',
row('[M2IND 基准](https://github.com/slyfeness/ledgercredit-private-review/tree/'+cfg['base_commit']+'/experiments/chain-local-m2ind-20261212)',old),row(name,total),'',
f"本组用时比基准减少 {1-total['wall']/old['wall']:.2%}，输入和生成合计减少 {1-(total['input']+total['output'])/(old['input']+old['output']):.2%}。两组方案依次使用同一套双 TP2 服务，整轨迹方案同时改变了提示词和输入范围。",'',
'正式时间从首次请求开始至最后回执完成，含排队、分词及重试，剔除模型初始化、预检、工程样例与事后核对。下表按单条累加的请求秒数有并发重叠。生成总量采用服务 usage，分项优先使用服务细目，否则原样按同模型重新分词，特殊符号和分词边界可能产生差值。','',
f"作业 {done['job']}.{done['step']}，本组 UTC {done['start']} 至 {done['end']}。Qwen3.8-27B，BF16，双 TP2，MTP 2，图上限 512，上下文 98,304，温度 0.6，top_p 0.95，每副本并发 16。每次 max_tokens 为上下文余额，最小可用输出空间 {min(b['output_space'] for b in budget):,}。",'',
f"每份请求均显式设置 enable_thinking=false。预检核对 {len(budget)} 份实际模板的助手起始 token，均已有空且闭合的思考块，正式响应异常思考 {done['unexpected_thinking']} 次。保留 Agent 原始思考。额外工程样例 1 次，输入 {smoke['response']['usage']['prompt_tokens']}，生成 {smoke['response']['usage']['completion_tokens']}，详见 [SMOKE.json](SMOKE.json)。",'',
'## 结构与账本','',
('按冻结片段构造器重建并对齐全部 1,384 个位置。缓存盐和原请求一致，使用新服务，不复用生成结果。关思考后空 reasoning 不触发重试。' if arm=='A' else '每条每遍只调用一次。T0、Qk、Ok、Tk 按时序排列，末尾分别标明 Final 或 Partial。标题仅用于拆分，不用模型补全缺项。'), '',
f"有效请求 {total['valid']}/{total['calls']}，重试 {total['retries']}，失败 {total['failed']}，空输出 {total['empty']}，截断 {total['truncated']}，缺 token 统计 {total['unmetered']}。",'',
f"结构齐全 {tot['stages_complete']}/{tot['stages']} 步，含程序注明的空片段 {tot['skipped']} 列。缺列 {tot['missing']}，无效列 {tot['invalid']}。逐条核对原始查询，留存 {tot['queries_preserved']}/{tot['queries_preserved']} 次。",'',
f"第三列材料 {tot['evidence_records']} 条，未按字段拆分 {tot['evidence_unparsed']} 条，需求未明确 {tot['evidence_need_unclear']} 条。第四列认知 {tot['cognition_records']} 条，未按字段拆分 {tot['cognition_unparsed']} 条，需求未明确 {tot['cognition_need_unclear']} 条。另存无结构短材料 {tot['col3_no_info']} 处、仍未知 {tot['unknown_records']} 处。",'',
'|引文来源|精确|近似|未匹配|','|---|---:|---:|---:|']
if arm=='B':
    qhead=lines[-2:];del lines[-2:]
    lines.extend(['',f"另有 {tot['bad_layouts']} 份输出的标题、数量或顺序与预期不完全一致，含超出真实步号范围的标题 {tot['extra_numbered']} 个、单列 Final 或 Partial 等区段 {tot['additional_sections']} 个。只按明确的真实步号和列标题建账，多出的段落不拼入末步，异常输出全文附在对应链末尾。",''])
    lines.extend([f"- {j}　预期 {r['checks']['stages']} 步，识别步号 {r['checks']['structure']['headings']}，未齐全步号 {r['checks']['incomplete_stages']}，额外单列区段 {len(r['checks']['structure']['additional_sections'])} 个。" for j,r in report.items() if not r['checks']['structure']['order_ok'] or r['checks']['structure']['errors']])
    lines.extend(['']+qhead)
    other=rd(root/'A'/'CHECKS.json')['total']
    lines.insert(9,row('[M2IND-N](https://github.com/slyfeness/ledgercredit-private-review/blob/2c54d6477eb563ffa7bde5d6211e3684055af842/experiments/chain-local-m2ind-n-20261212/REPORT.md)',other))
    lines.insert(12,f"相对同样关闭思考的 M2IND-N，正式请求数变化 {total['attempts']/other['attempts']-1:+.2%}，输入量变化 {total['input']/other['input']-1:+.2%}，生成总量变化 {total['output']/other['output']-1:+.2%}，总 token 变化 {(total['input']+total['output'])/(other['input']+other['output'])-1:+.2%}，正式用时变化 {total['wall']/other['wall']-1:+.2%}。")
    lines.insert(13,'')
for key,label in [('col3_quotes','第三列'),('col4_quotes','第四列')]:
    x=quotes[key]
    lines.append(f"|{label}|{x['exact']}|{x['near']}|{x['not_found']}|")
lines.extend(['','另附 [逐条原片段索引](QUOTE_INDEX.json)，第三列按实际发送的 Ok 含标题，第四列只按 Tk，正式答案分开列。以下为精确、近似、未匹配及未抽到可核对引文的记录数。前 3 项按引文计，最后一项按账本记录计。',''])
for c in (3,4):
    v=scoped[c]
    lines.append(f"- 第 {c} 列　{v['exact']} / {v['near']} / {v['not_found']} / {v['no_extracted_quote']}")
lines.extend(['','引文沿用 M2IND 检查器，仅统计识别出的第三、四列引文。第三列对本次返回正文，第四列对对应思考，末步按基线包含已提交的正式答案。未识别字段的内容保留在原始响应中。统计只描述工程结果，不作语义验收。','',
'[第一遍](CHAINS/pass1/) · [第二遍](CHAINS/pass2/) · [账本](LEDGERS/) · [逐项核对](CHECKS.json) · [异常定位及消耗](EXCEPTIONS.json) · [请求和原始响应](RAW_M2IND/) · [配置](CONFIG.json) · [分词核对](BUDGETS.json)','',
'实际入口为 drive.py，调用原 run_m2ind.run，不使用旧版 main。归档版仅将模型模板的内部绝对路径替换为相对路径。RAW_M2IND 沿用基线目录名，实际组别见配置。request 为发送参数，attempts 内的 raw_response 保留服务原始 JSON。EXCEPTIONS 中同一请求的成本可对应多条解析记录，不能重复加总。','',
'## 逐条统计','',
'|轨迹与遍次|请求|输入|思考|正文|生成|请求秒数之和|重试|失败|截断|齐全步数|',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|'])
for jid,r in report.items():
    v=r['cost']
    ck=r['checks']
    lines.append(f"|{jid}|{v['attempts']}|{v['input']}|{v['thinking']}|{v['body']}|{v['output']}|{v['seconds']:.2f}|{v['retries']}|{v['failed']}|{v['truncated']}|{ck['stages_complete']}/{ck['stages']}|")
(d/'REPORT.md').write_text('\n'.join(lines)+'\n')
for p in ('prepare.py','audit.py','post.py','drive.py','RAW_BOUNDARY.json'):
    if p=='drive.py':
        (d/p).write_text(re.sub(r"'/[^'\n]*/chat_template\.jinja'", "'chat_template.jinja'",(root/p).read_text()))
    else:shutil.copyfile(root/p,d/p)
if (root/'runtime/GPU_IDLE_M2IND_SERVICE.json').exists():
    gpu=rd(root/'runtime/GPU_IDLE_M2IND_SERVICE.json')
    assert gpu['four_idle'] and gpu['model_stopped']
    dump(d/'RELEASE.json',dict(job=done['job'],step=done['step'],idle_mib=[int(g[3]) for g in gpu['hardware']],model_stopped=True))
# Only explicitly whitelisted deliverables, no symlinks or cluster maintenance files.
files=set(cfg['files'])|set('QUOTE_INDEX.json CONFIG.json DONE.json BUDGETS.json SMOKE.json REASONING_TOKENS.json CHECKS.json EXCEPTIONS.json REPORT.md prepare.py audit.py post.py drive.py RAW_BOUNDARY.json'.split())
if (d/'RELEASE.json').is_file():files.add('RELEASE.json')
for folder in ['CHAINS','LEDGERS','RAW_M2IND']:
    files.update(str(p.relative_to(d)) for p in (d/folder).rglob('*') if p.is_file())
assert all(not n.startswith('inputs/') and not (d/n).is_symlink() and (d/n).stat().st_size for n in files)
for folder in ['CHAINS','LEDGERS']:
    for ps in ['pass1','pass2']:assert sum(n.startswith(folder+'/'+ps+'/') for n in files)==20
(d/'SHA256SUMS').write_text(''.join(hashlib.sha256((d/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in sorted(files)))
with tarfile.open(root/(arm+'.tar'),'w') as a:
    for n in sorted(files|{'SHA256SUMS'}):a.add(d/n,arcname=n,recursive=False)
print('sealed',len(files)+1,(root/(arm+'.tar')).stat().st_size)
