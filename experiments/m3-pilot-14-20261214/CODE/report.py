from baseline import *
r=read('STATS.json')
cfg=read('CONFIG.json')
p=r['jaccard'];e=r['events'];c=r['costs']
def pc(a):return '—' if a==None else f'{a:.2%}'
def rate(a):return '—' if not a or not a['d'] else f"{pc(a['p'])} ({a['n']}/{a['d']})"
def line(*x):return render(list(map(str,x)))
def table(*x):return [line(*x),line(*['---']*len(x))]
def measure(name,v):return line(name,*[rate(v.get(t)) for t in ['overall',*TYPES]])
def j(v):return [m['overall']['p'] for m in v.values()]
z=r['combined']
a,b=[p[x+' vs '+y]['overall']['p'] for x,y in [groups,hist]]
out=[f"温度 {choice['temperature']} 下两遍事件键一致度为 {pc(a)}，比同口径 Pilot-13 变化 {100*(a-b):+.2f} 个百分点，两遍分别有 {e[u]['unmapped']} 和 {e[v]['unmapped']} 行未映射，40 条合并耗时 {z['wall']:.2f} 秒。",'',
'# M3-Pilot-14','',
f"Pilot-13 原口径下 0.6 和 0.3 的两遍一致度为 {pc(choice['T06'])} 和 {pc(choice['T03'])}，长生成、空正文或结束标记异常的请求数分别为 {choice['abnormal_attempts'][0]} 和 {choice['abnormal_attempts'][1]}（含重发）。两档相差 1.58 个百分点，低于 3 个百分点，且仅 0.3 出现上述异常，按约定选 0.6。下表统一用修复后的位置解析程序复算六列表格，A0 复用已映射事件。",'',
*table('事件键 Jaccard','总体',*TYPES)]
for k,m in p.items():out.append(measure(k,m))
out+=['','每条轨迹内按类型、需求 ID 和映射位置取集合，交集与并集分别跨轨迹求和。与 A0 比较时双方剔除 O。未映射行保留在原始计数中，重复记功按同轨迹同 P 类型、需求 ID、候选第二次起计。','',
*table('组别',*TYPES,'总计','重复记功','未映射','解析失败','非法标签','表外行')]
for g in ALL:
    x=e[g]
    out.append(line(g,*[x['counts'][j] for j in TYPES],x['total'],x['extra'],x['unmapped'],x['failed'],x['invalid'],x['outside']))
out+=['','## 并发与成本','',*table('合并请求含重发','思考','正文','总生成','中位秒','MTP 接受率','KV 峰值','抢占','截断','空正文','标记异常','重发'),
line(z['n'],z['reasoning'],z['content'],z['completion'],round(z['median_s'],2),pc(z['accept']),' / '.join(map(pc,z['peak_kv'])),z['preempt'],z['truncated'],z['empty'],z['marker_anomaly'],z['resends']),'',
f"默认配置＝M3-ENG-01 B，每副本并发提高到 20。两遍各用独立盐，一次发出，首批发出跨度 {z['initial_dispatch_span_s']:.3f} 秒。40 份用户消息与 Pilot-11 逐字节相同，发送前后均核验。两个副本运行前后排队与运行数均为零。合并墙钟含重发，不含加载和离线核对。思考和正文分开计数，生成量含边界符。",'',
f"Pilot-13 已自动停服。本轮服务作业步 {cfg['allocation']}.{cfg['step']}，结束后显存 {cfg['final_gpu_mib']} MiB。",'',
'## 逐条耗时与 token','',*table('轨迹','遍次','请求序号','输入','思考','正文','总生成','秒','结束原因','异常','结束标记数')]
for item in sorted(read('METRICS/COST.json')['attempts'],key=lambda x:(x['key'],x['group'],x['attempt'])):
    out.append(line(item['key'],item['group'],item['attempt'],item['input'],item['reasoning'],item['content'],item['completion'],round(item['elapsed_s'],2),item['finish'],('长生成 ' if item['truncated'] or item['context_limit'] else '')+(', '.join(item['issues']) or '—'),len(item['markers'])))
out+=['','长生成按达到输出上限或上下文耗尽统计，不重发。其他空正文或标记异常只原样重发一次。','',
'## 未映射位置原文','']
for g in groups:
    z=e[g]
    out+=['### '+g+'（'+str(z['unmapped'])+' 行）','']
    if not z['unmapped']:out+=['无。',''];continue
    out+=table('轨迹','正文行','发生位置原文','解析提示')
    for x in sorted([q for q in z['issues'] if q['problem']=='unmapped'],key=lambda q:(q['key'],q['line'])):
        k=x['key'];i=x['line']
        source=P('OUTPUTS',g,k+'.md').read_text().splitlines()[i-1]
        assert x['place'] in source
        out.append(line(k,f'[L{i}](OUTPUTS/{g}/{k}.md#L{i})',chr(96)+x['place']+chr(96),'、'.join(x['reason'])))
    out.append('')
out+=['[实际提示词](PROMPT_M3_PILOT14.md) · [六项差异](PROMPT_DIFF.md) · [请求核验](REQUEST_AUDIT.json) · [原始响应](RAW/) · [并排对照](OUT/SIDE_BY_SIDE/) · [位置映射](MAPPED_OUTPUTS/) · [统计](STATS.json) · [配置](CONFIG.json) · [逐请求成本](METRICS/COST.json)']
write('REPORT.md','\n'.join(out)+'\n')
print(out[0])
