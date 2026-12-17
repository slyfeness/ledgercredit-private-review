from pathlib import Path
import json,os
p=Path(os.environ['OUT'])/'DUAL_9B'
d=json.loads((p/'STATS.json').read_text())
steps=d['steps']
b=steps[1]
new=b['measured']['timings']['step']
old=b['control']['timings']['step']
saving=old-new
use=new<old
jg=b['judge'];base=b['control_judge']
report=[]
add=report.append
def table(cols):
 add('')
 add('| '+cols+' |')
 add('|'+('|'.join('---' for k in cols.split('|')))+'|')
def row(*args): add('| '+' | '.join(map(str,args))+' |')
def fmt(v):return '—' if v is None else f'{v:.2f}'
def gap(v):return ('缩短' if v>0 else '增加')+f' {abs(v):.2f} 秒'
add(f'CW-GRPO 9B 在两个 TP2 Judge 都休眠时完成了四卡更新，第二步 {new:.2f} 秒，较单副本的 {old:.2f} 秒{gap(saving)}（{abs(saving)/old:.1%}）。')
add('')
add('## 八组配置与 100 步预算')
add('')
add('四张 A800 共享，SGLang TP1 × 4。每步 16 题 × 8，策略开思考，每次最多 10,000 token，总上下文 65,536。保持各自的动作解析、轮次、奖励与损失。单序列去空白，训练和重算微批均为 1，关闭动态微批和策略 MTP，开启梯度检查点、actor 参数和优化器卸载及 ref 参数卸载（有 ref 时）。输出层按 4,096 行分块，检索结束后释放 GPU Flat。')
table('方法 | 策略 | 策略显存比例 | 临时 Judge | 采样 s | 评分 s | 旧策略 s | 参考 s | 更新 s | 整步 s | 100 步 h')
total=0
for method in ['GRPO','CW-GRPO','GiGPO','EG-GRPO']:
 for size in ['4B','9B']:
    key=method+'-'+size
    dual=key=='CW-GRPO-9B' and use
    m=b['measured']['timings'] if dual else d['baseline'][key]['seconds']
    total+=m['step']/36
    judge='—';span=None
    if method in ('CW-GRPO','EG-GRPO'):
        judge='双 TP2' if dual else '单 TP2'
        if dual:span=jg['span']
        else:
            folder={'CW-GRPO-4B':'cw4','CW-GRPO-9B':'cw9','EG-GRPO-4B':'eg4','EG-GRPO-9B':'eg9r'}[key]
            z=json.loads((p.parent/f'cycle-{folder}-{size}/RUNTIME.json').read_text())['steps'][1]
            span=z['cw']['judge_span_s'] if method=='CW-GRPO' else z['eg']['seconds']
    row(method,size,'0.30' if size=='4B' else '0.38',judge,fmt(m['gen']),fmt(span),fmt(m['old_log_prob']),fmt(m.get('ref')),fmt(m['update_actor']),fmt(m['step']),fmt(m['step']/36))
add('')
add(f'各组用已跑通配置的第二步乘 100，八组在同一分配依次运行共约 {total:.2f} 小时。EG 仅结局评分进入计时，证据清单为 PLACEHOLDER。若加上单独重放证据匹配的 198.94 / 226.78 秒，EG 4B / 9B 分别约 11.72 / 13.78 小时，合计约 {total+(198.94+226.78)/36:.2f} 小时。后者是规划估计，证据匹配未写回奖励。')
add('')
add('整步含服务切换、优势计算和导出等开销。首次加载、以后每步的长度变化、验证和保存可能使实际总时长不同。仅 CW 9B 新测双副本，其他行使用原有四卡整步结果。评分列指 Judge 请求阶段。CW 开思考、温度 0、D 解析，EG 关闭思考。')
add('')
add('## CW 9B 对照')
table('副本 | 步 | 任务 | 请求 | 重试 | 回落 0 | 输出 token | 最长请求 s | 评分 s | 采样 s | 更新 s | 整步 s')
for i,v in enumerate(steps,1):
 for tag,m,z in [('单',v['control'],v['control_judge']),('双',v['measured'],v['judge'])]:
    t=m['timings']
    row(tag,i,z['tasks'],z['attempts'],z['retries'],z['fallback'],z['tokens'],fmt(z['longest']),fmt(z['span']),fmt(t['gen']),fmt(t['update_actor']),fmt(t['step']))
add('')
add(f'第二步评分阶段{gap(base["span"]-jg["span"])}。此前 242 份归档请求单独重放节省的 199.07 秒来自温度 1，两次实跑均用温度 0。各批生成内容、评分量和最长请求可能不同，本次整步差值只代表实测批次。')
add('')
add('单副本对照第二步打分后直接关服，双副本两步都先休眠并保留至更新完成。两副本共享原来的 128 个评分线程，按请求轮转。')
table('步 | 事件 | 耗时 s | 四卡事件前 MiB | 四卡事件后 MiB')
for e in d['cycle']:
 row(e['step'],e['op'],fmt(e.get('wall',e.get('seconds'))),*[ ' / '.join(str(e[key][str(c)]) for c in [1,2,3,7]) for key in ('before','after')])
add('')
add('## 更新显存')
table('步 | GPU | 休眠后净增 MiB | 训练 allocated 峰值 GiB | reserved 峰值 GiB | 分配重试增量 / 累计 | OOM 增量 | 整卡峰值 MiB')
for i,v in enumerate(steps,1):
 for m in v['memory']:
    row(i,m['card'],m['sleep_delta_mib'],fmt(m['allocated_bytes']/2**30),fmt(m['reserved_bytes']/2**30),str(m['retry_delta'])+' / '+str(m['retries_cumulative']),m['oom_delta'],m['update_peak_mib'])
add('')
add('休眠后净增按相对首次加载前的整卡读数计算，含同卡其他进程波动。每卡更新入口在加载 actor 参数与优化器之前重置峰值，出口在卸载后读取。allocated 和 reserved 是同一训练进程的两种峰值，可能发生在不同时刻，不能相加。重试增量只统计本次更新，累计从进程启动算。整卡读数来自约 2 秒一次的 nvidia-smi，可能低估瞬时峰值。')
add('')
add('## 训练检查')
table('步 | 生成 ID 匹配 / 总数 | 错位 / 有效位置 | Δlogp 均值 / P95 / 最大 | 优势 / 回报最大绝对差 | mask 多 / 少 / pad | 梯度范数')
for i,v in enumerate(steps,1):
 m=v['measured'];z=v['position'];b1=v['check_b'];c=b1['counts']
 row(i,f"{m['matched_ids']} / {m['total_ids']}",f"{z['misaligned_tokens']} / {z['valid_tokens']}",' / '.join(f"{m['logprob'][key]:.5f}" for key in ('mean','p95','max')),f"{b1['max_adv']:.3g} / {b1['max_return']:.3g}",f"{c['extra']} / {c['missing']} / {c['pad']}",f"{m['grad_norm']:.5f}")
add('')
add('两步均从更新前保存的真实批次独立复算，使用实际 Judge 贡献张量。所有 18 项算法保护哈希一致。训练启动覆盖参数的差别仅为目录和运行标识。首次取得无歧义评分即返回，同一请求只有失败才重试。')
add('')
add('## 策略 MTP 暂缓')
add('')
add('草稿头异常的原因已定位。唤醒时 12 个私有张量中有 9 个失去权重。用 CPU 快照在唤醒后原位恢复，12 项复核一致。GRPO 4B 热态第二批 71.72 秒，外层吞吐 1.227×，引擎吞吐 1.184×，约为 1.2×。跨步唤醒仍有显存不足，单批分布差异超出已有一对关闭对照的波动，尚不能判断线性注意力回滚是否影响分布。本轮停止扩大测试，全部预算按策略 MTP 关闭计算。')
add('')
add('[原始统计与文件摘要](STATS.json) · [保护哈希](../HASHES.json) · [MTP 验证](../MTP_WARM/REPORT.md) · [草稿恢复补丁](../MTP_WARM/RESTORE_MTP.patch) · [原配置](../ANALYSIS.md) · [单项对照](../SPEED.md)')
add('')
add('## 选择依据与范围')
add('')
sign='保留双副本作为 CW 9B 当前实测较快配置' if use else '保留单副本作为 CW 9B 当前实测较快配置'
add(f'{sign}。第二步单副本生成 {base["tokens"]:,} 个评分 token，双副本 {jg["tokens"]:,} 个，阶段总吞吐分别为 {base["tokens"]/base["span"]:.1f} 和 {jg["tokens"]/jg["span"]:.1f} token/s，包含尾部等待与失败请求。两组使用同样的训练规模，采样结果各自独立。')
add('')
sums=[sum(r['retry_delta'] for r in v['memory']) for v in steps]
add(f'两步更新的四卡分配器重试合计分别为 {sums[0]}、{sums[1]} 次，均未发生 OOM。重试是分配器回收缓存后再次申请，不是重跑训练步。结果说明本批次可行，不能推断更长轨迹下的百步稳定性。')
add('')
add('公开附件只含统计和补丁。双副本脚本依赖现有集群控制器及运行环境，以原 cycle 目录为底，复制 services.sh 为 second.sh，再应用 [dual.patch](dual.patch)。客户端补丁针对原温度 0 版本，未发布本地暂存的温度改动。训练记录由 [统计脚本](dualstats.py) 汇总，使用 [独立复算](../three_check.py) 的输出。')
add('')
add('## 完成状态')
add('')
add('2026-12-17 21:06:00 UTC 两步完成，21:06:01 和 21:06:02 依次停止临时评分副本，21:06:07 停止检索，21:06:19 四卡均为 0 MiB。原分配保留，无常驻 Judge。两步四卡实测只用于测速，未启动 100 步训练。')
(p/'REPORT.md').write_text('\n'.join(report)+'\n')
print(report[0],total)
