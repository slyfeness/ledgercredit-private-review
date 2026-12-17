"""Generate the client concurrency comparison with a strict distinction between censored and complete runs."""
import json, os, statistics,re
from pathlib import Path
p=Path(os.environ['OUT'])
def read(n):return json.loads((p/n).read_text())
s=read('CONCURRENCY.json')
a,b,c=s['open32'],s['open128'],s['deadline32']
assert s['same_fixture'] and s['same_prompt_token_counts']==128 and a['n']==b['n']==128
assert a['success']==b['success']==128 and a['timeout']==b['timeout']==0
assert b['client_peak']==128 and b['finish']=={'stop':128}
assert 'cleanup 227951 RUNNING' in (p/'ctl128.log').read_text()
t=read('TIMEOUT_REPLAY.json')
def matched(n):
 v=[x[f'replay_{n}_s'] for x in t]
 return f'{min(v):.2f} / {statistics.median(v):.2f} / {max(v):.2f}'
def line(tag,x):
 return f"| {tag} | {x['wall']:.2f} | {x['longest_success_s']:.2f} | {x['timeout']} | {x['success']}/128 | {x['slow']} | {x['total_gen']:,} | {x['throughput']:.1f} |"
def engine(n):
 v=s[f'engine{n}']
 return f"| {n} | {v['running_peak']} | {v['waiting_peak']} | {v['kv_peak_pct']:.1f}% | {v['nonempty_queue_samples']} / {v['samples']} |"
winner,loser=sorted((a,b),key=lambda v:v['wall'])
factor=loser['wall']/winner['wall']
delta=loser['wall']-winner['wall']
conc=winner['clients']
sec=290.82+winner['wall']
m=s['metrics128']
step=re.search(r'ready (227951\.\d+)',(p/'ctl128.log').read_text()).group(1)
selected=dict(scope='EG evidence matching client only',max_workers=conc,read_timeout_seconds=None,
 enabled_for_policy_update=False,selection='minimum wall among complete zero-timeout runs',tested_clients=[32,128],
 fixture='PLACEHOLDER',outcome_client_changed=False)
(p/'EVIDENCE_PROFILE.json').write_text(json.dumps(selected,indent=2)+'\n')
report=f"""同一批 128 条证据匹配请求，{conc} 并发更快，用时 {winner['wall']:.2f} 秒，节省 {delta:.2f} 秒（{delta/loser['wall']:.1%}）。两档取消读取超时后均完整返回并解析 128/128。

| 客户端并发及读取超时 | 整批秒 | 最长成功请求秒 | 实际超时 | 解析成功 | 完成耗时 >180 秒 | 生成 token | 摊销 token/s |
|---|---:|---:|---:|---:|---:|---:|---:|
{line('32，无限时',a)}
{line('128，无限时',b)}
{line('32，180 秒',c)}

最后一行有 {c['timeout']} 次客户端中断，只列已成功返回的生成量和耗时，不参与排名。全部 128 条在 {b['submission_span']:.3f} 秒内发出。32 并发是滑动窗口，第 32 个返回发生在 {a['completed_s']['32']:.2f} 秒，最后一个请求到 {a['submission_span']:.2f} 秒才发出。每条延迟从客户端发出算到解析结束，含排队。服务启动不计时。

| 并发 | 运行峰值 | 等待峰值 | KV 峰值 | 有等待的采样点 |
|---|---:|---:|---:|---:|
{engine(32)}
{engine(128)}

两档同口径用 vLLM 约 10 秒一次的日志快照。128 档另采集了约 5 秒一次的服务指标，KV 峰值 {m['kv_cache_usage_perc']:.2%}，累计抢占 {int(m['num_preemptions_total'])} 次。32 档未采集同一抢占计数器。等待为零只能说明该时刻等待队列为空。并发越高，单次延迟还受服务端排队和抢占影响。

两次完整运行每条输入 token 数都相同，生成长度相同的有 {s['same_output_lengths']}/128。整批耗时比 {factor:.3f}×，128 相对 32 的生成吞吐比 {b['throughput']/a['throughput']:.3f}×。两档各跑一遍，只据实测选档，不能把全部时间差归因于并发。

### 超时怎么处理

180 秒来自本地结局客户端 `code/eg_outcome.py:68`，首轮离线脚本沿用到 [ev_latency.py 第 33 行](ev_latency.py#L33)。[EG-GRPO §3.1](https://arxiv.org/html/2610.25269v1#S3.SS1) 要求排除超时的策略轨迹和遇到不可恢复工具故障的轨迹。对完成轨迹之后的证据 Judge 读取超时，论文未规定 180 秒，也未明确要求记零或排除。最终答案缺失或格式异常的终点惩罚是另一条规则。

第一次触发超时的 47 项在两档重放都成功。相同输入的最短 / 中位 / 最长耗时，32 并发为 {matched(32)} 秒，128 并发为 {matched(128)} 秒。原请求中断后的自然结束时间未知。[47 条逐项对照](TIMEOUT_REPLAY.json) 是独立重放记录，不能当作原请求的精确完成时间。其余超过 180 秒的编号见 [CONCURRENCY.json](CONCURRENCY.json)。

### 运行选择与边界

[证据客户端配置](EVIDENCE_PROFILE.json) 选 {conc} 并发、不设单次读取时限。仅用于证据匹配的预算与后续接入，保留结局 Judge 和训练逻辑。建议当基础设施请求确实失败时先保留待重试记录，重试仍失败再按已授权的不可恢复失败排除规则处理。把缺失评分算成无证据会改变奖励。该处理是工程建议，未新增训练逻辑。

按此前第二步 290.82 秒串行外加最快档的首批耗时，估算 {sec:.2f} 秒/步，100 步 {sec/36:.2f} 小时。未实测完整训练，未计启动和重试。仍为 MuSiQue 训练题支撑段落替身、每轨迹一次、本地 Qwen3.8-27B TP2、开思考、temperature 0、D 解析。请求集 SHA-256 为 `{s['request_set_sha']}`。两个完整批次的请求构造、客户端解析代码一致。临时 Judge 作业步 {step} 已释放，保留 227951。没有训练，没有把替身证据接到奖励。

[128 并发逐项计时](FULL128.json) · [32 并发逐项计时](UNCAPPED.json) · [32 并发限时数据](LATENCY.json) · [原始实验说明](https://github.com/slyfeness/ledgercredit-private-review/blob/6ae07db3a594a32e21e0190b5d21c73e4d43543e/experiments/upgrade-v1-20261215/MASTER_PLAN_V1/EG_EVIDENCE_COST/REPORT.md)
"""
(p/'REPORT.md').write_text(report)
