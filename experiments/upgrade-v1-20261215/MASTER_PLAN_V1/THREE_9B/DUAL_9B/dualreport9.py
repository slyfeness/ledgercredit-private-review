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
def budget(p,d):
    def raw(m):
        return dict(tasks=m['tasks'],span=m['judge_span_s'],attempts=m['responses'])
    cw4=[raw(x['cw']) for x in json.loads((p.parent/'cycle-cw4-4B/RUNTIME.json').read_text())['steps']]
    def sample(key):
        return [{k:v[key][k] for k in ('tasks','span','attempts')} for v in d['steps']]
    cw9=sample('judge')
    single=sample('control_judge')
    def make(obs,workloads,elapsed):
        unit=[z['span']/z['tasks'] for z in obs]
        workload=[z['tasks'] for z in workloads]
        other=elapsed-obs[-1]['span']
        def band(n):return [other+n*z for z in (min(unit),max(unit))]
        bounds=[band(min(workload))[0],band(max(workload))[1]]
        return dict(samples=obs,seconds_per_task=unit,task_bounds=[min(workload),max(workload)],
            non_judge_s=other,step_s=bounds,hours=[x/36 for x in bounds],
            at_counts={str(n):band(n) for n in sorted(set(workload))})
    vals={'4B':make(cw4,cw4,d['baseline']['CW-GRPO-4B']['seconds']['step']),
          '9B':make(cw9,cw9+single,d['steps'][1]['measured']['timings']['step']),
          '9B_control':make(single,cw9+single,d['steps'][1]['control']['timings']['step'])}
    other=sum(v['seconds']['step']/36 for k,v in d['baseline'].items() if not k.startswith('CW-GRPO'))
    vals['total']=[other+vals['4B']['hours'][i]+vals['9B']['hours'][i] for i in range(2)]
    vals['with_evidence']=[x+(198.94+226.78)/36 for x in vals['total']]
    (p/'BUDGET.json').write_text(json.dumps(vals,indent=2)+'\n')
    return vals
def band(v):return '–'.join(f'{x:.2f}' for x in v)
cost=budget(p,d)
report=[]
add=report.append
def table(cols):
 add('')
 add('| '+cols+' |')
 add('|'+('|'.join('---' for k in cols.split('|')))+'|')
def row(*args): add('| '+' | '.join(map(str,args))+' |')
def fmt(v):return '—' if v is None else f'{v:.2f}'
def gap(v):return ('缩短' if v>0 else '增加')+f' {abs(v):.2f} 秒'
add(f'CW-GRPO 9B 双副本按评分任务量估算，100 步约 {band(cost["9B"]["hours"])} 小时。第二步实测 {new:.2f} 秒，比单副本少 {saving:.2f} 秒，但两批任务数不同。')
add('')
add('## 八组配置与 100 步预算')
add('')
add('四张 A800 共享，SGLang TP1 × 4。每步 16 题 × 8，策略开思考，每次最多 10,000 token，总上下文 65,536。保持各自的动作解析、轮次、奖励与损失。单序列去空白，训练和重算微批均为 1，关闭动态微批和策略 MTP，开启梯度检查点、actor 参数和优化器卸载及 ref 参数卸载（有 ref 时）。输出层按 4,096 行分块，检索结束后释放 GPU Flat。')
table('方法 | 策略 | 策略显存比例 | 临时 Judge | 采样 s | 评分 s | 旧策略 s | 参考 s | 更新 s | 整步 s | 100 步 h')
for method in ['GRPO','CW-GRPO','GiGPO','EG-GRPO']:
 for size in ['4B','9B']:
    key=method+'-'+size
    dual=key=='CW-GRPO-9B' and use
    m=b['measured']['timings'] if dual else d['baseline'][key]['seconds']
    judge='—';span=None
    if method in ('CW-GRPO','EG-GRPO'):
        judge='双 TP2' if dual else '单 TP2'
        if dual:span=jg['span']
        else:
            folder={'CW-GRPO-4B':'cw4','CW-GRPO-9B':'cw9','EG-GRPO-4B':'eg4','EG-GRPO-9B':'eg9r'}[key]
            z=json.loads((p.parent/f'cycle-{folder}-{size}/RUNTIME.json').read_text())['steps'][1]
            span=z['cw']['judge_span_s'] if method=='CW-GRPO' else z['eg']['seconds']
    row(method,size,'0.30' if size=='4B' else '0.38',judge,fmt(m['gen']),fmt(span),fmt(m['old_log_prob']),fmt(m.get('ref')),fmt(m['update_actor']),fmt(m['step']),band(cost[size]['hours']) if method=='CW-GRPO' else fmt(m['step']/36))
add('')
add(f'八组各 100 步在同一分配顺序运行，合计约 {band(cost["total"])} 小时。EG 仅结局评分进入计时，证据清单为 PLACEHOLDER。加上单独重放证据匹配的 198.94 / 226.78 秒，EG 4B / 9B 分别约 11.72 / 13.78 小时，八组合计约 {band(cost["with_evidence"])} 小时。证据匹配未写回奖励。')
add('')
add('### 按 CW 评分工作量折算')
add('')
add('表中整步为第二步实测。CW 的 100 步预算采用区间。每个逻辑评分任务只计一次，重试耗时留在评分墙钟里。并发下的摊销秒数等于整批评分墙钟除以任务数，不能当成单次请求延迟。首步的服务加载时间不进入分子。')
table('策略与副本 | 两步任务数 | 两步评分 s | 两步摊销 s/任务 | 固定其余阶段 s | 任务数范围 | 预计整步 s | 100 步 h')
for key,tag in [('4B','4B 单'),('9B_control','9B 单对照'),('9B','9B 双')]:
 v=cost[key]
 row(tag,' / '.join(str(z['tasks']) for z in v['samples']),' / '.join(fmt(z['span']) for z in v['samples']),' / '.join(f'{x:.4f}' for x in v['seconds_per_task']),fmt(v['non_judge_s']),'–'.join(map(str,v['task_bounds'])),band(v['step_s']),band(v['hours']))
add('')
add('各配置固定第二步整步减去评分墙钟的余量，含服务切换。按同模型所有实测批次的最少与最多任务数，分别乘该副本配置两步摊销的较低值和较高值，再加余量。9B 采用四批任务数，4B 只用自身两批。区间端点是交叉组合的情景估算，只有两次计时，长尾和排队会使耗时不按任务数线性变化。')
z=cost['9B']['at_counts']['242']
add('')
add(f'仅把双副本任务量拉齐到单副本第二步的 242 个，估计整步 {band(z)} 秒，100 步 {band([x/36 for x in z])} 小时。相对单副本实测 {old:.2f} 秒，差约 {old-z[1]:.2f}–{old-z[0]:.2f} 秒。其他阶段仍采用双副本第二步，不能据此单独归因给副本数量。见 [计算数据](BUDGET.json)。')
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
add('')
add('### 分配器核对')
add('')
add('本次 CW 9B 的 launcher、环境激活脚本、Ray 启动覆盖和合并配置均未显式设置 PYTORCH_CUDA_ALLOC_CONF 或 PYTORCH_ALLOC_CONF。相同分配的 CPU 步激活后两者均未设置。原训练进程已退出，未保存其完整环境，无法还原当时这两个变量的字面值。')
add('')
add('实际运行副本的 verl/workers/fsdp_workers.py 第 946、955 行在采样前后切换模式，第 712 行关闭 expandable_segments，第 760 行回到训练时打开。verl/utils/device.py 第 28、93–94 行在 CUDA 可用时调用 torch.cuda.memory._set_allocator_settings。训练路径已经请求打开，无需另设全局开关。')
add('')
audit=json.loads((p/'ALLOCATOR.json').read_text())
split=[s['inactive_split_bytes.all.current']/2**20 for s in audit['samples']]
add(f'四卡两步更新前后共 16 个采样点，inactive_split_bytes 当前值为 {min(split):.3f}–{max(split):.3f} MiB。PyTorch 的 memory.py 第 272–273 行将 num_alloc_retries 定义为底层分配失败后清缓存并重试的次数。没有更新中途的碎片峰值，不能断定 56 次重试主要源于碎片。reserved 包含可复用缓存，两个峰值相减不能代表碎片量。')
add('')
add('本次仅 CPU 核验。下次正常 GPU 运行时，同步记录训练进程两个环境变量、分配器后端和运行时开关、更新前后重试计数、更新中 inactive_split_bytes 峰值与更新耗时，按同一批次规模和序列长度对照。[源码摘录与计数](ALLOCATOR.json)')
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
print(report[0],cost['with_evidence'])
