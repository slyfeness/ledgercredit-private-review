from merge import *
from datetime import datetime,timezone
import csv,math,os,html
HEAD="| Stage编号 | 事件类型 | 需求编号 | 具体事实或行为 | 责任位置 | 证据及历史位置 | 判定理由 |"
SEP="| --- | --- | --- | --- | --- | --- | --- |"
events=['P-ret','P-use','E','W']
def joined_intervals(seq):
    end=-math.inf;length=0
    for a,b in sorted(seq):
        length+=max(0,b-max(a,end))
        end=max(b,end)
    return length
def repeated(ids):
    for arr in (ids,ids[:-1]):
        for length in range(1,len(arr)//4+1):
            if arr[-1-length]!=arr[-1] or arr[-2-length]!=arr[-2]:continue
            count=max(4,math.ceil(128/length))
            if len(arr)>=count*length and arr[-count*length:]==arr[-length:]*count:return length
    return 0
def token_parts(ends,total,empty):
    if len(ends)==1:return ends[0],total-ends[0]-1,1,0
    if not ends and empty:return total,0,0,0
    return 0,0,0,total
def text(p):return P(p).read_text()
def write(p,s):P(p).write_text(s)
def jsonl(p,l):write(p,''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in l))
def tab(p,l):
    with open(p,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(l[0]));w.writeheader();w.writerows(l)
def cell(s):return str(s).replace('\r','').replace('\n','<br>').replace('|','&#124;')
def md(*fields):return '| '+' | '.join(cell(x) for x in fields)+' |'
def stamp(s):return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def inspect(n,phase,flags):
    cost=read(f'{phase}/COST/{n}.json')
    raw=P(f'{phase}/RAW/{n}.json').read_bytes()
    assert sha(raw)==cost['raw_sha']
    res=json.loads(raw)
    msg=res['choices'][0]
    src=text(f'{phase}/OUTPUTS/{n}.md')
    assert src==(msg['message']['content'] or '') and len(res['choices'])==1
    ids=msg['token_ids'];ends=[i for i,v in enumerate(ids) if v==248069]
    assert cost['end_marker']==ends and len(ids)==cost['output']==res['usage']['completion_tokens']
    p=token_parts(ends,len(ids),not src.strip())
    assert sum(p)==len(ids)
    def flag(code,detail=''):flags.append(dict(alias=n,phase=phase,code=code,detail=detail))
    if not src.strip():flag('empty')
    if cost['finish']!='stop':flag('truncated' if cost['finish']=='length' else 'abnormal_stop',cost['finish'])
    if len(ends)!=1:flag('think_marker_count',len(ends))
    chunks=[('all',ids)] if len(ends)!=1 else [('think',ids[:ends[0]]),('body',ids[ends[0]+1:])]
    for ch,seq in chunks:
        period=repeated(seq)
        if period:flag('repeated_tail',dict(channel=ch,period=period))
    out=dict(input=cost['input'],thinking=p[0],body=p[1],marker=p[2],unattributed=p[3],generated=len(ids),seconds=round(cost['seconds'],3),finish=cost['finish'],empty=cost['empty'])
    return out,(stamp(cost['start']),stamp(cost['end'])),parse(src,phase)
def assemble(n):
    f=[]
    ac,ta,pa=inspect(n,'A',f);bc,tb,pb=inspect(n,'B',f)
    assert ta[1]<=tb[0] and pa==read(f'A/PARSED/{n}.json')
    js=read(f'J/{n}.json');mp=read(f'EVIDENCE/{n}.json')
    from layout import normalize_layout
    final_a=normalize_layout(pa,'A')
    for row in final_a['rows']:
        if 'combined_fields' in row and row['kind']=='P-ret':
            for d in drefs(row['raw']):
                if d not in mp['docs'] or mp['docs'][d]['mode']=='index':
                    f.append(dict(alias=n,phase='A',code='combined_D_not_full',line=row['line'],ref=d))
    out=combine(n,final_a,pb,js,mp)
    out['final_a']=final_a
    for source,missing in mp['unmatched']:f.append(dict(alias=n,code='unknown_selected_D',source=source,ref=missing))
    out['flags'].extend(f)
    out['times']=dict(A=ta,B=tb)
    out['J']=js
    out['parsed_b']=pb
    out['mp']=mp
    num=lambda x:sum(1 for r in out['formal'] if r['kind']==x)
    valid={j for j,li in out['links'].items() if li}
    sub=lambda r:any(r['record']==i['record'] for j in r['J_ids'] if j in valid for i in out['links'][j])
    errors=[r for r in out['formal'] if r['kind']=='E']
    flat=dict(alias=n,**{'A_'+k:v for k,v in ac.items()},**{'B_'+k:v for k,v in bc.items()},
              total_generation=ac['generated']+bc['generated'],wall_seconds=round(tb[1]-ta[0],3),stages=len(out['stage']),
              documents=mp['original'],unique_snippets=mp['unique'],cited_locations=len(mp['selected']),B_full=mp['full'],
              B_alias=sum(d['mode']=='alias' for d in mp['docs'].values()),B_index=sum(d['mode']=='index' for d in mp['docs'].values()),
              judgments=len(js),reviewed=len(valid),new_rows=len(out['new']),E_from_J=sum(map(sub,errors)),
              E_new=sum(is_new(x['jid']) for x in errors),E_invalid=sum(not sub(x) and not is_new(x['jid']) for x in errors),
              pending=len(out['pending']),pending_stages=len({x['stage'] for x in out['pending']}),
              **{k:num(k) for k in events},**{k+'_stages':sum(k in s['types'] for s in out['stage']) for k in events})
    assert flat['E']==flat['E_from_J']+flat['E_new']+flat['E_invalid']
    assert flat['documents']==flat['B_full']+flat['B_alias']+flat['B_index']
    out['stats']=flat
    return out
def render(o):
    n=o['alias'];t=o['stats']
    lines=[HEAD,SEP];lookup={}
    for s in o['stage']:
        for r in o['formal']:
            if r['stage']!=s['stage']:continue
            lines.append(md(r['stage'],r['kind'],r['need'],r['claim'],r['where'],r['evidence'],r['reason']))
            r['merged_line']=len(lines);lookup[len(lines)]={'record':r['record'],'J':r['jid'],'source':r['source']}
        if s['none']:lines.append(md(s['stage'],'无',*(['—']*5)))
    for r in o['formal']:
        if 'merged_line' not in r:
            lines.append(md(r['stage'],r['kind'],r['need'],r['claim'],r['where'],r['evidence'],r['reason']))
            r['merged_line']=len(lines);lookup[len(lines)]={'record':r['record'],'J':r['jid'],'source':r['source']}
    table='\n'.join(lines)+'\n'
    write('MERGED/'+n+'.md',table)
    dump('MERGED/'+n+'.json',dict(formal=o['formal'],stage=o['stage'],pending=o['pending']))
    dump('MAPPING/'+n+'.json',dict(judgments=o['links'],formal_lines=lookup,new=o['new']))
    dump(f'MERGED/{n}.A.json',o['final_a'])
    dump(f'B/PARSED/{n}.json',o['parsed_b'])
    dump('DIAGNOSTICS/'+n+'.json',dict(flags=o['flags'],prior_E_pairs=o['dependencies']))
    ref=lambda p:f'[{p}](../{p})'
    links=[f'TRAJECTORIES/{n}.json',f'NEEDS/{n[:3]}.json',f'LOCATIONS/{n}.json',f'J/{n}.json',f'EVIDENCE/{n}.json',f'MAPPING/{n}.json',f'DIAGNOSTICS/{n}.json',f'MERGED/{n}.json']
    links+=[f'{p}/{folder}/{n}.{ext}' for p in 'AB' for folder,ext in [('REQUESTS','json'),('RAW','json'),('OUTPUTS','md'),('PARSED','json')]]
    doc=[f'# {n} 双阶段审查',' · '.join(map(ref,links)),
         f"原始文档位置 {t['documents']}，B 全文 {t['B_full']}，同文映射 {t['B_alias']}，仅索引 {t['B_index']}。A、B 分别生成 {t['A_generated']} 和 {t['B_generated']} 词元，结束原因为 {t['A_finish']} 和 {t['B_finish']}。",
         '## 正式事件','仅在两阶段均有结果、所有 J 已审且没有待核、正式事件或格式缺口时列无。其他状态见下表。',table,
         '## 逐阶段状态','\n'.join(['阶段 | J 数 | 未审 J | 新增行 | 待核行 | 缺失评审 | 正式事件','---|---:|---|---:|---:|---|---']+
         [md(x['stage'],x['J_count'],','.join(x['unreviewed']) or '—',sum(z['stage']==x['stage'] for z in o['new']),x['pending'],','.join(x['missing']) or '—',', '.join(x['types']) or ('无' if x['none'] else '—')) for x in o['stage']]),
         '## J 与 B 输出行号','\n'.join(['编号 | 阶段 | 需求 | 实际判断 | 责任 | 依据 | 用途 | B 正文行号与结论','---|---|---|---|---|---|---|---']+
         [md(j['id'],j['stage'],j['need'],j['claim'],j['where'],j['evidence'],j['reason'],', '.join(str(x['line'])+' '+x['kind'] for x in o['links'][j['id']]) or '未匹配') for j in o['J']]),
         '## 待核及缺失证据','\n'.join(r['raw'] for r in o['pending']) or '无。',
         '## 诊断及原始行号','\n'.join('- '+cell(json.dumps(r,ensure_ascii=False)) for r in o['flags']) or '无。',
         '## A 正式正文',text('A/OUTPUTS/'+n+'.md') or '（正文为空）','## B 正式正文',text('B/OUTPUTS/'+n+'.md') or '（正文为空）',
         '## A 输入中的原题、清单与原始轨迹',for_a(text('RENDERED/'+n+'.md')),'## B 实际收到的行为、判断及证据',text('B/RENDERED/'+n+'.md')]
    write(f'READ/{n}.md','\n\n'.join(doc)+'\n')

def metrics(allres,baseline):
    details=[o['stats'] for o in allres]
    totals={k:sum(r[k] for r in details) for k in details[0] if k!='alias' and not k.endswith('finish')}
    clocks={}; spans={};resp={}
    for phase in 'AB':
        ts=[x['times'][phase] for x in allres]
        lo,hi=min(x for x,y in ts),max(y for x,y in ts)
        spans[phase]=hi-lo
        clocks[phase]=dict(first=datetime.fromtimestamp(lo,timezone.utc).isoformat(),last=datetime.fromtimestamp(hi,timezone.utc).isoformat(),span_seconds=hi-lo,busy_seconds=joined_intervals(ts))
        resp[phase]=Counter(r[phase+'_finish'] for r in details)
    alltimes=[t for x in allres for t in x['times'].values()]
    total_span=max(b for a,b in alltimes)-min(a for a,b in alltimes)
    clocks.update(inference=total_span,overlap=clocks['A']['busy_seconds']+clocks['B']['busy_seconds']-joined_intervals(alltimes),
                  to_report=datetime.now(timezone.utc).timestamp()-stamp(text('BEGIN').strip()))
    knobs=[read(f'VERIFY/slot{i}.json')['before'] for i in range(2)]
    final=read('B/VERIFY/INFERENCE_DONE.json')['after']
    samples=[json.loads(s) for ph in 'AB' for s in text(f'{ph}/COST/resources.jsonl').splitlines() if s.strip()]
    kv=[max(z['stats'][i]['kv_cache_usage_perc'] for z in samples) for i in range(2)]
    pre=[final[i]['num_preemptions_total']-knobs[i]['num_preemptions_total'] for i in range(2)]
    st=[s for x in allres for s in x['stage']]
    counts=Counter(t['code'] for x in allres for t in x['flags'])
    ab=sum(not x['missing'] for x in st)
    both=lambda a,b:sum(a in x['types'] and b in x['types'] for x in st)
    stages=dict(covered_A_B=ab,with_event=sum(bool(x['types']) for x in st),none=sum(x['none'] for x in st),
        pending=sum(x['pending']>0 for x in st),multi=sum(len(x['types'])>1 for x in st),
        joint_E_use=both('P-use','E'),joint_W_ret=both('P-ret','W'),
        missing_A=sum('A'in x['missing'] for x in st),missing_B=sum('B'in x['missing'] for x in st))
    base=baseline['output']['total']
    return dict(totals=totals,stages=stages,flags=counts,clocks=clocks,finish=resp,kv_peak=kv,preemptions=pre,baseline=base,
                generated_increase=totals['total_generation']/base-1,limit=base*1.20,met=totals['total_generation']*5<=base*6)
def main():
    assert all(P(p).exists() for p in ('VERIFY/INFERENCE_DONE.json','B/VERIFY/INFERENCE_DONE.json'))
    allres=[]
    for x in read('MANIFEST.json'):
        o=assemble(x['alias']);render(o);allres.append(o)
    assert len(allres)==40
    base=read('VERIFY/P3_BASE.json')
    info=metrics(allres,base)
    dump('COST/SUMMARY.json',info)
    t=info['totals'];st=info['stages'];c=info['clocks'];f=info['flags']
    tab('COST/DETAIL.csv',[x['stats'] for x in allres])
    tab('COST/STAGES.csv',[dict(alias=x['alias'],stage=s['stage'],J=s['J_count'],unreviewed=','.join(s['unreviewed']),events=','.join(s['types']),pending=s['pending'],missing=','.join(s['missing']),none=s['none']) for x in allres for s in x['stage']])
    jsonl('ALL_EVENTS.jsonl',[r for o in allres for r in o['formal']])
    jsonl('PENDING.jsonl',[r for o in allres for r in o['pending']])
    jsonl('NEW.jsonl',[r for o in allres for r in o['new']])
    jsonl('DIAGNOSTICS/ALL.jsonl',[r for o in allres for r in o['flags']])
    pairs=[r for o in allres for r in o['dependencies']]
    jsonl('DIAGNOSTICS/PRIOR_E.jsonl',pairs)
    allflags=[r for o in allres for r in o['flags']]
    idx=['# Direct-40-P5 复核索引','','[实验报告](REPORT.md) · [逐轨迹成本](COST/DETAIL.csv) · [逐阶段状态](COST/STAGES.csv) · [正式事件](ALL_EVENTS.jsonl) · [待核](PENDING.jsonl) · [新增](NEW.jsonl) · [诊断](EXCEPTIONS.md) · [系统提示词 A](PROMPT_P5_A.md) · [系统提示词 B](PROMPT_P5_B.md)','','每行以轨迹编号进入完整审查文档。文档列按原始位置、B 全文、映射到同文的位置和仅索引位置排序。','','轨迹 | 阶段 | 文档 | J | 未审 J | 新增 | 待核 | P-ret / P-use / E / W | A / B 生成词元 | A / B 终止 | 原始材料与映射','---|---:|---|---:|---:|---:|---:|---|---|---|---']
    ex=['# 工程异常与只读诊断','','[全部诊断](DIAGNOSTICS/ALL.jsonl) · [先 E 后 P-use 逐对记录](DIAGNOSTICS/PRIOR_E.jsonl)','',
        '诊断不改动判定。阶段编号按各轨迹独立解释，行号从 1 起。A 和 B 的行号分别指向各自的 OUTPUTS 文件。新增和待核也是清单项目，不表示程序出错。','']
    for o in allres:
        n=o['alias'];r=o['stats']
        links=[('题','TRAJECTORIES/'+n+'.json'),('清单','NEEDS/'+n[:3]+'.json'),('位置','LOCATIONS/'+n+'.json'),('J','J/'+n+'.json'),('证据','EVIDENCE/'+n+'.json'),('合并','MERGED/'+n+'.md'),('对应','MAPPING/'+n+'.json'),('诊断','DIAGNOSTICS/'+n+'.json')]
        links+=[(p+k,f'{p}/{folder}/{n}.{ext}') for p in 'AB' for k,folder,ext in [('请求','REQUESTS','json'),('原包','RAW','json'),('正文','OUTPUTS','md'),('解析','PARSED','json')]]
        idx.append(md(f'[{n}](READ/{n}.md)',r['stages'],' / '.join(str(r[k]) for k in ('documents','B_full','B_alias','B_index')),r['judgments'],r['judgments']-r['reviewed'],r['new_rows'],r['pending'],' / '.join(str(r[k]) for k in events),str(r['A_generated'])+' / '+str(r['B_generated']),r['A_finish']+' / '+r['B_finish'],' · '.join(f'[{k}]({p})' for k,p in links)))
        if o['flags']:
            ex.extend([f'## [{n}](READ/{n}.md)',''])
            for r in o['flags']:
                ex.append('- '+' '.join(str(r.get(k,'')) for k in ('phase','stage','jid','line','code'))+' '+cell(' '.join(str(v) for k,v in r.items() if k not in ('phase','stage','jid','line','code','alias'))))
            ex.append('')
    write('INDEX.md','\n'.join(idx)+'\n')
    write('EXCEPTIONS.md','\n'.join(ex)+'\n')
    gap=[]
    for o in allres:
        n=o['alias']
        ids=[j for j,z in o['links'].items() if not z]
        dual=[z['jid'] for z in o['flags'] if z['code']=='same_J_use_E']
        if not ids and not dual:continue
        reason='B 正文为空' if o['stats']['B_empty'] else '按返回行核对'
        gap.append(md(f'[{n}](READ/{n}.md)',', '.join(ids) or '—',', '.join(dual) or '—',reason))
    gap_table='\n'.join(gap)
    report=f"""# Direct-40-P5 双阶段直接评审

40 条轨迹各执行一次 A 和一次 B，共生成 {t['total_generation']:,} 词元，比 P3 变化 {info['generated_increase']:+.2%}，{'达到' if info['met'] else '未达到'}增幅不超过 20% 的目标。未按成本截断或重采。以下仅核验工程结构，不能据此推断召回率或正确性。

[审查入口](INDEX.md) · [逐轨迹成本和文档数量](COST/DETAIL.csv) · [逐阶段 J 和覆盖情况](COST/STAGES.csv) · [诊断](EXCEPTIONS.md) · [配置](CONFIG.json) · [复现说明](CODE/README.md)

## 实验口径

沿用 [P3 固定输入](https://github.com/slyfeness/ledgercredit-private-review/tree/2b2fe3516629271c86c3fe3e9425687bbbf934a7/experiments/Direct-40-P3)。10 题、60 个需求、40 条轨迹、329 个 Stage。A 逐字保留题目、清单、行为与工具返回，去掉原模板最后要求一次标四类事件的指令。见[输入差异](VERIFY/P3_P5A_INPUT_DIFF.json)。两份系统提示词均取用户指定分隔线内的原文，LF 换行，无额外尾换行。[A](PROMPT_P5_A.md) 提取 J 及 P-ret、W，[B](PROMPT_P5_B.md) 独立评审 P-use、E。

常驻 Qwen3.8-27B，vLLM 0.19.1，BF16，4 张 A800，TP2 双副本，MTP 3，每副本服务上限 32。思考开启，温度 0.6，top_p 0.95，n=1，未设种子。每次生成预算均为 98,304 减该请求的实际输入长度。未调用 M2、第三次评审或额外模型。没有参考答案输入。A 按输入词元均分，每副本并发提交 20 条。每个 A 返回后，在同一副本提交该轨迹的独立 B 请求，每次仅含一份系统消息与一份用户消息。B 不接收 A 的思考、P-ret 判定理由或 W 结果。

## 生成成本

请求 | 输入 | 思考 | 正文侧 | 分隔标记 | 不可拆分 | 生成 | 正常停止 | 空正文 | 起止跨度（秒）
---|---:|---:|---:|---:|---:|---:|---:|---:|---:
"""
    for h in 'AB':
        report+=md(h,*[f"{t[h+'_'+k]:,}" for k in ['input','thinking','body','marker','unattributed','generated']],info['finish'][h].get('stop',0),t[h+'_empty'],round(c[h]['span_seconds'],1))+'\n'
    report+=md('合计',*[f"{t['A_'+k]+t['B_'+k]:,}" for k in ['input','thinking','body','marker','unattributed','generated']],sum(info['finish'][h].get('stop',0) for h in 'AB'),t['A_empty']+t['B_empty'],round(c['inference'],1))+'\n'
    report+=f"""
以返回 token ID 定界。正文侧含可能的停止符。唯一结束标记单列，无标记且无正文的输出归为未结束的思考，多个边界或无法可靠分割的输出计入不可拆分。成本始终包括全部输出。P3 生成 {info['baseline']:,} 词元，20% 增幅对应 {info['limit']:,.1f}。两个阶段在途时间重叠 {c['overlap']:.1f} 秒，合计墙钟从第一条发出至最后一条返回，不能把两个阶段跨度直接相加。P3 墙钟 {base['clocks']['inference']:.1f} 秒，本轮 {c['inference']:.1f} 秒。从建目录至生成报告 {c['to_report']:.1f} 秒，发布与回读另计。两个副本观测 KV 峰值 {info['kv_peak'][0]:.1%}、{info['kv_peak'][1]:.1%}，抢占增量 {info['preemptions'][0]:.0f}、{info['preemptions'][1]:.0f}。

## 证据、判断与覆盖

原始文档 {t['documents']} 个位置，B 输入 {t['B_full']} 份全文，另有 {t['B_alias']} 个同文映射和 {t['B_index']} 个仅索引位置。按轨迹独立去重，按首次实际返回时间展开原文。保留全部文档编号、查询编号、原始标识、标题、分数及位置映射。[B 输入核验](VERIFY/BRIDGE.json)。

共 {t['judgments']} 条 J，每阶段平均 {t['judgments']/329:.2f} 条，{t['reviewed']} 条在本阶段有匹配的 B 审查行。新增 {t['new_rows']} 行，待核 {t['pending']} 行涉及 {t['pending_stages']} 个阶段。E 中关联有效 J 的有 {t['E_from_J']} 行，标为新增的有 {t['E_new']} 行，其余 {t['E_invalid']} 行。新增和待核按模型输出行计数，拆分行各自保留。新增包含 {f["numbered_new"]} 条带数字后缀的“新增”，保留模型所写编号并单列格式诊断。

两次均覆盖的阶段 {st['covered_A_B']}/329，缺 A {st['missing_A']}，缺 B {st['missing_B']}。有正式事件 {st['with_event']}，明确无事件 {st['none']}，多类别 {st['multi']}。有待核的阶段可以同时有正式事件，不能记为明确无事件。

事件 | P3 行数 | P5 行数 | P3 去重阶段 | P5 去重阶段
---|---:|---:|---:|---:
"""
    for k in events:report+=md(k,base['rows'][k],t[k],base['stages'][k],t[k+'_stages'])+'\n'
    report+=f"""
## 诊断

轨迹 | 没有对应审查行的 J | 同编号有 E 和 P-use | 备注
---|---|---|---
{gap_table}

[B18_1](B/OUTPUTS/B18_1.md) 的 S002–S008 输出“无”但未填对应 J，未按阶段顺序补配。[B20_2](B/COST/B20_2.json) 返回 stop 但没有思考结束标记和正文，完整用量已计入。未来阶段的引用与本阶段尚不可见的返回分别统计。

A 有 {f['combined_location']} 行将责任和证据位置合写。其中 B07_1 第 5、6、8、11、14 行为 3 条 P-ret 和 2 条 W。合并表保留原合栏，缺少的单列用“—”占位，不拆解或改写结论。三条 P-ret 的 D1.1、D1.3、D2.3 在实际 B 输入中都有全文。原始解析见 A/PARSED，合栏映射见 MERGED 下的 .A.json，正文保持原样。nonunique_position 包括同时列出多处有效位置的行。

同一 J 同时标 E 和 P-use 共 {f['same_J_use_E']} 个，按阶段共存 {st['joint_E_use']} 处。P-ret 和 W 共存 {st['joint_W_ret']} 处。B 新增错误、待核所需位置和未来引用均保留行号。未将同阶段不同判断算作同一判断冲突。重复或多位置事件照原样保留。

[先前 E 与随后 P-use](DIAGNOSTICS/PRIOR_E.jsonl) 收录同轨迹先后位置对 {len(pairs)} 组，直接提到先前错误 J 的 {f['prior_E_J_mentioned']} 组。每组列出共享需求、文档、显式 J 及可能涉及纠正的行号。输出未提供完备的依赖和纠正边，无法仅按文本编号确认是否依赖未纠正的错误。该表为人工核对候选，不能当作已确认的错误数。

[诊断原始记录](DIAGNOSTICS/ALL.jsonl) · [新增行](NEW.jsonl) · [待核行](PENDING.jsonl) · [正式事件](ALL_EVENTS.jsonl)

诊断项 | 次数
---|---:
"""
    keys='same_J_use_E prior_E_J_mentioned new_judgment new_E pending future_D future_position not_yet_visible_D index_only_D unknown_D unknown_J unreviewed_J wrong_stage_J duplicate duplicate_event_candidate nonunique_position missing_stage truncated repeated_tail unparsed no_header empty'.split()
    for k in keys+sorted(set(f)-set(keys)):report+=md(k,f[k])+'\n'
    write('REPORT.md',report)
    print(json.dumps(info,ensure_ascii=False))
if __name__=='__main__':main()

