"""No reward computation. Publish only aggregate counts and anonymous timings."""
from pathlib import Path
import json,statistics,math,re,hashlib
from collections import Counter
out=Path(__file__).resolve().parent
base=out.parent/'EG_GI_4B'
def read(p):return json.loads(p.read_text())
source=read(out/'SOURCE.json')
eg=read(base/'EG-GRPO.json')
ev=read(out/'UNCAPPED.json')
limited=read(out/'LATENCY.json')
orig=(out/'ctl.log').read_text()
assert 'cleanup 227951 RUNNING' in orig
log=(out/'open.log').read_text()
step=re.search(r'ready (227951\.\d+)',log)[1]
cleanup=next(x for x in log.splitlines() if x.startswith('cleanup '))
assert '227951 RUNNING' in cleanup
rows=ev['rows']
assert len(rows)==128 and sum(r['n_citations'] for r in rows)==620
assert all(r['n_claims']==2 for r in rows)
def stats(a):
 t=sorted(a)
 return dict(count=len(t),total=sum(t),mean=statistics.mean(t),median=statistics.median(t),p95=t[math.ceil(len(t)*.95)-1],maximum=max(t))
def group(g):return dict(status=dict(Counter(x['status'] for x in g)),latency=stats(x['seconds'] for x in g))
tim=ev['wall']
numbers=dict(judge_step=step,cleanup=cleanup,wall_s=tim,seconds_per_request_amortized=tim/len(rows),
              requests_per_second=len(rows)/tim,all=group(rows),empty=group([r for r in rows if not r['n_citations']]),
              nonempty=group([r for r in rows if r['n_citations']]),finish=dict(Counter(r.get('finish') for r in rows)),
              prompt=stats([r['prompt_tokens'] for r in rows if 'prompt_tokens' in r]),
              generated=stats([r['completion_tokens'] for r in rows if 'completion_tokens' in r]))
def step_s(step):return step['metrics']['timings']['step']
m,n=eg['steps']
old=step_s(n)
def by_input(kind,results):
    return {k:dict(Counter(x.get(kind,'missing') for x in results if x['n_citations']==k)) for k in sorted(set(x['n_citations'] for x in results))}
r0=limited['rows']
fail=[r for r in r0 if r.get("error") in ("TimeoutError","timeout")]
idx={x['index'] for x in fail}
numbers['timeout_condition']={'step':re.search(r'ready (227951\.\d+)',orig)[1],'seconds':limited['wall'],'timeouts':len(fail),'result':group(r0),'by_citation_count':by_input('status',r0),'errors':dict(Counter(x['error'] for x in r0 if 'error' in x))}
numbers['by_citation_count']=by_input('status',rows)
numbers['timeout_replay']=group([x for x in rows if x['index'] in idx])
numbers['last_completion_s']=sorted(x['end'] for x in rows)[-1]
numbers['first_95pct_wall_s']=sorted(x['end'] for x in rows)[math.ceil(len(rows)*.95)-1]-min(x['start'] for x in rows)
numbers['tail_s']=tim-numbers['first_95pct_wall_s']
numbers['longest_row']=max(rows,key=lambda x:x['seconds'])
numbers['over_180_s']=sum(x['seconds']>180 for x in rows)
new=old+tim
numbers.update(baseline_step2_s=old,serial_estimate_s=new,serial_100_steps_h=new/36,
               incremental_100_steps_h=tim/36,extra_pct=tim/old*100)
(out/'SUMMARY.json').write_text(json.dumps(numbers,indent=2)+'\n')
print(numbers)
a=numbers['all']['latency'];ok=numbers['all']['status'].get('ok',0)
report=f"""EG-GRPO 4B 原第二步 {old:.2f} 秒未计证据匹配。首批 128 条轨迹用替身清单独立实测 {tim:.2f} 秒。按第二步再串行增加同等负载估算，约 {new:.2f} 秒/步，100 步约 {new/36:.2f} 小时。

## 预算口径

| 项目 | 请求数 | 实测秒 | 说明 |
|---|---:|---:|---|
| 先前第二步总计 | — | {old:.2f} | 含结局 Judge，不含证据 Judge |
| 其中结局 Judge | 128 | {n['judge']['seconds']:.2f} | 已含在上一行，不再相加 |
| 先前第二步证据 Judge | 0 | 未计入 | 当时只构造占位标注 |
| 本次证据 Judge 独立重放 | 128 | {tim:.2f} | 使用第一步留存的工具消息，不含加载模型 |
| 同批第一步结局 Judge | 128 | {m['judge']['seconds']:.2f} | 同一组轨迹，供对照 |

完整重放的证据匹配耗时为同批结局判定的 {tim/m['judge']['seconds']:.2f} 倍。前 122 条完成用 {numbers['first_95pct_wall_s']:.2f} 秒，最后 6 条再用 {numbers['tail_s']:.2f} 秒。按第二步原耗时计算，串行增加约 {tim/old*100:.1f}%，每 100 步多 {tim/36:.2f} 小时。此估算复用原第二步的占位构造和更新耗时，未实测合并后的完整训练步。双卡 Judge 和双卡策略共享同一次四卡分配。未计服务启动、额外重试、在线训练干扰或与其他阶段重叠。

## 读取超时的影响

| 离线客户端 | 总墙钟（秒） | 180 秒读取超时 | 收到响应 | 结构可解析 |
|---|---:|---:|---:|---:|
| 复用结局客户端超时 | {limited['wall']:.2f} | {len(fail)} | {sum('prompt_tokens' in x for x in r0)} | {sum(x['status']=='ok' for x in r0)} |
| 不设读取超时 | {tim:.2f} | — | {numbers['prompt']['count']} | {ok} |

两次各自完整运行同一批 128 个输入，未把两次结果拼接，也没有用第二次返回补写第一次。按解除读取超时的完整批次估算，第二批中 {numbers['over_180_s']} 次延迟大于 180 秒。第一次超时的 {len(fail)} 个输入中，第二次 {numbers['timeout_replay']['status'].get('ok',0)} 个结构可解析。服务端生成和上下文限制不变。失败和长尾会影响预算，详见 [分组统计](SUMMARY.json)。两次均未改变训练端配置。

最慢的是匿名行 {numbers['longest_row']['index']}（从 0 起），只有 {numbers['longest_row']['n_citations']} 个引用块，输入 {numbers['longest_row']['prompt_tokens']} token，生成 {numbers['longest_row']['completion_tokens']} token，耗时 {numbers['longest_row']['seconds']:.2f} 秒。初轮在 1 至 9 个引用块各档均有超时。第二轮所有请求自然结束，表明 180 秒会把部分可完成的长生成记作失败。建议证据匹配独立设置超时策略，暂不把超时当成“无支持”。未改正式逻辑。

## 不设读取超时的证据匹配实测

| 项目 | 结果 |
|---|---:|
| 收到响应 / 结构可解析 | {numbers['prompt']['count']} / {ok} |
| 空引用轨迹 / 有引用轨迹 | 2 / 126 |
| 请求延迟均值 / 中位 / P95 / 最大，秒 | {a['mean']:.3f} / {a['median']:.3f} / {a['p95']:.3f} / {a['maximum']:.3f} |
| 32 并发摊销秒/条 | {tim/128:.3f} |
| 总输入 / 总生成 token | {numbers['prompt']['total']:,} / {numbers['generated']['total']:,} |
| 结构状态 | {numbers['all']['status']} |
| 完成原因 | {numbers['finish']} |

[论文 §3.1](https://arxiv.org/html/2610.25269v1#S3.SS1.SSS0.Px2) 将一条完成轨迹的返回归并为带编号的引用块，结合整份清单找最早支持位置。[附录 F](https://arxiv.org/html/2610.25269v1#A6) 的 Evidence Matching Prompt 同时接收整份清单和引用内容。因此按每条轨迹一次请求计量，620 条工具消息无需分别发 620 次。每条工具消息原文作为一个编号块，未另做压缩。空引用也执行一次以覆盖整批。

**证据来源是替身，不代表最终训练数据。** 原始 [EG 第一批导出](../EG_GI_4B/RUNTIME.json) 的 128 个文件逐个核验 SHA-256。16 道题 × 8 条轨迹，ID 全部命中 MuSiQue 官方 train。每题用 2 个支撑段落的标题和正文原样构造 E1、E2。未使用测试切分、标准答案、策略思考或 Judge 评分作输入。最终清单的条数、内容和引用压缩方式均可能改变耗时。

仅调用本地 Qwen3.8-27B TP2，temperature=0，开思考，D 按闭标签后缀检查，候选冲突按解析失败记录。结构统计只接受键集合正确、值为整数列表的 JSON 对象，不判语义。每组每条一次，组内无补发，不接奖励或梯度。各请求延迟从客户端发出算到完成解析，含服务端排队。墙钟按最早发出到最后解析完成，不能把各条延迟直接相加。

临时作业步 {numbers['timeout_condition']['step']} 和 {step} 均已释放，常驻分配保留。GiGPO 的输入上限未动。原始请求和回复仅存集群私有目录。本目录只放匿名计时、统计、来源指纹和脚本。[原始计时（一）](LATENCY.json) · [原始计时（二）](UNCAPPED.json) · [来源记录](SOURCE.json)。
"""
(out/'REPORT.md').write_text(report)
