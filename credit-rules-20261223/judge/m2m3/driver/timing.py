from common import *
import datetime
r=P.cwd()
u=get('U6T/STATS.json')
power=[json.loads(x) for x in text('COST/hardware.jsonl').splitlines()]
mon=defaultdict(list)
for pt in power:
 if pt['rc']:continue
 for line in pt['readings'].splitlines():
  card,mem,util=map(int,line.split(','))
  mon[card].append([pt['t'],mem,util])
m2=get('COST/m2.json')
m3=get('COST/m3.json')
def times(v):
 a=sorted(v);return dict(n=len(a),median=statistics.median(a),p95=statistics.quantiles(a,n=20,method='inclusive')[-1],maximum=max(a))
def f(x):return f'{x:.1f}'
def desc(a):return ' / '.join(f(a[k]) for k in ['median','p95','maximum'])
est=get('SCHEDULE_ESTIMATE.json')
started=[datetime.datetime.fromisoformat(line).timestamp() for line in (text('../run.log')+text('../continue.log')).splitlines() if re.fullmatch(r'20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d[+]00:00',line)]
assert len(started)>=3
def metrics(rep):
 return {str(i):dict(memory_max_mib=max(x[1] for x in a),util_mean=statistics.mean(x[2] for x in a),util_max=max(x[2] for x in a),samples=len(a)) for i,a in rep.items() if a}
step=next(P('.').glob('service-needs-*/launcher.log'))
b0=min(x['sent_at'] for x in m2['requests']);b1=max(x['completed_at'] for x in m2['requests'])
c0=min(x['start'] for x in m3['attempts']);c1=max(x['end'] for x in m3['attempts'])
def snap(l,h):return metrics({k:[x for x in a if l<=x[0]<=h] for k,a in mon.items()})
old2=get(P(os.environ['e'])/'data/COST/m2.json')
def dist(v):return times([x['elapsed'] for x in v])
perf=dict(utc_start=started[0],utc_end=started[-1],wall=started[-1]-started[0],overlap=0,gpus=metrics(mon),u6_service=snap(started[0],started[1]),m2=snap(b0,b1),m3=snap(c0,c1),m2_seconds=dist(m2['requests']),m3_seconds=dist(m3['attempts']),prior_seconds=dist(old2['requests']),m2_new20c=dist([x for x in m2['requests'] if x['job_id'].startswith('new')]),switch_to_m3=c0-b1)
for g in ('idle-needs','idle-base','idle-mtp'):assert get(g+'.json')['four_idle']
assert c0>=b1 and len(mon)==4
assert len(set([get('run/salt.json')['value'],get('U6T/CONFIG.json')['groups']['U6T-1'],get('COST/E2E-40-01-salt.json')['value'],get(P(os.environ['e'])/'data/COST/U6T-E2E-01-salt.json')['value'],get(P(os.environ['e'])/'data/run/salt.json')['value']]))==5
write('COST/TIMING.json',perf)
a=est['recorded']
def minutes(k):return f(a[k]['median']/60)
write('SCHEDULE.md',fmt(['# 调度估算与实测',
'采用冻结分阶段。上一轮作业步 246580.6 正常退出后单独开跑，三阶段各自独立缓存盐。旧轮数据只用于耗时估算。本轮不复用任何生成输出。三道固定输入随双 MTP 副本的 M3 批次提交。',
'## 排程依据',
'上一轮 LC-U6T-E2E-01 的双副本 M2 窗口 '+f(est['oldM2wall'])+' 秒。以下为单次请求实测，分位数采用线性插值。',
tab('来源 次数 中位秒 P95秒 最长秒',[[k,x['n'],f(x['median']),f(x['p95']),f(x['maximum'])] for k,x in [('U6T-1 历史归档',est['U6T1']),*[(f'上一轮 C{i}',est['oldM2'][str(i)]) for i in range(1,5)],('上一轮 M3',est['oldM3'])]]),
'依据两版提示与数据的真实接口，预计 U6T 37 次、M2 1,017 次、M3 40 次。U6T 和 M3 用 MTP 2，M2 不启用 MTP。上轮两个服务的启动到就绪各为 137 秒和 340 秒。分阶段含三次启动，流水线按混合启动耗时取两者较大值。运行开始前的排队等待和结束后的归档时间不计。',
'使用固定种子 246580 模拟 1,000 次。分阶段的 M2 按各列单次平均耗时与请求量对历史墙钟加权缩放。流水线按每题的各列任务在 48 个槽位上排队。M3 对 NEW20C 沿用同题的历史耗时，BCP 从上轮 20 个耗时有放回抽样，每副本 10 个槽位。此模型未预测不同内容的解码长度、争用或重试，区间为模拟分布，不是实测加速比或置信区间。',
tab('方案 P05分 中位分 P95分',[[name,*[f(a[key][v]/60) for v in ['p05','median','p95']]] for key,name in [('batch','冻结分阶段'),('static','固定分工'),('elastic','M2 后转为 M3')]]),
f"可切换方案估计节约 {1-a['elastic']['median']/a['batch']['median']:.1%}。按用户的 10% 规则选择冻结分阶段。详见 [排程模拟](SCHEDULE_ESTIMATE.json)。",
'## 本轮实测',
f"从 U6T 服务启动到 M3 映射完成 {perf['wall']:.1f} 秒。阶段实际重叠 0 秒，M2 末次返回至 M3 首次发出 {c0-b1:.1f} 秒。以下为每次请求耗时，中位 / P95 / 最大，单位秒。",
tab('范围 样本数 秒',[[name,perf[k]['n'],desc(perf[k])] for k,name in [('prior_seconds','前一轮 M2'),('m2_new20c','本轮 M2 的 NEW20C'),('m2_seconds','本轮 M2 全部'),('m3_seconds','本轮 M3 含重发')]]),
'本轮没有 M2 与 M3 共享副本的时段，无法从这些读数估计同服减速。四卡每约 5 秒采样，峰值是采样点最大值。详见 [分阶段数据](COST/TIMING.json)。',
tab('物理卡 采样点 显存峰值MiB 平均利用率% 最大利用率%',[[k,v['samples'],v['memory_max_mib'],f(v['util_mean']),v['util_max']] for k,v in perf['gpus'].items()])]))
