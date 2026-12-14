from baseline import *
r=read('STATS.json')
cfg=read('CONFIG.json')
p=r['jaccard'];e=r['events'];z=r['combined']
def pc(x):return '—' if x is None else f'{x:.2%}'
def line(*x):return render(list(map(str,x)))
def table(*x):return [line(*x),line(*['---']*len(x))]
def n(pair):return '/'.join(str(e[g]['total']) for g in pair)
a=p['P17-1 vs P17-2']['overall']['p']
out=[f"Pilot-17 两遍的事件键一致度为 {pc(a)}，分别记录 {n(groups)} 条事件，Pilot-11 历史 A0 记录 {e['A0']['total']} 条。",'',
*table('Jaccard','总体',*TYPES)]
for pair,d in p.items():
    out.append(line(pair,*[pc(d[k]['p']) for k in ['overall',*TYPES]]))
out+=['',*table('组',*TYPES,'事件总数','独立 STATE','重复记功','解析失败','事件未映射','STATE 未映射','非法标签')]
for g in ALL:
    x=e[g]
    out.append(line(g,*[x['counts'][j] for j in TYPES],x['total'],x['states'],x['extra'],x['failed'],x['unmapped'],x['unmapped_state'],x['invalid']))
out+=['','按轨迹对类型、需求 ID、真实位置取集合，交并集计数分别求和，含 O。无法映射的记录只计原始数量。STATE 仅统计原始独立行。重复记功按同轨迹、同 P 类型、需求 ID 和候选从第二次起计。非法标签与表格格式解析失败分列。','',
*table('P17 合并墙钟秒','思考 token','正文 token','总生成','中位秒','MTP 接受率','两副本 KV 峰值','抢占'),
line(round(z['wall'],2),z['reasoning'],z['content'],z['completion'],round(z['median_s'],2),pc(z['accept']),' / '.join(map(pc,z['peak_kv'])),z['preempt']),'',
*table('实际请求','截断','空正文','标记异常','重发','长生成'),
line(z['n'],z['truncated'],z['empty'],z['marker_anomaly'],z['resends'],z['long_generations']),'']
if z['issues']:
    out+=table('遍次','轨迹','请求序号','思考','正文','结束标记数','耗时秒','结束原因','异常')
    for x in read('SCOPE/COST.json')['attempts']:
        if x['attempt']==2 or x['issues'] or x['truncated'] or x['context_limit']:
            out.append(line(x['group'],x['key'],x['attempt'],x['reasoning'],x['content'],len(x['markers']),round(x['elapsed_s'],2),x['finish'],','.join(x['issues']) or '—'))
    out.append('')
out+=[f"更正到达时，80 条已同批发出，每副本有 20 条 P17 和 20 条 P11R。客户端没有按组取消的接口，未能单独中止在途对照请求。只将更正后首次检查时已完成的 {cfg['archived']} 份对照存入 ARCHIVE。后续返回的对照仅留在集群。P11R 全部排除在事件统计、并排表及逐条成本之外。",'',
'墙钟从首条 P17 发出到最后一条 P17 返回。MTP 接受率、KV 峰值和抢占来自同期共用的两副本，无法单独归给 P17。默认配置＝M3-ENG-01 B。原版 system 和全部 user 消息逐字节核验通过，A0 的 20 份映射复算一致。','',
f"作业步 {cfg['allocation']}.{cfg['step']}，首批发出跨度 {z['initial_dispatch_span_s']:.3f} 秒，服务停止后四卡 {cfg['final_gpu_mib']} MiB。",'',
'[三组并排](OUT/SIDE_BY_SIDE/) · [提示词差异](PROMPT_DIFF_P11_P17.txt) · [请求核验](REQUEST_AUDIT.json) · [统计和异常](STATS.json) · [逐条成本](METRICS/COST.json) · [A0](https://github.com/slyfeness/ledgercredit-private-review/tree/'+COMMIT+'/experiments/m3-pilot-11-20261213/)']
write('REPORT.md','\n'.join(out)+'\n')
print(out[0])
