from baseline import *
r=read('STATS.json')
cfg=read('CONFIG.json')
p=r['jaccard'];e=r['events'];z=r['combined']
def pc(x):return '—' if x is None else f'{x:.2%}'
def line(*x):return render(list(map(str,x)))
def table(*x):return [line(*x),line(*['---']*len(x))]
def n(pair):return '/'.join(str(e[g]['total']) for g in pair)
a=p['P16-1 vs P16-2']['overall']['p']
b=r14['jaccard']['P14-1 vs P14-2']['overall']['p']
c=r15['jaccard']['P15-1 vs P15-2']['overall']['p']
out=[f"Pilot-16 两遍分别记录 {n(groups)} 条事件，Pilot-15 为 {n(recent)} 条，Pilot-14 为 {n(prev)} 条，Pilot-16 的两遍事件键一致度为 {pc(a)}，相较前两版分别变化 {(a-c)*100:+.2f} 和 {(a-b)*100:+.2f} 个百分点。",'',
*table('Jaccard','总体',*TYPES)]
for pair,d in p.items():
    out.append(line(pair,*[pc(d[k]['p']) for k in ['overall',*TYPES]]))
out+=['',*table('组',*TYPES,'总数','重复记功','解析失败','未映射','非法标签','表外行')]
for g in ALL:
    x=e[g]
    out.append(line(g,*[x['counts'][j] for j in TYPES],x['total'],x['extra'],x['failed'],x['unmapped'],x['invalid'],x['outside']))
out+=['',*table('同遍变化',*TYPES,'合计')]
for g,h in zip(groups*2,controls):
    out.append(line(g+' − '+h,*[f"{e[g]['counts'][j]-e[h]['counts'][j]:+d}" for j in TYPES],f"{e[g]['total']-e[h]['total']:+d}"))
out+=['','各轨迹按类型、需求 ID 和真实位置取集合，交并集计数分别求和。未映射行保留在事件数中，无法参与位置匹配。重复记功按同轨迹、同 P 类型、需求 ID 和候选从第二次起计。','',
*table('40 条合并墙钟秒','思考 token','正文 token','总生成','中位秒','MTP 接受率','两副本 KV 峰值','抢占'),
line(round(z['wall'],2),z['reasoning'],z['content'],z['completion'],round(z['median_s'],2),pc(z['accept']),' / '.join(map(pc,z['peak_kv'])),z['preempt']),'',
*table('实际请求','截断','空正文','标记异常','重发','长生成'),
line(z['n'],z['truncated'],z['empty'],z['marker_anomaly'],z['resends'],z['long_generations']),'']
if z['issues']:
    out+=table('遍次','轨迹','请求序号','思考','正文','结束标记数','耗时秒','结束原因','异常')
    for x in read('METRICS/COST.json')['attempts']:
        if x['attempt']==2 or x['issues'] or x['truncated'] or x['context_limit']:
            out.append(line(x['group'],x['key'],x['attempt'],x['reasoning'],x['content'],len(x['markers']),round(x['elapsed_s'],2),x['finish'],','.join(x['issues']) or '—'))
    out.append('')
out+=[f"默认配置＝M3-ENG-01 B，沿用 Pilot-14 每副本并发 20，40 条同时发出，两遍仅换盐。40 条 user 消息与 Pilot-11 字节一致，Pilot-14 和 Pilot-15 的 80 份原始输出用同版程序离线复算一致。含重发成本，墙钟不含加载。服务步 {cfg['allocation']}.{cfg['step']} 退出后四卡 {cfg['final_gpu_mib']} MiB。",'',
'[逐条并排](OUT/SIDE_BY_SIDE/) · [与 Pilot-14 的差异](PROMPT_DIFF_P14_P16.txt) · [与 Pilot-15 的差异](PROMPT_DIFF_P15_P16.txt) · [请求核验](REQUEST_AUDIT.json) · [统计和异常](STATS.json) · [逐条成本](METRICS/COST.json) · [Pilot-14](https://github.com/slyfeness/ledgercredit-private-review/tree/'+src14+'/experiments/m3-pilot-14-20261214/) · [Pilot-15](https://github.com/slyfeness/ledgercredit-private-review/tree/'+src15+'/experiments/m3-pilot-15-20261214/)']
write('REPORT.md','\n'.join(out)+'\n')
print(out[0])
