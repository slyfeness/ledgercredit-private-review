from common import *
logs=get('LOCATIONS.json')
au=get('AUTO_LOCATIONS.json')
struc=get('STRUCTURE.json')
uinfo={v['key']:v for v in get('COST/U6T.json')}
m2cost=get('COST/M2_TOKENS.json')
m3cost=get('COST/m3.json')
points=[]
agg={}
index=[]
hdr='题目 条件 轮数 调用 需求 P-ret P-use E O W STATE 异常索引'.split()
def pct(x,y):return f'{x}/{y}（{100*x/y:.1f}%）' if y else '—'
order=sorted(roster,key=lambda k:(k.startswith('BCP'),k))
checkrows=[]
problems={}
tstats={}
for ix,k in enumerate(order):
 y=roster[k];auto=y['auto'];n=k+'.json';mf=k+'.md'
 if k not in logs:
  assert k=='new20c_11'
  u=get('U6T/PARSED/'+arm+'/'+n)['data']
  sections=['# '+k,'[返回索引](../INDEX.md) · [U6T 请求](../U6T/REQUESTS/'+arm+'/'+n+') · [原始响应](../U6T/RAW/'+arm+'/'+n+') · [思考文本](../U6T/THINK/'+arm+'/'+k+'.txt) · [解析](../U6T/PARSED/'+arm+'/'+n+')',
   '## 1. 原始题目',get('QUESTIONS/'+n)['question'],'## 2. U6T 实际生成的信息需求清单',block(text('U6T/OUTPUTS/'+arm+'/'+mf)),'## 3. Agent 原始解题轨迹',*rawpage(k,y),
   '## 4. M2 实际生成的完整四列思维链','未运行。第二条需求缺少 id。冻结校验在传入 M2 之前拒绝。','## 5. M3 实际输入','未构建。','## 6. M3 完整正式输出','未运行。','## 7. M3 信用事件汇总表','未运行。','## 8. M3 状态变化记录','未运行。','## 9. 按真实时间顺序整理的信用事件','未运行，不能计入零事件。','## 10. 原始终止情况及工程异常',block(y['stop']),block('ValueError: invalid need 2')]
  write('READ/'+mf,fmt(sections))
  index.append([f'[{k}](READ/{mf})','NEW20C · 仅 U6T',y['rounds'],y['calls'],len(u['items']),*['—']*6,'缺少第二项 id'])
  problems[k]=[['U6T','invalid need 2，未运行后续模块。']]
  write('SIGNALS/'+n,dict(key=k,status='blocked_at_U6T',events=None,states=None,roster=y))
  tstats[k]=Counter(trajectories=1,rounds=y['rounds'],calls=y['calls'],blocked=1,submitted=1,needs=3,quotes=3)
  continue
 loc=logs[k];tag=group(k)
 mm=get('REQUESTS/'+m+'/'+n)
 body=text('OUTPUTS/'+m+'/'+mf)
 sig=signal(k,y,loc,body)
 t=sig['events'];ss=sig['states']
 def target(x):
  dst=x['resolved'];return (x['location']['unit'] or '—')+' · '+place(dst) if len(x['display_targets'])<=1 else '并行 · '+place(dst)
 res=Counter(x['kind'] for x in t)
 notes=sig['issues'][:]
 s0=sig['analysis']
 if not s0['ordered'] or s0['complete_five']!=loc['steps']:notes.append(['—',f"Stage 五项齐全 {s0['complete_five']}/{loc['steps']}，顺序核验 {s0['ordered']}"])
 q=get('EVENTS.json')[m]['issues'][k]
 tool=[row for row in sig['units'] if row['kind']=='tool']
 cnt=Counter(calls=y['calls'],rounds=y['rounds'],trajectories=1,submitted=int(loc['tail']=='Final'),partial=int(loc['tail'] not in ('Final',None)),rows=len(tool),units=len(sig['units']),blank=sum(not row['events'] for row in tool),multi=sum(len(row['events'])>1 for row in tool),mapped=sum(bool(x['resolved']) for x in t),state=len(ss),parse_fail=q['failed'],illegal=q['invalid'],unmapped=q['unmapped'],unmapped_state=q['unmapped_state'],all_events=len(t),m3_covered=s0['covered'],m3_terminals=int(s0['terminal_body']))
 cnt.update(res)
 ct=[x for x in m3cost['attempts'] if x['key']==k]
 cnt.update(attempts=len(ct),retries=len(ct)-1,empty=sum(x['empty'] for x in ct),long=sum(x['long'] for x in ct),marker=sum(x['marker'] for x in ct))
 for v in ct:
  if v['empty'] or v['long'] or v['marker'] or v['attempt']>1:notes.append(['M3',str(v)])
 nav=['[返回索引](../INDEX.md)','[工程报告](../REPORT.md)']
 if ix:nav.append('[上一题]('+order[ix-1]+'.md)')
 if ix+1<len(order):nav.append('[下一题]('+order[ix+1]+'.md)')
 links=['[M3 请求](../REQUESTS/'+m+'/'+n+')','[原始响应](../RAW/'+m+'/'+n+')','[思考文本](../THINK/'+m+'/'+k+'.txt)','[正式输出](../OUTPUTS/'+m+'/'+mf+')','[逐行解析](../PARSED/'+n+')','[真实位置](../MAPPED_OUTPUTS/'+m+'/'+n+')','[逐阶段信号](../SIGNALS/'+n+')']
 if auto:
  ques=get('QUESTIONS/'+n)['question']
  after=get('NEEDS_REF/'+n)['needs'];needs=len(after)
  parsed=get('U6T/PARSED/'+arm+'/'+n)
  hits=sum(x['match']['exact'] for x in parsed['data']['items'])
  cnt.update(needs=needs,quotes=hits,uformat=int(parsed['ok']),autotraj=1)
  if not parsed['ok'] or uinfo[k]['flags']:notes.append(['U6T',str(parsed['data']['errors'])+str(uinfo[k]['flags'])])
  for r in parsed['data']['items']:
   if not r['match']['exact']:notes.append(['U6T',r['raw']['id']+' 引文不是原题的连续子串'])
  led=get('LEDGERS/'+n)
  cnt.update(evidence=len(led['evidence']),cognition=len(led['cognition']),no_info=len(led['no_info']))
  for line in audit[k]['exceptions']:notes.append(['历史源与冻结接口',js(line)])
  for job,rows in struc['issues'].items():
   if job.startswith(k+'/'):notes.append([job,len(rows).__str__()+' 项，见 STRUCTURE.json'])
  for req in m2cost:
   if req['key'].startswith(k+'/') and (req['reasons'] or req['attempt']>1 or req['finish']=='length'):notes.append([req['key'],str(req)])
  plan=get('PLAN_M2.json')
  for job,v in plan['skips'].items():
   if '/'+k+'/' in job:notes.append([job,'计划跳过 · '+v])
  for name in ['evidence','cognition']:write('LEDGER_'+name.upper()+'/'+n,led[name])
  links.extend(['[需求解析](../U6T/PARSED/'+arm+'/'+n+')','[需求请求](../U6T/REQUESTS/'+arm+'/'+n+')','[需求思考](../U6T/THINK/'+arm+'/'+k+'.txt)','[M2 请求](../M2_REQUESTS/'+k+'/)', '[M2 原始响应](../run/RAW_M2IND/pass1/'+k+'/)', '[账本](../LEDGERS/'+n+')'])
  sections=[tab('编号 需求 英文引文',[[r.get('id','缺失'),esc(r['text']),esc(r['quote'])] for r in after]),'<details><summary>U6T 正文原文</summary>',block(text('U6T/OUTPUTS/'+arm+'/'+mf)),'</details>']
  chain=text('CHAINS/'+mf)
  cols=[headings(chain)]
  write('M2_LEDGER_LINKS/'+n,dict(events=audit[k]['stage_map'],evidence=led['evidence'],cognition=led['cognition']))
 else:
  inp=text('FIXED/'+mf)
  assert inp==mm['messages'][1]['content']
  ques=inp.split('### 原题\n')[1].split('### 原题信息需求')[0].strip()
  sections=['未运行 U6T。历史需求见第 5 节原封不动的固定输入。']
  cols=['未运行 M2。历史四列仅出现在固定输入中，不计作本次生成。']
  needs='—'
  links.append('[固定输入](../FIXED/'+mf+')')
  notes.append(['授权边界','仅 M3。未触碰原始轨迹、测试分片或标准答案，R/e 来自固定输入。'])
 sig.update(roster=y,notes=notes,metrics=cnt)
 write('SIGNALS/'+n,sig)
 v0=tag+' · '+('完整自动流程' if auto else '固定输入，仅 M3')
 content=['# '+k,' · '.join(nav),f"**{v0}**　{y['dataset']} · 题号 {y['qid']} · 运行 {y['run']} · 作业 {y['job']}",' · '.join(links),
 '## 1. 原始题目',ques,'## 2. U6T 实际生成的信息需求清单',*sections,
 '## 3. Agent 原始解题轨迹',*rawpage(k,y),'## 4. M2 实际生成的完整四列思维链',*cols,
 '## 5. M3 实际输入','<details><summary>System 全文 · P20.1</summary>',block(mm['messages'][0]['content']),'</details>','### User 全文',block(mm['messages'][1]['content']),
 '## 6. M3 完整正式输出',block(body),'## 7. M3 信用事件汇总表',
 tab('编号 类别 需求 候选或关系 具体行为 证据或历史位置 成立理由 原始位置 真实归属',[[x['id'],x['kind'],*[esc(x[s]) for s in ('need','candidate','behavior','evidence','basis','position')],target(x)] for x in t]),
 '## 8. M3 状态变化记录',tab('编号 需求 候选 h s 变化 证据 成立依据 原位置 真实归属',[[x['id'],*[esc(x[s]) for s in ('need','candidate','h','s','behavior','evidence','basis','position')],target(x)] for x in ss]),
 '## 9. 按真实时间顺序整理的信用事件','同一生成轮内的并行调用按原始顺序展示。并列调用编号表示该轮包含的调用，不把一条事件复制到多个调用。第四列按下一次真实生成归属。空行保留。']
 if not auto:content.append('固定输入同一 R 可有多行。仅能归属到下一轮的第四列，在该轮首行列一次，具体 e 未指定。')
 content.append(tab('单元 真实轮与调用 P-ret P-use E O W 事件原文（行为） STATE编号',[[r['unit'],place(r),*[sum(a1['kind']==cat for a1 in r['events']) or '' for cat in labels],'<br>'.join(a1['id']+' · '+esc(a1['behavior']) for a1 in r['events']),', '.join(a1['id'] for a1 in r['states'])] for r in sig['units']]))
 if sig['unmapped'] or sig['unparsed']:content+=['### 未解析或未唯一定位原行',block('\n'.join(x['raw'] for x in sig['unmapped']+sig['unparsed']))]
 content+=['## 10. 原始终止情况及工程异常',block(y['stop']),f"历史结局字段 {y.get('outcome','未读取')}，工具调用 {y['calls']} 次，真实生成 {y['rounds']} 轮。",'[原始字段核对](../ROUND_AUDIT.json) · [M2 结构记录](../STRUCTURE.json) · [M3 解析与映射](../EVENTS.json)',tab('行或模块 记录',[[n0,esc(msg)] for n0,msg in notes]) if notes else '未记录工程异常。']
 if notes:problems[k]=notes
 write('READ/'+mf,fmt(content))
 index.append([f'[{k}](READ/{mf})',tag,y['rounds'],y['calls'],needs,*[cnt[c] for c in labels],len(ss),f'[记录](SIGNALS/{n})'])
 tstats[k]=cnt
print('rendered',len(index))
for groupname in ['NEW20C','BCP自动','BCP固定','BCP全部','完整自动','全量']:
 chosen=[k for k in roster if group(k)==groupname or groupname=='BCP全部' and k.startswith('BCP') or groupname=='完整自动' and roster[k]['auto'] and k in logs or groupname=='全量']
 agg[groupname]=sum((tstats[k] for k in chosen),Counter())
def stat(h,keys):
 return table(['范围']+h.split(),[[g]+[v[t] for t in keys.split()] for g,v in agg.items()])
u=get('U6T/STATS.json');st=Counter(get('STRUCTURE.json')['counts']);plan=get('PLAN_M2.json');cost=get('COST/SUMMARY.json')
cov=get('COVERAGE.json')
assert len(cov)==len(au)-1 and sum(x['stages'] for x in cov.values())==253
assert sum(x['raw_bodies'] for x in cov.values())==plan['count']
assert len(roster)==40 and len(index)==40 and agg['全量']['calls']==327
d=agg['完整自动'];f=agg['BCP固定'];tot=agg['全量']
def joinstr(c):return '、'.join(k+' × '+str(v) for k,v in sorted(c.items())) or '无'
ualert=Counter(tag for q0 in uinfo.values() for tag in q0['flags'])
rsrc=get('ROUND_AUDIT.json')
orig=sum([Counter(v['counts']) for v in rsrc.values()],Counter())
cs=get('COST/m2.json')
m3=m3cost
alerts=Counter(p['code'] for k0 in logs for p in get('PARSED/'+k0+'.json')['conversion']['issues'])
def pc(v):return f"{v:.1%}"
sv=[]
for title,sysm in [('U6T',u),('M2',cs),('M3',m3)]:
 met=sysm['metrics']
 sv.append([title,*[pc(x) for x in met['peak_kv_fraction']],met['preemptions'],met['telemetry_failures']])
def link(k):return f'[{k}](READ/{k}.md)'
indexdoc=['# E2E-40-01 · 40 题审查索引','[报告](REPORT.md) · [异常定位](EXCEPTIONS.md) · [机器可读信号](SIGNALS/) · [输入清单](ROSTER.json)',
'每题文档包含生成过程、请求、输出、原始位置和映射。BCPNEW20 的 09、16、17 仅限固定输入 M3，需求栏记为 —。']
for group0 in ['NEW20C','BCP自动','BCP固定']:
 indexdoc+=['## '+group0,table(hdr,[r for r in index if r[1]==group0])]
write('INDEX.md',fmt(indexdoc))
write('EXCEPTIONS.md',fmt(['# 工程异常与边界','[逐列原始告警](STRUCTURE.json) · [未解析及未映射原行](EVENTS.json) · [输入对照](ROUND_AUDIT.json) · [应跳过的片段](PLAN_M2.json)',
 '下列定位包含计划跳过和权限边界，不能直接视为失败数。',*['## '+k+'\n\n'+link(k)+'\n\n'+tab('行或模块 记录',[[x,esc(j)] for x,j in v]) for k,v in problems.items()]]))
write('STATS.json',dict(coverage=dict(planned_auto=37,auto=36,blocked_u6=['new20c_11'],fixed=3,m3_dispatched=39),needs=dict(requests=37,items=sum(z['items'] for z in uinfo.values()),quote_exact=235,sent_to_m2=d['needs'],valid=d['uformat']),groups=agg,per_question=tstats,monitor=sv,cost=cost,m2_structure=st,m3_alerts=alerts,source=orig,needs_flags=ualert,notes=problems))
timing=get('COST/TIMING.json')
parts=[f"40 条轨迹中，完整自动流程覆盖 36/37 条（97.30%），记录 {d['all_events']} 条事件和 {d['state']} 条独立 STATE，3 条固定输入另记录 {f['all_events']} 条事件和 {f['state']} 条独立 STATE。new20c_11 仅有 U6T 输出，第二项缺少 id，原样保留，未计作无事件轨迹。",
'# E2E-40-01','[40 题索引](INDEX.md) · [全量数字](STATS.json) · [异常定位](EXCEPTIONS.md) · [逐阶段原始信号](SIGNALS/)',
'## 1. 样本与覆盖',
stat('轨迹 生成轮R 调用e 工具行S 真实尾部生成在内的单元数 交卷 末尾未完成','trajectories rounds calls rows units submitted partial'),
'NEW20C 的 173 是工具阶段数，190 是不含交卷工具的检索和打开调用数。BCPNEW20 的 137 是调用数。自动流程按冻结接口将同一生成轮的并行工具调用列在同一个 Stage。固定输入按原表保留每个调用一行。主表的合计用于盘点文件和事件，不能当成同一实验条件。',
'NEW20C 原生轨迹和终止记录分别对照历史名册和冻结版，BCP 自动组对照 5691e5b2 的 17 个 Git blob、题目、运行号、调用顺序和终止码。BCPNEW20_09、_16、_17（78、92、317）不在训练名单，只按固定输入校验哈希。其 24 轮、29 个调用、终止描述由历史固定表计出，未打开其原始轨迹、原始返回或测试分片，不报告独立原始核验。未用盲审新题。',
'[调度前后逐文件凭据](VERIFY.json) · [源版本](SOURCES.json) · [原生轨迹](TRAJECTORIES/) · [位置](LOCATIONS.json) · [固定输入](FIXED/)',
'## 2. 版本与接口',
'Qwen3.8-27B，vLLM 0.19.1，4 张 A800，TP2 × 2，上下文 98,304，temperature 0.6，top_p 0.95，不传 seed。每次 max_tokens 为上下文减实际输入。聊天模板和 8 个推理源文件 SHA-256 与冻结配置一致，18 份权重指纹见 [记录](WEIGHT_SHA256.json)。历史配置只提供模型路径，未宣称历史权重逐分片复核。',
*['- '+d0+' · '+sha0 for sha0,d0 in get('SOURCES.json')['commits']],
'U6T 开思考，MTP 2，37 个请求独立生成一次。唯一 user 内容为英文原题。原样保留引文，冻结接口只展示需求编号和中文文本。M2 禁用 MTP，每副本并发 48，C3、C4、C1、C2 顺序调度。C1、C2 关思考，C3 和 C4 预算各为 4096 和 1024。M3 使用 P20.1，开思考，MTP 2，每副本 10，不设思考预算。M2、M3 的服务配置不同，分阶段执行。未调用 M4、未算奖励、未做语义评价。',
'## 3. 需求与四列',
f"格式解析 {pct(d['uformat'],37)}，英文引文逐字命中 {pct(235,235)}，37 份共 235 项，其中 36 份下传 232 项。按题数见 [索引](INDEX.md)。U6T 空正文 0，截断 0，思考标记异常 0，重发 0。", 
tab('列 计划请求 有效结果 未完成 计划跳过 结构提示',[[c,plan['columns'][str(i)],st[c+'_calls'],plan['columns'][str(i)]-st[c+'_calls'],253-plan['columns'][str(i)],st[c+'_alert']] for i,c in enumerate(('C1','C2','C3','C4'),1)]),
f"证据账本 {d['evidence']} 条，认知 {d['cognition']} 条，无信息 {d['no_info']} 条。C3 文档编号不在对应输入集合 {st['C3_bad_doc']} 条。结构提示 {st['alerts']} 条，涉及 {st['prompted']} 份请求。渲染缺失 {sum(x['missing'] for x in cov.values())} 项，重复新增 {sum(x['duplicates'] for x in cov.values())} 项。无后续生成时按冻结程序跳过，未发请求。见 [覆盖](COVERAGE.json)。",
'历史源差异按原样记录。new20c_03 的 S2、S4 和 new20c_14 的 S3 多行标题造成相邻文档边界混入前一条内容。new20c_20 的 S4–S6 传入查询有第二行标签残片，历史冻结接口只取首行。使用已冻结的 20 份输入，没有修改接口或追补正文。BCP 自动组 4 个没有可见返回的调用保留空值。重复显示的文档片段用原 ID 加 @e调用号.顺序 后缀，与原始文档号对应关系见 [调用核验](ROUND_AUDIT.json)。',
'## 4. M3 事件与位置',stat('P-ret P-use E O W 事件 STATE 零事件行 多事件行','P-ret P-use E O W all_events state blank multi'),
stat('工具行分母 输出覆盖 解析失败 非法类型 未定位事件 未定位STATE','rows m3_covered parse_fail illegal unmapped unmapped_state'),
'事件按冻结解析器的原行逐条计数。STATE 只算显式独立行。总体含未定位事件，阶段分布只计可唯一定位的事件。零事件与多事件使用工具行分母，不含 Final 和末尾未完成生成。并列调用映射只到生成轮的记录不复制，列在该轮第一行并保留整组 e。所有定位仅按显示列、终局和原始调用关系机械映射。解析失败原行、文档编号、位置和状态告警详见异常定位。',
tab('冻结转换器提示 计数',alerts.items()),
'## 5. 实际成本',
f"从 U6T 服务启动至完成 M3 映射共 {timing['wall']:.1f} 秒，含服务加载与切换，三模块无重叠。每张卡显存采样峰值依次为 {', '.join(str(v['memory_max_mib']) for v in timing['gpus'].values())} MiB。按上轮实测，预计两种调度用时差距在 10% 以内，按用户规定采用冻结分阶段。见 [排程估算、分位数及实际硬件利用率](SCHEDULE.md)。",
tab('阶段 请求含重试 输入 思考 正文 总生成 窗口秒',[[k,*[v[f1] for f1 in ['attempts','input','reasoning','content','completion']],round(v['wall'],2)] for k,v in cost.items()]),
'总生成按服务端 usage，思考及正文取返回字段分别按同一分词器重分词，特殊标记和切分边界会造成差额。各窗口从该阶段首发到末条返回，不含加载，列并发重叠，不相加。',tab('模块 副本0峰值KV 副本1峰值KV 抢占 采集失败',sv),
f"M2 重试 {st['retries']}，截断 {st['truncated']}，空正文 {st['empty']}。M3 实际尝试 {tot['attempts']}，重试 {tot['retries']}，长生成 {tot['long']}，空正文 {tot['empty']}，思考标记异常 {tot['marker']}。各次响应原样保留。[逐次记录](COST/)。",
'## 工程异常 · U6T 交接',
'[new20c_11](READ/new20c_11.md) 的 U6T 返回 3 项，编号为 C1、缺失、C3，3 条引文逐字命中。finish_reason=stop，输入 318、生成 641 token，494 个正文字符，思考闭合。冻结接口报告 invalid need 2。U6 归档 quick_u6.py 第 204–220 行在所有请求返回后才解析，audit.py 第 21 行检查连续编号，原报告第 38 行也明确未修正或重发。未给第二项补编号，未把该题的 3 个工具阶段和 12 个 M2 请求计作已运行。作业步 246580.72 已完成全部 37 次 U6T 调用，交接时停止。后续作业步仅继续有效条目。全量盘点 40 条，原有 285 个工具展示行，310 个生成轮和 327 次调用。实际进入 M3 的 39 条共 282 个工具展示行，306 个生成轮和 324 次调用。NEW20C 和全量中的轨迹数、轮数与调用数按原始名册计，工具行、事件和 STATE 仅按进入 M3 的条目计。不因字段缺失自动修复、重采或补发。',
text('M2_EXCEPTIONS.md'),text('LENGTH.md'),
'## 6. 文件说明',
'离线从本轮 U6T 和 M2 原始记录重新执行冻结批处理。逐字节核对 36 份需求、链、账本和渲染输出，另核对 3 份历史固定输入。39 份 M3 请求去除 cache_salt 后按字段原顺序计算 SHA-256，39 份位置映射重新生成并比对文件哈希，记录见 [VERIFY.json](VERIFY.json)。',
'每条轨迹用同一文件名跨目录关联。U6T 下为分解请求、RAW、THINK、OUTPUTS 和解析。M2_REQUESTS 和 run/RAW_M2IND 保存四列请求、原始响应及尝试记录。CHAINS、LEDGERS、RENDERED 为本次组装结果。REQUESTS、RAW、THINK、OUTPUTS、PARSED、MAPPED_OUTPUTS 为 M3 记录。SIGNALS 保留逐阶段事件、真实 R/e、未映射记录和状态。无人工更改。结果只保存在项目内。']
write('REPORT.md',fmt(parts))
print('OK',agg,alerts,sv)
