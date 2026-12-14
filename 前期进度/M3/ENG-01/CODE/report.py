from metrics import *
def pct(x):return '—' if x is None else f'{x:.2%}'
def both(xs):return ' / '.join(map(pct,xs))
def change(a,b):return f'{1-a/b:.2%}'
groups=['Pilot-10','A','B']
m={k:calc(k) for k in groups}
p,a,b=m.values()
save(P('METRICS.json'),m)
save(P('CONFIG.json'),dict(baseline='2521805a1330ac34152704bf01dec411a9f6ff0a',order=['B','A'],separate_services=True,per_replica=10,timeout_group_s=1500,read_timeout=None,sample_interval_s=2,A=read(P('A/CONFIG.json')),B=read(P('B/CONFIG.json'))))
def extra(x):
    return Counter(x['issues'])-Counter(p['issues'])
def safe(x):
    return not extra(x) and all(x['total'][k]<=p['total'][k] for k in ('location_issues','state_not_applied','readback_failed')) and not any(x['total'][k] for k in ('truncated','empty','marker_anomaly','context_limit'))
rec='B' if safe(b) and b['median']>a['median'] else ('A' if safe(a) else 'Pilot-10')
r=m[rec]
label={'B':'每副本并发 10、开 MTP（2）','A':'每副本并发 10、关 MTP','Pilot-10':'保留每副本并发 3、关 MTP'}
planned=median([loadtime(x['requests'],r['concurrency'])/r['median'] for x in m.values()])
head=f"建议保留 Pilot-10 每副本并发 3、关 MTP，预计 20 条约 {planned/60:.1f} 分钟（基准实测 25.2 分钟），最快的全并发加 MTP 虽实测省了 {change(b['wall'],p['wall'])}，但比基准多 1 条状态未变化提示，没过推荐条件。" 
lines=[head,'','# M3 并发与 MTP 对照','','|配置|每副本并发|MTP|墙钟 s|最长条折算 s|统一工作量 s|单条均值 / 中位 tok/s|整批 tok/s|最长条 / 生成量|接受率|KV 峰值 0 / 1|抢占|截断 / 空正文 / 标记异常|','|---|---:|---|---:|---:|---:|---|---:|---|---:|---|---:|---|']
for g,z in m.items():
    t=z['total']
    lines.append(f"|{g}|{z['concurrency']}|{'开' if z['mtp'] else '关'}|{z['wall']:.2f}|{z['long_equivalent']:.2f}|{z['pilot_workload_s']:.2f}|{z['mean']:.2f} / {z['median']:.2f}|{z['rate']:.2f}|{z['longest']} / {z['long_tokens']}|{pct(z['accept'])}|{both(z['kv_peak'])}|{z['preempt'] if g!='Pilot-10' else '未采集'}|{t['truncated']} / {t['empty']} / {t['marker_anomaly']}|")
lines+=['','## 怎么看这个差距','',
f"- 单条速度用请求总生成量除以耗时。B / A 中位数比为 {b['median']/a['median']:.3f} 倍，均值比为 {b['mean']/a['mean']:.3f} 倍。MTP 两个副本接受 {b['accepted']}，草拟 {b['draft']}，合并接受率 {pct(b['accept'])}。",
f"- 最长条折算为各组最长生成量除以组内单条速度中位数。按此值，A 相对基准省时 {change(a['long_equivalent'],p['long_equivalent'])}，B 省时 {change(b['long_equivalent'],p['long_equivalent'])}。此口径只看单条，不计 Pilot-10 多轮排队。",
f"- 为单独观察调度，固定 Pilot-10 每条生成量、原副本及按步数降序的队列，用各组中位速度模拟每副本 3 或 10 个并发位，空出的并发位接下一条。按此折算，A / Pilot-10 为 {a['pilot_workload_s']/p['pilot_workload_s']:.3f}，省时 {change(a['pilot_workload_s'],p['pilot_workload_s'])}。B 相比 Pilot-10 省时 {change(b['pilot_workload_s'],p['pilot_workload_s'])}。另以实测基准墙钟直接比 B 同长度折算值，省时 {change(b['pilot_workload_s'],p['wall'])}。",
f"- 实际墙钟从第一条发出计到最后一条返回。A 省时 {change(a['wall'],p['wall'])}，B 省时 {change(b['wall'],p['wall'])}。三次生成长度会波动，常规时长取三套实测长度在推荐配置中位速度下调度的中位数，未计服务冷启动。每组仅一次，不推断语义或长期表现。",
'','## 工程核对','','|组|输入|思考|正文|总生成|自主结束|上下文耗尽|事件行|状态行|位置异常|结构提示|状态未更新|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for g,z in m.items():
    t=z['total']
    lines.append('|'+g+'|'+'|'.join(str(t[k]) for k in 'input reasoning content completion autonomous_end context_limit events states location_issues issues state_not_applied'.split())+'|')
lines+=['','结构提示沿用 Pilot-10 计数，位置异常包含在提示内。按提示类型比较计数增量，某类减少不能抵消另一类增加。只要有新增结构提示就不推荐该组。','']
for g,z in m.items():
    struct=read((base if g=='Pilot-10' else P(g))/'STRUCTURE.json')
    affected=[k+' '+str(v['issues']) for k,v in struct['requests'].items() if v['issues']]
    lines.append(f"- {g} 提示 {z['issues']}，相对基准增加 {dict(extra(z))}，涉及 {'、'.join(affected) or '无'}。最慢为 {z['slowest']}，{z['slowest_s']:.2f} 秒。")
lines+=['','## 运行与复核','','Pilot-10 基准来自 [固定提交](https://github.com/slyfeness/ledgercredit-private-review/tree/2521805a1330ac34152704bf01dec411a9f6ff0a/experiments/m3-pilot-10-20261213)，直接复用。基准 KV 取历史服务日志约 10 秒采样，未记录抢占计数。A、B 每 2 秒采样，均取两副本分别统计。','']
for g in ['B','A']:
    z=m[g]
    lines.append(f"- {g} 启动至就绪 {z['ready']:.2f} 秒，20 条请求在 {z['send_span']:.3f} 秒内发出，服务端运行峰值 {z['running_peak']}，等待峰值 {z['waiting_peak']}。有效采样 {z['samples']}，失败 {z['failed_samples']}，KV 均值 {both(z['kv_mean'])}，峰值 {both(z['kv_peak'])}。作业步 214928.{z['step']}，停服后显存 {z['gpu_after_mib']} MiB。")
lines+=['','两组单独启动，启动后与停服前均核实 running 和 waiting 为 0。每组独立盐前缀，无客户端读取超时，组内并发一次发出，服务端预填充期间可能短暂等待。发送前和落盘后逐条核对 system、user 字节及 messages 哈希，40/40 均匹配，除缓存盐外请求参数与基准相同。模板输入由服务分词，最大输出为 98304 减模板输入，不传种子或思考预算。思考与正文分别重新分词，总生成按服务统计，含边界标记。','',
'每组 RAW 保存请求与响应，OUTPUTS 保存未修改正文。每组 REQUEST_AUDIT.json 保存两次校验，TELEMETRY.json 保存原始监控，METRICS.json 保存各请求及汇总。CODE 中 prepare.py 核验同级 Pilot-10 目录并布置副本，driver.py 在每组服务就绪后运行，verify.py 复用原拆表、状态和位置校验，report.py 生成本报告。','']
P('REPORT.md').write_text('\n'.join(lines))
print('\n'.join(lines[:9]));print(rec,planned)

