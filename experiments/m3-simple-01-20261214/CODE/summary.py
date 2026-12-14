from parse_simple import *
v=read('STATS.json')
cfg=read('CONFIG.json')
p=v['jaccard'];e=v['events'];c=v['costs']
dg=v['diag01_ref'];gs=(*groups,'A0')
def pc(r):return '—' if r==None else f'{r:.2%}'
def ratio(r):return f"{r['n']}/{r['d']} ({pc(r['p'])})" if r and r['d'] else '—'
def table(*xs):return [render(xs),render(['---']*len(xs))]
def line(*xs):return render([str(x) for x in xs])
def score(k,r):
    return line(k,*[ratio(r.get(x)) for x in ['overall',*TYPES]])
def delta(g):
    n=sum(e[g]['counts'][x]-e['A0']['counts'][x] for x in TYPES if x!='O')
    return ('多' if n>0 else '少')+str(abs(n))+' 条' if n else '一样多'
out=[f"简短提示词两遍的事件键一致度为 {pc(p['S1-S2']['overall']['p'])}，去掉 04 后为 {pc(v['without04']['overall']['p'])}，剔除 O 后分别比 Pilot-11 {delta('S1')}、{delta('S2')}，含原中断和单条补发，两遍累计推理 {(c['S1']['wall']+c['S2']['wall'])/60:.2f} 分钟。",'',
'# M3-SIMPLE-01 · 整条轨迹单次判定','','本报告只统计程序可核对的记录。S1 和 S2 保持独立，不投票、不合并。A0 直接复用 [Pilot-11](https://github.com/slyfeness/ledgercredit-private-review/tree/'+COMMIT+'/experiments/m3-pilot-11-20261213/)。逐条原文见[三组并排记录](OUT/SIDE_BY_SIDE/)。','','## 事件键一致度','',*table('比较','总体',*TYPES)]
for nm,r in p.items():out.append(score(nm,r))
out.append(score('S1-S2 不含 04（19 条）',v['without04']))
out.append(score('S1-S2 去掉 O',v['paired_without_o']))
out+=['','按每条轨迹内（标签、原样需求 ID、映射后的真实单元）去重取集合，将各轨迹交集数量相加除以各轨迹并集数量之和。分母为空时留空。S1 对 S2 的主结果包含 O，涉及 A0 的两边都去掉 O。不能唯一映射的事件保留在计数和原文里，不构造位置。','',
f"[M3-DIAG-01](https://github.com/slyfeness/ledgercredit-private-review/blob/{dg['commit']}/experiments/m3-diag-01-20261213/REPORT.md) 逐行、全文可见的 A1/A2 为 {ratio(dg['overall'])}，该数字不含 O。整条和逐行的请求范围不同，仅列作参照。",'',
'## 按原始记录统计','',*table('组',*TYPES,'全部','去掉 O','重复键','重复 P-ret','重复 P-use','重复合计','表行解析失败','位置无法映射','标签越界','表外非空行')]
for g in gs:
    a=e[g]
    out.append(line(g,*a['counts'].values(),a['total'],a['total']-a['counts']['O'],a['repeated_keys'],*[a['extra_by_type'].get(t,0) for t in TYPES[:2]],a['extra'],a['failed'],a['unmapped'],a['invalid'],a['outside']))
out+=['','重复记功按同轨迹、同 P 类型、同需求 ID、同候选原文计数。每个键超出第一条的次数为重复数。保留重复行。按六列表格解析，列数异常、类型不在指定集合、映射不唯一分别记录。非表格文字另计。A0 的计数来自历史映射文件，未把其逐 Stage 分析当作表外行。','',
'发生位置由 Pilot-11 原版 mapping.py 的 locate 按 LOCATIONS.json 解析。若行号后直接写输入表格原列名，仅在映射时将列名换成列号（含第二列箭头前的“实际搜了什么列”），Sx（第x行，第y列）中两个行号相同才按同一行展开，保留原始坐标及原程序的提示。按本次行列坐标约定，Sx-1 至 Sx-4 读作行号与列号，Sx-Sy 不按单列处理。多坐标只允许唯一归属，不按标签猜位置。无效列号不补正。兼容表按旧接口重排六个字段，原接口独有的证据位置留空，状态列表为空。原始表行、原六列与行号均保留。无法映射及未解析表行附在并排材料末尾。统计明细见 [STATS.json](STATS.json)。','',
'位置字符串按上述方式展开的条数为 '+str({g:len(v['coordinate_aliases'][g]) for g in groups})+'，明细见 STATS.json 的 coordinate_aliases。','',]
for g in groups:
    m=[z for z in e[g]['issues'] if z['problem']=='unmapped']
    fifth=sum(bool(re.search(r'列\s*[5五]|[5五]\s*列',z['place'])) for z in m)
    out.append(f"- {g} 未唯一定位 {len(m)} 行，其中 {fifth} 行位置栏含“列5”或“第5列”等字面写法。逐行位置原文见 STATS.json，未将第五列猜改为第四列。")
out+=['','作为补充，若完全沿用 Pilot-11 的位置字符串解析，不展开任何新增坐标写法，结果如下。','',*table('比较','总体',*TYPES)]
for nm,r in v['pilot11_literal'].items():out.append(score(nm,r))
out+=['','## 未映射位置原文','','按组列出原始“发生位置”字段，不合并相同写法。点击行号可打开 Judge 原始正文。','']
for title,g,rows in [('S1 原有','S1',v['unmapped_original']['S1']),('S2 原有','S2',v['unmapped_original']['S2']),('S2 补发 04 新增','S2',v['unmapped_resumed'])]:
    out+=['### '+title+'（'+str(len(rows))+' 行）','']
    if not rows:
        out+=['无。','']
        continue
    out+=table('序号','轨迹','正文行','发生位置原文')
    for j,z in enumerate(sorted(rows,key=lambda z:(z['key'],z['line'])),1):
        k=z['key'];i=z['line']
        raw=P('OUTPUTS',g,k+'.md').read_text().splitlines()[i-1]
        field=re.split(r'(?<!\\)\|',raw.strip().removeprefix('|').removesuffix('|'))[3].strip()
        assert field==z['place']
        out.append(line(j,k,f'[L{i}](OUTPUTS/{g}/{k}.md#L{i})','`'+field+'`'))
    out+=['']
b=c['S2'];z=b['replay'];res=cfg['resume']
def yn(v):return '是' if v else '否'
out+=['## 成本和运行异常','',*table('组','返回数','墙钟秒','输入','思考','正文','总生成','单条中位秒','MTP 接受率','KV 峰值 0 / 1','抢占','截断','空正文','标记异常','补发')]
for g in gs:
    a=c[g]
    out.append(line(g,a['n'],round(a['wall'],2),a['input'],a['reasoning'],a['content'],a['completion'],round(a['median_s'],2),pc(a['accept']),' / '.join(map(pc,a['peak_kv'])) if a['peak_kv'] else '—',a['preempt'] if a['preempt'] is not None else '—',a['truncated'],a['empty'],a['marker_anomaly'],a['resends']))
out+=['','S1 与 A0 为整批实测。S2 分两段运行，墙钟为两段推理时长相加，不含停服间隔和服务启动，不能当作一次连续全并发的实测。按返回的 20 份回执汇总 token 和中位耗时。正文和思考分别重新分词，总生成用服务端计数，含边界符。','',
'### S2 中断和补发','','**new20c_04 中断：超过 25 分钟（旧规则）**。旧请求采用非流式返回，未收到响应体或用量。实际消耗未知，未按零估计。保留原请求、[超时记录](TIMEOUT.json) 和[可恢复的服务统计](METRICS/S2/INTERRUPTED.json)。未改动原有 39 份响应及对应正文。','',
f"原批次运行 {b['original_s']:.3f} 秒，已返回 19 条，首个可核实的请求发出至这 19 条最后返回用时 {b['first19_s']:.2f} 秒。按原服务约 10 秒一次的日志，双副本 KV 峰值分别约为 {' / '.join(map(pc,b['original_log_peak_kv']))}。全程日志的接受数、草拟数分别扣除 S1 实测增量，得到中断前已记入日志的 S2 接受率约 {pc(b['original_log_accept'])}。该估计包含被中断请求的生成，末段不足一个日志周期的部分可能未计入。原批次抢占计数未落盘，不推定为零。",'',
f"仅向原副本 {z['replica']} 原样补发 S2 的 new20c_04 一次，沿用 S2 缓存盐，耗时 {z['wall']:.2f} 秒。补发 MTP 接受率 {pc(z['accept'])}，双副本 KV 峰值 {' / '.join(map(pc,z['peak_kv']))}，抢占 {z['preempt']} 次。原 19 条正文和思考按离线分词器复算，先核对 S1 20/20 与服务端一致。",'',
*table('补发','输入','思考','正文','总生成','正文空','结束标记数','终止原因','长生成'),
line('04',z['input'],z['reasoning'],z['content'],z['completion'],yn(z['empty']),len(z['markers']),z['finish'],yn(z['truncated'] or z['context_limit'])),'',
'### 长生成','','当前停止线为单组 60 分钟、单条 45 分钟。触及 max_tokens 或上下文耗尽按自然返回保存，不重发。旧中断未收到终止原因，单独记录。','']
if not v['long']:out+=['40 个返回均未触及生成或上下文上限。','']
else:
    out+=table('组','轨迹','思考 token','正文空','出现结束标记','耗时秒')
    for y in v['long']:out.append(line(y['group'],y['key'],y['reasoning'],yn(y['empty']),yn(y['markers']),round(y['elapsed_s'],2)))
    out+=['']
out+=['' ,
'## 请求核验与服务配置','',f"提示词文件 SHA-256 为 `{sha(rawsys)}`，去掉最后一个 LF 后实际 system 为 `{sha(system.encode())}`。40 份 user 消息与 Pilot-11 实际请求和 INPUTS 字节一致。两遍 20 对完整请求仅缓存盐不同，发送前及保存后逐条核验。见[核验记录](REQUEST_AUDIT.json)。",'',
'默认配置＝M3-ENG-01 B。Qwen3.8-27B，vLLM 0.19.1，双 TP2，每副本并发 10，按 Pilot-11 原副本分配同时发出。组内共盐、组间换盐，顺序运行，S1 前后及单条补发前后确认空闲。旧 S2 在生成期间中断。温度 0.6，top_p 0.95，开思考，不传 seed 或思考预算，max_tokens 为 98304 减实际模板长度。前缀缓存开启，CUDA Graph 512，无客户端读取超时。'+('实际开启 MTP=2。' if cfg['mtp'] else 'MTP 服务启动失败，按约定两组均回退为关闭 MTP。'),'',
'两组完整请求仅相差缓存盐。历史 A0 是每副本并发 3、关闭 MTP、按轨迹分盐的旧调度，成本差异不能单独归因于提示词。A0 原有的逐 Stage 分析和状态输出要求也不同。','',
f"原作业步 {cfg['allocation']}.{cfg['step']}，启动至就绪 {cfg['seconds_to_ready']:.2f} 秒。补发作业步 {res['allocation']}.{res['step']}，启动至就绪 {res['seconds_to_ready']:.2f} 秒，MTP 开启为{yn(res['mtp'])}，停服显存 {cfg['final_gpu_mib']} MiB。保留原分配。",'',
'[提示词](PROMPT_M3_SIMPLE.md) · [请求](REQUESTS/) · [响应](RAW/) · [正文](OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [参数](CONFIG.json) · [成本及监测](METRICS/) · [代码](CODE/)','','## 按轨迹核对','']
for k in sorted(logs):
    out+=['### ['+k+'](OUT/SIDE_BY_SIDE/'+k+'.md)','',*table('比较','总体',*TYPES)]
    for nm,r in p.items():out.append(score(nm,r['by_trajectory'][k]))
    out+=['']
write('REPORT.md','\n'.join(out)+'\n')
