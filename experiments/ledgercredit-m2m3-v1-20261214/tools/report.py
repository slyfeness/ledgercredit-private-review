from pipeline import *
import statistics as st,collections
r=Path.cwd()
def get(n):return read(r/n)
cfg=get('config.json')
a=get('REGRESSION.json');v=get('COVERAGE.json');s=get('STRUCTURE.json')['counts'];m2=get('COST/m2.json');j=get('COST/joint.json');met=j['metrics'];costs=j['attempts'];ev=get('EVENTS.json');auto=get('AUTO/status.json')
G=cfg['judge'];N=cfg['auto']
base=a['input_baseline']
keys=sorted(base)
assert len(keys)==len(v)==20 and set(base)==set(v)
assert sum(x['raw_bodies'] for x in v.values())==687
assert sum(x['stages'] for x in v.values())==173
def stat(g):return [x for x in costs if x['group']==g]
length={x['key']:x['input'] for x in stat(G[0])}
assert length=={x['key']:x['input'] for x in stat(G[1])}
def items(f):return sum(x[f] for x in v.values())
def sumf(g,f):return sum(x[f] for x in stat(g))
def pct(x):return f'{x*100:.2f}%' if x is not None else '无计数'
counts={g:d['counts'] for g,d in ev.items()}
for g,x in a['event_baseline'].items():counts[g]={**x['counts'],'STATE':x['states'],**{n:x[n] for n in ['failed','invalid','unmapped','unmapped_state']}}
def counter(g):return sum(counts[g].get(n,0) for n in ['P-ret','P-use','E','O','W'])
all_meta={};auto_ok=sum(x['ok'] for g in N for x in auto[g].values())
for g in G+N:
    all_meta[g]={}
    for key in keys:
        req=get(f'REQUESTS/{g}/{key}.json')
        resp=get(f'RAW/{g}/{key}.json')
        assert resp['request']==req and resp['raw_response']['usage']['prompt_tokens']==cfg['context']-req['max_tokens']
        assert req['messages']==[dict(role='system',content=(r/cfg['prompt' if g in G else 'needs_prompt']).read_bytes().decode()),dict(role='user',content=(r/'RENDERED'/(key+'.md')).read_bytes().decode() if g in G else m.load_traj(r/'inputs',key)['question'])]
        assert req['temperature']==.6 and req['top_p']==.95 and 'seed' not in req and req['chat_template_kwargs']=={'enable_thinking':True} and 'thinking_token_budget' not in req
        assert (r/'OUTPUTS'/g/(key+'.md')).read_bytes()==(resp['raw_response']['choices'][0]['message'].get('content') or '').encode()
        all_meta[g][key]=dict(system=sha(req['messages'][0]['content'].encode()),user=sha(req['messages'][1]['content'].encode()),replica=resp['replica'])
    assert sorted(Counter(x['replica'] for x in all_meta[g].values()).values())==[10,10]
save(r/'REQUEST_AUDIT.json',all_meta)
idle=[get('idle-'+name+'.json') for name in ['base','mtp']]
assert all(i['allocation']==cfg['allocation'] and i['four_idle'] for i in idle)
audit=get('ENGINEERING.json')
lines=[f"20 条轨迹的 {items('stages')} 个搜索阶段已从 M2 接到 M3，两遍分别提取 {counter(G[0])} 和 {counter(G[1])} 条事件，独立拆需求有 {auto_ok}/40 份通过格式校验。",'','# LedgerCredit M2 + M3 v1','','## 离线回归与接口','',
'| 核对项 | 实测 |','|---|---|',
f"| 冻结来源文件 | {len(get('SOURCE.json')['files'])} 个逐文件 SHA-256 通过 |",
f"| M2 两遍请求 | {a['messages']['pass1']} + {a['messages']['pass2']} 条消息、除盐外字段及调度顺序一致 |",
'| M2 历史重放 | 20 份链、20 份账本逐字节一致，结构清单一致 |',
'| M3 历史重放 | 40 份映射和 40 份仅解析结果逐字段一致 |',
'| 位置表 | 20/20，173 行逐字段一致 |',
'| 单测 | '+re.search(r'Ran (\d+) tests',(r/'TESTS.log').read_text())[1]+' 项通过，另通过分点、格式与独立拆表脚本 |',
'| 包代码 grep | 数据集、特定题号、批次组名、作业号及提交号均 0 命中 |',
f"| 渲染 | {items('items')} 项，{items('missing')} 丢失，{items('duplicates')} 重复新增，{items('raw_bodies')} 份原始列正文已核查 |",
'','四列归属由原始日志逐行计算。Markdown 未记录精确终止码，使用 STOPS.json 所列原始运行清单的 stop。旧 input_sha 来自历史输入的 SHA 清单，只用于来源核对。新输入的指纹见 MANIFESTS/render.json。M2 使用原日志题目和冻结需求的编号及正文。自动拆分未回填。','',
'## M2 运行','',
'| 请求 | 有效 | 第四列跳过 | 截断 | 空正文 | 文号不匹配提示 | 墙钟秒 |','|---|---|---|---|---|---|---|',
f"| {m2['calls']} | {m2['valid']} | {a['assembly']['skip']} | {s['truncated']} | {s['empty']} | {s['C3_bad_doc']} | {m2['wall']:.2f} |",
'',f"模型模板和 {len(audit['source_checks'])} 个 vLLM 源文件与冻结哈希一致。{len(audit['needs_question_metadata_variations'])} 份冻结需求另存的问题字段与日志字节有差异。按冻结逻辑只读取需求编号和正文，实际发出的 687 份请求均已对照消息与除盐外字段的哈希。",'',
'结束标记异常详见 ENGINEERING.json。'+''.join(f"{x['key']} 的结束标记位置为 {x['markers']}（从 0 计），正式正文含 {x['body_tags']} 个标记，终止原因 {x['finish']}。原样保留，不重发。" for x in audit['markers']),
'','## M3 输入与自动需求','',
'输入为完整模板计数，含各版 system。旧版使用历史 COST.json 的实测值。自动需求格内数字表示解析成功的项数，失败另标。','',
'| 轨迹 | Pilot-11 输入 | 本次输入 | 给定需求 | 自动一遍 | 自动二遍 |','|---|---:|---:|---:|---:|---:|']
def row(*xs):lines.append('| '+' | '.join(map(str,xs))+' |')
for k in keys:row(k,base[k],length[k],len(get('NEEDS_REF/'+k+'.json')['needs']),*[auto[g][k]['count'] if auto[g][k]['ok'] else '解析失败' for g in N])
for name,fn in [('总量',sum),('中位数',st.median),('最大值',max)]:row(name,fn(base.values()),fn(length.values()),'','','')
lines+=['','## 事件表','',
'| 组 | P-ret | P-use | E | O | W | 事件 | STATE | 解析失败 | 非法标签 | 未映射事件 | 未映射状态 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for g in G+cfg['baseline']:
    row(g,*[counts[g].get(x,0) for x in ['P-ret','P-use','E','O','W']],counter(g),*[counts[g].get(x,0) for x in ['STATE','failed','invalid','unmapped','unmapped_state']])
lines+=['','STATE 只统计显式 STATE 行。原行和问题明细见 EVENTS.json 与 MAPPED_OUTPUTS/。两轮使用的链及提示词均有变化，表中只列结构计数。','',
'## 推理成本与终止','',
'| 组 | 实际调用 | 思考 token | 正文 token | 总生成 token | 中位秒 | 空正文 | 标记异常 | 触及上限 | 重发 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for g in G+N:
    row(g,len(stat(g)),sumf(g,'reasoning'),sumf(g,'content'),sumf(g,'completion'),round(st.median(x['elapsed'] for x in stat(g)),2),sumf(g,'empty'),sumf(g,'marker'),sumf(g,'long'),len(stat(g))-20)
lines+=['',f"默认配置为 M3-ENG-01 B，每副本最多 10 个请求。两遍 M3 和两遍拆需求同时入队，独立用盐，合并墙钟 {j['wall']:.2f} 秒。MTP 接受率 {pct(met['mtp_acceptance_rate'])}，两副本 KV 峰值分别为 {pct(met['peak_kv_fraction'][0])}、{pct(met['peak_kv_fraction'][1])}，抢占 {int(met['preemptions'])} 次。思考与正文独立分词，服务生成总量另含边界标记。成本含实际重发。",'']
for name,labels in [('M3',G),('自动拆需求',N)]:
    records=[x for x in costs if x['group'] in labels]
    span=max(x['end'] for x in records)-min(x['start'] for x in records)
    lines.append(f"- {name} 从首条发出至最后返回 {span:.2f} 秒，思考 {sum(x['reasoning'] for x in records):,} token，正文 {sum(x['content'] for x in records):,} token，单条耗时中位数 {st.median(x['elapsed'] for x in records):.2f} 秒。")
lines+=['','两个时间段重叠，共用一组服务计数器。','','自动拆需求两遍合计项数分别为 '+ '、'.join(str(sum(x['count'] or 0 for x in auto[g].values())) for g in N)+'，给定清单共 '+str(sum(len(get('NEEDS_REF/'+k+'.json')['needs']) for k in keys))+' 项。','']
longs=[x for x in costs if x['long']]
if not longs:lines+=['长生成 0 条。']
else:
    for x in longs:lines+=[f"- 长生成 {x['group']} {x['key']}，思考 {x['reasoning']}，正文 {x['content']}，耗时 {x['elapsed']:.2f} 秒，终止 {x['finish']}。"]
for i in idle:lines+=['',f"作业步 {i['allocation']}.{i['step']} 停服后四卡显存为 "+' / '.join(v[-1].strip() for v in i['hardware'])+' MiB。']
lines+=['','[程序与运行方法](README.md) · [来源清单](SOURCE.json) · [渲染核验](COVERAGE.json) · [请求核验](REQUEST_AUDIT.json) · [逐条成本](COST/joint.json) · [自动需求状态](AUTO/status.json)']
save(r/'REPORT.md','\n'.join(lines)+'\n')
print(lines[0])

