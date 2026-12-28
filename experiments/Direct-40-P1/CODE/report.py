from parse_events import *
import statistics as stat,sys,datetime as dt,math,html
def write(p,s):P(p).write_text(s,encoding='utf8')
def block(t):
 fence='~'*(1+max([3]+[len(s) for s in re.findall('~+',t)]))
 return fence+'\n'+t+'\n'+fence
def link(name):return '['+name+'](READ/'+name+'.md)'
def issues(a):
 return '\n'.join('- '+('正文第 '+str(e['line'])+' 行' if e['line'] else '整份')+' · '+e['code']+' '+html.escape(e['detail']).replace('|','&#124;') for e in a['exceptions']) or '未发现所列工程异常。'
def render_doc(r,a,c):
 nm=r['alias']; key=nm[:3]
 txt=P('RENDERED/'+nm+'.md').read_text()
 q=read('TRAJECTORIES/'+nm+'.json')
 raw=P('OUTPUTS/'+nm+'.md').read_text()
 ns=read('NEEDS/'+key+'.json')
 l=read('LOCATIONS/'+nm+'.json')
 doc=[f'# {nm} · 原文与标注对照','## 1. 基本信息',
 '| 内部编号 | 原题编号 | 原始运行 | Stage | 搜索请求 | 策略生成词元 | 可见工具词元 | 终止情况 | 27B 输入 / 生成词元 |\n|---|---|---|---:|---:|---:|---:|---|---:|\n'+f"| {nm} | {r['qid']} | {r['run_id']} | {r['stages']} | {r['queries']} | {r['policy']} | {r['tool']} | {r['termination']} | {r['input']} / {c['output']} |",
 ' · '.join(f'[{lab}](../{folder}/{nm}.{ext})' for lab,folder,ext in [('原始轨迹','TRAJECTORIES','json'),('模型请求','REQUESTS','json'),('原始响应','RAW','json'),('正式输出','OUTPUTS','md'),('位置映射','LOCATIONS','json'),('结构化记录','PARSED','json')]),
 '## 2. 原始题目',block(q['question']),'## 3. 冻结信息需求清单',block('\n'.join(i['id']+'. '+i['text'] for i in ns)),
 '## 4. 27B 完整事件标注表',raw if raw else '（模型未提供正式正文）','## 5. 逐 Stage 原文与标注对照']
 for row in l:
    sid=row['display'];doc.append('### Stage '+sid)
    def show(z):return block(txt[z['begin']:z['end']])
    doc+=['#### A. 智能体原始思考',show(row['pieces'][0])]
    for z in row['pieces'][1:]:
        if z['kind'] in ['content','final']:doc+=['**额外正文**' if z['kind']=='content' else '**实际最终回答**',show(z)]
    doc.append('#### B. 实际工具请求')
    calls=[z for z in row['pieces'] if z['kind']=='search']
    doc.extend([show(z) for z in calls] or ['本阶段没有工具请求。'])
    doc.append('#### C. 工具返回')
    if not calls:doc.append('本阶段没有工具返回。')
    for z in calls:
        got=[v for v in row['pieces'] if v['kind'] in ['doc','unseen'] and v['event_id']==z['event_id']]
        doc.append('**'+z['display']+'**')
        for v in got:
            if v['kind']=='doc':doc.append('返回排名 '+str(v['rank']))
            doc.append(show(v))
    doc.append('#### D. 27B 对本阶段的标注')
    cur=[v for v in a['events'] if v['stage']==sid]
    bad=[v for v in a['unparsed'] if v['stage']==sid]
    if cur:doc.append('\n'.join([head,sep]+[v['raw'] for v in cur]))
    elif not bad:doc.append('模型漏输出该Stage（无可解析的对应行）。')
    for v in bad:doc+=['工程异常，原行无法解析。',block(v['raw'])]
    if row['stage_type']=='partial':doc.append('原始阶段类型为 partial，未提交。')
 doc.extend(['## 6. 原始终止情况',block(q['termination']),'## 7. 工程异常',issues(a)])
 for v in a['unparsed']+[x for x in a['events'] if x['stage'] not in a['stages']]:
    doc+=['原始异常行 '+str(v['line']),block(v['raw'])]
 full='\n\n'.join(doc)+'\n'
 assert all(txt[z['begin']:z['end']] in full for row in l for z in row['pieces'])
 assert raw in full and q['question'] in full
 write('READ/'+nm+'.md',full)
def dist(vals):
 a=sorted(vals)
 return dict(total=sum(a),mean=stat.mean(a),median=stat.median(a),p95=a[math.ceil(.95*len(a))-1],maximum=a[-1])
def iso(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00'))
def main():
 m=read('MANIFEST.json');stats=Counter();comb=Counter();rows=Counter();stages=Counter();cost=[];exc=[];codes=Counter()
 cfg=read('CONFIG.json')
 index=['# Direct-40-P1 审查索引','[实验报告](REPORT.md) · [异常清单](EXCEPTIONS.md) · [冻结提示词](PROMPT_DIRECT_P1.md) · [位置字段说明](CODE/README.md)']
 for r in m:
    nm=r['alias']
    if not P('COST/'+nm+'.json').exists():continue
    c=read('COST/'+nm+'.json');cost.append(c)
    a=parse(nm);dump('PARSED/'+nm+'.json',a)
    render_doc(r,a,c)
    if nm.endswith('_1'):index+=[f"## {nm[:3]} · 原始题号 {r['qid']}",'轨迹 | Stage | 查询 | 输入 | 生成 | 停止原因 | 异常记录数\n---|---:|---:|---:|---:|---|---:']
    index.append(f"{link(nm)} | {r['stages']} | {r['queries']} | {r['input']} | {c['output']} | {c['finish']} | {len(a['exceptions'])}")
    if a['exceptions']:exc.extend(['## '+link(nm),issues(a)])
    codes.update(e['code'] for e in a['exceptions'])
    for x in a['events']:
        if x['kind'] in events:rows[x['kind']]+=1
    for k,v in a['stages'].items():
        stages.update(v['types'])
        if len(v['types'])>1:comb[' + '.join(v['types'])]+=1
        stats['multirow']+=len(v['raw'])>1
        stats['none']+=v['none'];stats['with_event']+=bool(v['types']);stats['missing']+=v['missing']
        stats['indeterminate']+=not (v['types'] or v['none'] or v['missing'])
 print(len(cost),rows,stages,stats,comb,codes,flush=True)
 if len(cost)!=40:return
 assert stats['none']+stats['with_event']+stats['indeterminate']+stats['missing']==329
 inp=dist([v['input'] for v in cost]);out=dist([v['output'] for v in cost])
 t0=min(iso(c['start']) for c in cost);t1=max(iso(c['end']) for c in cost)
 ti=iso(P('BEGIN').read_text().strip());tf=dt.datetime.now(dt.timezone.utc)
 clocks=dict(start=ti.isoformat(),first_request=t0.isoformat(),last_response=t1.isoformat(),report=tf.isoformat(),inference=(t1-t0).total_seconds(),to_report=(tf-ti).total_seconds(),pre=(t0-ti).total_seconds())
 gpu=[json.loads(line) for line in open('COST/resources.jsonl') if line.strip()]
 assert gpu and all(len(a['hardware'])==4 for a in gpu)
 hw={}
 for i in range(4):
    j=i//2
    if not P(f'VERIFY/slot{j}.json').exists():continue
    started=read(f'VERIFY/slot{j}.json')['utc']
    b=[s['hardware'][i] for s in gpu if s['utc']>=started and s['utc']<=max(c['end'] for c in cost if c['replica']==j)]
    if b:hw[b[0][0]]=dict(model=b[0][1],peak_MiB=max(int(t[2]) for t in b),mean_util=round(stat.mean(int(t[4]) for t in b),1),n=len(b))
 beams=Counter(c['replica'] for c in cost)
 recovery=len(list(P('VERIFY').glob('*.http-failure')))
 sub=[z['usage'].get('completion_tokens_details') for z in cost]
 subok=all(t and t.get('reasoning_tokens') is not None for t in sub)
 tok_details='服务未逐条提供分项用量。'
 boundary=[z for z in cost if len(z['end_marker'])==1 and z['output_ids']==z['output']]
 if boundary:
    reason=sum(z['end_marker'][0] for z in boundary)
    after=sum(z['output']-z['end_marker'][0]-1 for z in boundary)
    tok_details+=f" 按返回 ID，{len(boundary)} 条有唯一结束思考标记，标记之前 {reason:,} 词元，之后 {after:,} 词元（含可能的停止符），标记本身不计入这两项。"
 if len(boundary)<len(cost):
    unk=[z for z in cost if z not in boundary]
    tok_details+=f" 另 {len(unk)} 条无唯一的分隔位置，共 {sum(z['output'] for z in unk):,} 词元，未按渠道分摊。"
 if subok:tok_details='服务 usage 中的思考词元合计 '+str(sum(t['reasoning_tokens'] for t in sub))+'。'+tok_details.split('。',1)[-1]
 wait=round((iso(read('VERIFY/slot1.json')['utc'])-iso(read('VERIFY/slot0.json')['utc'])).total_seconds(),1)
 clocks['second_replica_join_after_s']=wait
 summary=dict(completed=len(cost),failures=40-len(cost),recoveries=recovery,clocks=clocks,input=inp,output=out,rows=rows,stages=stages,categories=stats,multi=sum(comb.values()),combinations=comb,exceptions=codes,gpu=hw,replicas=beams,finish=Counter(x['finish'] for x in cost),detail=tok_details)
 dump('COST/SUMMARY.json',summary)
 write('INDEX.md','\n'.join(('\n' if x.startswith('##') else '')+x+'\n' if x.startswith('#') else x for x in index)+'\n')
 write('EXCEPTIONS.md','# 工程异常\n\n'+('\n\n'.join(exc) or '无。')+'\n')
 keys=['empty','truncated','abnormal_stop','think_marker_count','token_id_count','missing_stage','unparsed','illegal_label','invalid_stage','unnumbered_final','unresolved_responsibility','nonlocal_or_missing_position','invalid_need','invalid_query','invalid_doc','invalid_thought','invalid_stage_reference','invalid_content','invalid_final','future_reference','repeated_exact_row','repeated_header','repeated_tail','conflicting_none','stage_order','stage_format','no_header','only_illegal']
 report=['# Direct-40-P1 工程报告',f"**完成 {len(cost)}/40 条独立请求，覆盖 {329-stats['missing']}/329 个原始 Stage 的可解析行。** 本报告只核验结构，不评价语义。",'[审查索引](INDEX.md) · [逐行异常](EXCEPTIONS.md) · [运行统计](COST/SUMMARY.json) · [实验配置](CONFIG.json)','## 范围与配置',
 '两份固定提交分别为 '+'、'.join(pins['commits'])+'。原始轨迹和 10 份清单均使用服务器副本。40 个 SHA-256 对应固定提交清单，需求清单按 Git 文件对象逐份比对，仅取 60 条原始编号和正文。原始策略为 Qwen3.5-9B。329 个阶段含 300 个工具阶段、25 个回答、4 个未完成阶段，37 个阶段有并行查询。358 次请求中 343 次返回可见，展示 1,715 个文档位置。未展示 15 次不可见返回。原始终止分布见 [shape](VERIFY/shape.json)。',
 '使用 Qwen3.8-27B，bf16，A800，vLLM 0.19.1，TP2 双副本，MTP 2，原生思考，温度 0.6，top_p 0.95，n=1，无 seed。复用 131,072 的服务，每次仅开放 98,304 减去完整模板输入的输出空间。没有独立思考上限。无正式题试跑。两次分词的输入 ID 逐条一致。系统提示 SHA-256 为 '+cfg['system_sha']+'。',
 f"原有服务加载到就绪用时 268 秒，本轮额外加载 0 秒。准备及等候合计 {clocks['pre']:.1f} 秒。正式推理 {clocks['inference']:.1f} 秒。从建目录到工程报告生成 {clocks['to_report']:.1f} 秒，归档与回读另计。每份最多 10 条，在原有任务释放相应副本后加入。第一份副本就绪即开始，第二份晚 {wait:,.1f} 秒加入，等待与推理重叠。副本分布 {dict(beams)}。请求失败 {40-len(cost)}，工程恢复 {recovery}，结束原因 {dict(summary['finish'])}。",'## 词元',
 '类型 | 总量 | 均值 | 中位数 | P95 | 最大\n---|---:|---:|---:|---:|---:']
 for lab,v in [('输入',inp),('生成',out)]:report.append(f"{lab} | {v['total']:,} | {v['mean']:.2f} | {v['median']} | {v['p95']} | {v['maximum']}")
 report+=['\nP95 取升序第 38 条。'+tok_details,'\n## 结构统计\n','类别 | 原始行 | 去重 Stage\n---|---:|---:']+[f'{t} | {rows[t]} | {stages[t]}' for t in events]
 report+=[f"\n明确无事件 {stats['none']}，有事件 {stats['with_event']}，漏阶段 {stats['missing']}，其余不确定 {stats['indeterminate']}。多类别共 {sum(comb.values())} 个 Stage。",'\n组合 | 数量\n---|---:']+[f'{t} | {cnt}' for t,cnt in comb.items()]
 report+=['\n## 工程异常\n','项目 | 数量\n---|---:']+[f'{k} | {codes[k]}' for k in keys]
 report+=['\n按行或引用出现次数统计，可能重叠。重复按同条正文内完全相同的数据行及重复表头检查。另查思考或正文尾部同一词元序列连续至少 4 次、共至少 128 词元，分别保留和去掉末词元检查。明确责任位置限定为本阶段可回指的 T、Q、X 或 F，未写 F 但写明“最终回答”时单列，并在本阶段 F 中逐字查找引文，未逐字匹配的另记为无法定位，不能据此推定语义错误。未来位置仅查需求、责任和依据栏明确给出的显示编号与阶段顺序。', '\n## 资源\n','卡 | 型号 | 显存观测峰值 MiB | 平均 GPU 利用率 | 采样点\n---|---|---:|---:|---:']
 for i,d in hw.items():report.append(f"{i} | {d['model']} | {d['peak_MiB']} | {d['mean_util']}% | {d['n']}")
 report+=['\n按副本实际服务区间，每约 2 秒用 nvidia-smi 采样整卡。短时尖峰可能未被采到。详见 COST/resources.jsonl。']
 if codes['invalid_thought']:
    for u in m:
        name=u['alias']
        for entry in read('PARSED/'+name+'.json')['exceptions']:
            if entry['code']!='invalid_thought':continue
            token=entry['detail'].split()[-1]
            n=sum(len(re.findall(r'\b'+re.escape(token)+r'\b',rd['reasoning_content'])) for rd in read('TRAJECTORIES/'+name+'.json')['rounds'])
            if n:report.append(f"\n编号歧义提示：{name} 正文第 {entry['line']} 行中，{token} 形似不存在的思考编号。该字面串也在本条原始思考中出现 {n} 次。保留机器告警，不直接判作错引。")
 write('REPORT.md','\n\n'.join(report[:8])+'\n\n'+'\n'.join(report[8:])+'\n')
if __name__=='__main__':main()
