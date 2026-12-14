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
def total(g):return sum(c[x]['wall'] for x in g)
def numbers(g,f):return '/'.join(str(e[x]['counts']['W'] if f=='W' else e[x][f]) for x in g)
a,b=j(p)[:2];cost=total(groups)
def inc(k):return f'{k:+.2f}'
out=[f"温度从 0.6 调到 0.3 后，两遍事件键一致度从 {pc(a)} 变为 {pc(b)}（{inc(100*(b-a))} 个百分点），两档未映射行数分别为 {numbers(groups[:2],'unmapped')} 和 {numbers(groups[2:],'unmapped')}，W 记录分别为 {numbers(groups[:2],'W')} 和 {numbers(groups[2:],'W')}，四遍推理共 {cost/60:.2f} 分钟。",'',
'# M3-Pilot-13 · 整轨迹四遍对照','',
'20 条轨迹每遍各一次，四遍分开统计。主表使用指定的 [Pilot-12 原提交](https://github.com/slyfeness/ledgercredit-private-review/tree/'+src12+'/experiments/m3-pilot-12-20261214/) 的位置解析程序。P12-1 和 P12-2 直接读原始回执，离线复算与原映射文件逐字段一致。A0 直接复用 [Pilot-11](https://github.com/slyfeness/ledgercredit-private-review/tree/'+COMMIT+'/experiments/m3-pilot-11-20261213/)。','',
'## 事件键一致度','',*table('比较','总体',*TYPES)]
for k,m in p.items():out.append(measure(k,m))
out+=['','每条轨迹内对（类型、原样需求 ID、映射后真实位置）取集合。总体 Jaccard 为各轨迹交集数之和除以并集数之和。涉及 A0 时双方均剔除 O。无法定位的行保留并计入原始事件数，不构造事件键。每个温度只有一对重复运行，报告观察到的差值，不推断显著性或语义质量。','',
'## 事件及异常','',*table('组别',*TYPES,'合计','重复 P-ret','重复 P-use','解析失败','位置未映射','非法标签','表外非空行')]
for g in ALL:
    z=e[g]
    out.append(line(g,*z['counts'].values(),z['total'],*[z['extra_by_type'].get(t,0) for t in TYPES[:2]],z['failed'],z['unmapped'],z['invalid'],z['outside']))
out+=['','同一轨迹内，同一 P 类型、需求 ID 和候选原文的记录从第 2 次起计重复记功。未删除原行。第四列按 LOCATIONS.json 的实际生成归属定位，真实终局仅映射到存在的终局或末尾未完成生成。','',*table('新组','历史同遍','W 数变化','未映射行变化','未映射占全部事件')]
for g,h in zip(groups,prev*2):
    out.append(line(g,h,f"{e[g]['counts']['W']-e[h]['counts']['W']:+d}",f"{e[g]['unmapped']-e[h]['unmapped']:+d}",pc(e[g]['unmapped']/e[g]['total']) if e[g]['total'] else '—'))
out+=['','## 未映射位置原文','','以下为四遍所有未映射位置，不合并重复写法。链接指向 Judge 正文。','']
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
out+=['## 补充核对','',
'为区别解析程序版本的影响，另将相同原文交给 [Pilot-12 后续修订的解析程序](https://github.com/slyfeness/ledgercredit-private-review/commit/'+r['supplement_commit']+') 复算。此处只列程序统计，不替换主表和主映射文件。','',*table('组','原解析未映射','修订解析未映射')]
for g in (*groups,*prev):out.append(line(g,e[g]['unmapped'],r['revised']['events'][g]['unmapped']))
out+=['',*table('修订解析','总体',*TYPES)]
for k,m in r['revised']['jaccard'].items():out.append(measure(k,m))
out+=['','## 推理成本','',*table('组','请求含重发','墙钟秒','输入','思考','正文','总生成','中位秒','MTP 接受率','双副本 KV 峰值','抢占','截断','空正文','标记异常','重发')]
for g in ALL:
    v=c[g]
    out.append(line(g,v['n'],round(v['wall'],2),v['input'],v['reasoning'],v['content'],v['completion'],round(v['median_s'],2),pc(v['accept']),' / '.join(map(pc,v['peak_kv'])) if v['peak_kv'] else '—',v['preempt'] if v['preempt']!=None else '—',v['truncated'],v['empty'],v['marker_anomaly'],v['resends']))
out+=['',f"0.6 两遍 {total(groups[:2]):.2f} 秒，0.3 两遍 {total(groups[2:]):.2f} 秒。每遍从首次发出至最后一条返回，包括重发，不含模型加载、分词与离线处理。正文和思考分别重新分词，总生成按服务计数，包含边界符。MTP 接受率为接受与草拟 token 的计数增量之比。KV 每 2 秒采样。A0 历史配置为每副本并发 3、MTP 关。",'',
'## 长生成与重发','']
longs=[];issues=[]
for g in groups:
    z=c[g]
    items=read(P('METRICS',g,'COST.json'))['attempts']
    worst=max(items,key=lambda x:x['elapsed_s'])
    out.append(f"- {g} 最长耗时为 {worst['key']}，{worst['elapsed_s']:.2f} 秒，思考 {worst['reasoning']} token，正文 {worst['content']} token，终止原因 {worst['finish']}。")
    for x in items:
        if x['truncated'] or x['context_limit']:longs.append((g,x))
        if x['issues'] or x['attempt']==2:issues.append((g,x))
out+=['','按达到生成上限或上下文耗尽统计长生成，保留为自然返回，不重发。','']
if not longs:out+=['四遍均无长生成。','']
else:
    out+=table('组','轨迹','思考 token','正文为空','有结束标记','耗时秒','终止原因')
    for g,x in longs:out.append(line(g,x['key'],x['reasoning'],'是' if x['empty'] else '否','是' if x['markers'] else '否',round(x['elapsed_s'],2),x['finish']))
if not issues:out+=['四遍均无空正文、标记异常或重发。','']
else:
    out+=['',*table('组','轨迹','第几次','异常','终止原因','耗时秒')]
    for g,x in issues:out.append(line(g,x['key'],x['attempt'],','.join(x['issues']) or '无',x['finish'],round(x['elapsed_s'],2)))
out+=['','## 请求与资源核验','',
f"提示词文件 SHA-256 为 {sha(rawsys)}，只移除最后一个 LF，system SHA-256 为 {sha(system.encode())}。与 Pilot-12 仅两处插入。四遍 80 个 user 消息与 Pilot-11 输入逐字节相同，发送前和保存后已核验。相同温度只换盐，跨温度仅温度和盐不同。无投票和跨遍合并。",'',
'默认配置＝M3-ENG-01 B。Qwen3.8-27B，vLLM 0.19.1，双 TP2，前缀缓存开，CUDA Graph 512。'+('MTP=2。' if cfg['mtp'] else 'MTP 服务未能启动，回退为关闭 MTP。')+'每副本并发 10，每遍一次发出 20 条，沿用 Pilot-11/12 的副本分配。组内共享盐，组间换盐。top_p 0.95，开启思考，不传 seed 或思考预算，max_tokens 为 98304 减实际模板输入，不设客户端读取超时。单遍停止线 60 分钟，单请求 45 分钟。仅非长生成的空正文或思考标记异常原样重发一次。','',
f"作业步 {cfg['allocation']}.{cfg['step']}。启动至就绪 {cfg['seconds_to_ready']:.2f} 秒。每遍前后两个副本 running 和 waiting 均为 0。结束后已停止本次服务，显存 {cfg['final_gpu_mib']} MiB，保留常驻分配。",'',
'[提示词](PROMPT_M3_PILOT13.md) · [差异](PROMPT_AUDIT.json) · [请求核验](REQUEST_AUDIT.json) · [原始回执](RAW/) · [正文](OUTPUTS/) · [并排对照](OUT/SIDE_BY_SIDE/) · [位置映射](MAPPED_OUTPUTS/) · [统计](STATS.json) · [配置](CONFIG.json) · [代码](CODE/)','',
'## 按轨迹核对','',*table('轨迹',*p)]
for k in sorted(logs):out.append(line(f'[{k}](OUT/SIDE_BY_SIDE/{k}.md)',*[rate(x['by_trajectory'][k]['overall']) for x in p.values()]))
write('REPORT.md','\n'.join(out)+'\n')
print(out[0])

