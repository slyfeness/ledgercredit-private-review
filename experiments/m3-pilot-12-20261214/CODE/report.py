from parse_simple import *
v=read('STATS.json')
cfg=read('CONFIG.json')
p=v['jaccard'];e=v['events'];c=v['costs']
dg=v['diag01_ref'];gs=(*groups,'S1','S2','A0')
def pc(r):return '—' if r==None else f'{r:.2%}'
def ratio(r):return f"{r['n']}/{r['d']} ({pc(r['p'])})" if r and r['d'] else '—'
def table(*xs):return [render(xs),render(['---']*len(xs))]
def line(*xs):return render([str(x) for x in xs])
def score(k,r):
    return line(k,*[ratio(r.get(x)) for x in ['overall',*TYPES]])
def delta(g):
    n=sum(e[g]['counts'][x]-e['A0']['counts'][x] for x in TYPES if x!='O')
    return ('多' if n>0 else '少')+str(abs(n))+' 条' if n else '一样多'
out=[f"Pilot-12 两遍的事件键一致度为 {pc(p['P12-1 vs P12-2']['overall']['p'])}，与最简提示词对应遍为 {pc(p['P12-1 vs S1']['overall']['p'])}（20 条）和 {pc(p['P12-2 vs S2']['overall']['p'])}（19 条），剔除 O 后分别比 Pilot-11 {delta('P12-1')}、{delta('P12-2')}，两遍推理共 {(c['P12-1']['wall']+c['P12-2']['wall'])/60:.2f} 分钟。",'',
'# M3-Pilot-12 · 整条轨迹的信用事件','','P12-1 和 P12-2 是独立请求，未合并、未投票。S1、S2 只用 SIMPLE-01 的旧回执。A0 复用 [Pilot-11](https://github.com/slyfeness/ledgercredit-private-review/tree/'+COMMIT+'/experiments/m3-pilot-11-20261213/)。对照结果见[四组原行并排](OUT/SIDE_BY_SIDE/)。只检查事件和程序统计，不验收需求状态。','',
'**覆盖范围**  SIMPLE-01 的 S2 曾在 1,500 秒时停止，缺少 new20c_04。涉及 S2 的指标只使用双方都完成的 19 条，不把未返回视为没有事件，其余对照均为 20 条。未重跑对照。','',
'## 事件键一致度','',*table('比较','总体',*TYPES)]
for nm,r in p.items():out.append(score(nm+'（'+str(r['n'])+' 条）',r))
out+=['','在每条轨迹内按（标签、原样需求 ID、映射后的真实单元）取集合。各轨迹交集数之和除以并集数之和即为总体 Jaccard。两组均空时该轨迹不增加分母。含 A0 的比较在两边剔除 O，其他比较包含 O。原解析器未能映射的行保留在原始事件计数中，不构造位置。','',
'## 按原始记录统计','',*table('组','轨迹',*TYPES,'全部','去掉 O','重复键','重复 P-ret','重复 P-use','重复合计','表行解析失败','位置无法映射','标签越界','表外非空行')]
for g in gs:
    a=e[g]
    out.append(line(g,a['trajectories'],*a['counts'].values(),a['total'],a['total']-a['counts']['O'],a['repeated_keys'],*[a['extra_by_type'].get(t,0) for t in TYPES[:2]],a['extra'],a['failed'],a['unmapped'],a['invalid'],a['outside']))
out+=['','重复记功按同轨迹、同 P 类型、同需求 ID、同候选原文计数。每个键超出第一条的次数为重复数。保留重复行。按六列表格解析，列数异常、类型不在指定集合、映射不唯一分别记录。非表格文字另计。A0 的计数来自历史映射文件，未把其逐 Stage 分析当作表外行。','',
'发生位置由 Pilot-11 原版 mapping.py 的 locate 按 LOCATIONS.json 解析。若行号后直接写输入表格原列名，仅在映射时将列名换成列号（含第二列箭头前的“实际搜了什么列”），Sx（第x行，第y列）中两个行号相同才按同一行展开，保留原始坐标及原程序的提示。按本次行列坐标约定，Sx-1 至 Sx-4 读作行号与列号，Sx-Sy 不按单列处理。多坐标只允许唯一归属，不按标签猜位置。无效列号不补正。兼容表按旧接口重排六个字段，原接口独有的证据位置留空，状态列表为空。原始表行、原六列与行号均保留。无法映射及未解析表行附在并排材料末尾。统计明细见 [STATS.json](STATS.json)。','',
'位置字符串按上述方式展开的条数为 '+str({g:len(v['coordinate_aliases'][g]) for g in groups})+'，明细见 STATS.json 的 coordinate_aliases。','',]
for g in groups:
    m=[z for z in e[g]['issues'] if z['problem']=='unmapped']
    compact=sum(bool(re.fullmatch(r'S\d+(?:\([1-4]\)|:[1-4])',z['place'])) for z in m)
    out.append(f"- {g} 沿用原解析器未能映射 {len(m)} 行。其中 {compact} 行单独写作 S数字(列号) 或 S数字:列号。还有同格多位置及带括注的终局写法。位置原文见 STATS.json，未另改规则。")
out+=['','作为补充，若完全沿用 Pilot-11 的位置字符串解析，不展开任何新增坐标写法，结果如下。','',*table('比较','总体',*TYPES)]
for nm,r in v['pilot11_literal'].items():out.append(score(nm,r))
out+=['','## 成本和运行异常','',*table('组','调用','墙钟秒','输入','思考','正文','总生成','单条中位秒','MTP 接受率','KV 峰值 0 / 1','抢占','截断','空正文','标记异常','重发')]
for g in gs:
    a=c[g]
    out.append(line(g,a['n'],round(a['wall'],2) if a['wall'] is not None else '1500 超时',a['input'],a['reasoning'],a['content'],a['completion'],round(a['median_s'],2),pc(a['accept']),' / '.join(map(pc,a['peak_kv'])) if a['peak_kv'] else '—',a['preempt'] if a['preempt'] is not None else '—',a['truncated'],a['empty'],a['marker_anomaly'],a['resends']))
out+=['','正式墙钟从本组最早发出至最晚返回，包括原样重发，不包括服务启动、模板分词及离线检查。正文、思考分别重新分词，总生成按服务计数，含边界符。MTP 接受率取两副本接受和草拟 token 的增量比。KV 每两秒采样。A0 为历史整条运行记录。S2 只累计 19 条已返回请求，另有一条超时的实际生成消耗未知。S2 思考与正文按原模型分词器离线重算，先在 S1 对照 20/20 一致，S2 没有完整服务遥测。详见 [SIMPLE 成本](SIMPLE_COST.json) 和 [对照回执哈希](SIMPLE_AUDIT.json)。','']
for g in groups:
    a=c[g]
    out.append(f"- {g} 两副本同时运行峰值 {a['peak_running']}，首次发出 20 条用时 {a['initial_dispatch_span_s']:.3f} 秒，遥测采样错误 {a['sample_errors']}。")
    for z in a['issues']:
        out.append(f"- {g} {z['key']} 第 {z['attempt']} 次，异常 {z['issues']}，结束原因 {z['finish']}，总生成 {z['completion']}。")
    out.append(f"- {g} 最终 20 份响应中空正文 {a['final']['empty']}，思考标记异常 {a['final']['marker_anomaly']}，截断 {a['final']['truncated']}。")
out+=['','空正文或结束标记异常只重发一次。保留每次原响应，重发时首次响应另存于 RAW/RETRIED。仅最终响应进入表格。','',
'## 请求核验与服务配置','',f"提示词文件 SHA-256 为 `{sha(rawsys)}`，去掉最后一个 LF 后实际 system 为 `{sha(system.encode())}`。40 份 user 消息与 Pilot-11 实际请求和 INPUTS 字节一致。两遍 20 对完整请求仅缓存盐不同，发送前及保存后逐条核验。见[核验记录](REQUEST_AUDIT.json)。",'',
'默认配置＝M3-ENG-01 B。Qwen3.8-27B，vLLM 0.19.1，双 TP2，每副本并发 10，按 Pilot-11 原副本分配同时发出。组内共盐、组间换盐，顺序运行，组前组后两个副本运行、等待均为 0。温度 0.6，top_p 0.95，开思考，不传 seed 或思考预算，max_tokens 为 98304 减实际模板长度。前缀缓存开启，CUDA Graph 512，无客户端读取超时。'+('实际开启 MTP=2。' if cfg['mtp'] else 'MTP 服务启动失败，按约定两组均回退为关闭 MTP。'),'',
'两组新请求相互只差盐。SIMPLE-01 服务已退出，Pilot-12 在同一个新作业步运行两遍。与 SIMPLE-01 使用相同的分配、解析器和位置程序，仅新换提示词、按组换盐并据实际模板长度重新计算生成空间。历史 A0 是每副本并发 3、关闭 MTP、按轨迹分盐的旧调度，成本差异不能单独归因于提示词。A0 原有的逐 Stage 分析和状态输出要求也不同。','',
f"作业步 {cfg['allocation']}.{cfg['step']}，服务启动至就绪 {cfg['seconds_to_ready']:.2f} 秒，停服显存 {cfg['final_gpu_mib']} MiB。保留原分配。",'',
'[提示词](PROMPT_M3_PILOT12.md) · [请求](REQUESTS/) · [响应](RAW/) · [正文](OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [参数](CONFIG.json) · [成本及监测](METRICS/) · [代码](CODE/)','','## 按轨迹核对','']
for k in sorted(logs):
    out+=['### ['+k+'](OUT/SIDE_BY_SIDE/'+k+'.md)','',*table('比较','总体',*TYPES)]
    for nm,r in p.items():out.append(score(nm,r['by_trajectory'][k]) if k in r['by_trajectory'] else line(nm,'缺回执',*['—']*len(TYPES)))
    out+=['']
write('REPORT.md','\n'.join(out)+'\n')
