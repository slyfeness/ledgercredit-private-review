"""Historical training phases and independent CPU findings."""
from pathlib import Path
import os,json
out=Path(os.environ['OUT'])
def read(k):return json.loads((out/k).read_text())
runs=read('PHASES.json')
lines=['# 四卡执行与训练预算','','四卡分时已跑通八个组合。对 GiGPO 优先看采样，对 GRPO 优先看训练计算的合计，对 CW 优先看 Judge 的请求排队与长尾。EG 的独立证据匹配只适合估计额外成本。','','## 训练基线','','四卡同步更新，策略引擎每卡 TP1，使用原生解析和修正后的停止符。16 题 × 8，微批 1，actor、ref 的 logprob 微批均为 1。actor 参数和优化器、ref 参数卸载。开梯度检查点，去空白，关闭动态微批。4B、9B 采样显存比例分别为 0.30、0.38。CW 和 EG 的评分阶段临时使用其中两卡，更新仍为四卡。','','| 方法 | 步 2 s | 采样 | 重算+参考+更新 | 100 步 h | 采样峰值 MiB | 更新峰值 MiB | PyTorch 已分配/保留 GiB | 训练行平均/最大 token |','|---|---:|---:|---:|---:|---:|---:|---|---|']
for k,r in runs.items():
    t=r['seconds'];peaks=r['peak_mib'];l=r['length'];p=r['torch_gib']
    comp=t['old_log_prob']+t.get('ref',0)+t['update_actor']
    v=f"{l['mean']:.0f}/{l['maximum']}" if l else '未取'
    lines.append(f"| {k} | {t['step']:.2f} | {t['gen']/t['step']:.1%} | {comp/t['step']:.1%} | {t['step']/36:.2f} | {max(peaks['sample'])} | {max(peaks['update'])} | {p['allocated']:.2f}/{p['reserved']:.2f} | {v} |")
lines+=['','100 步按第 2 步乘 100，不含服务冷启动、评测与存档开销的额外变化。CW 训练计时仍用温度 0。EG 表中含结局 Judge，证据为占位。4B、9B 分别加上独立测得的 198.94、226.78 秒，得到 421.97、496.20 秒，100 步约 11.72、13.78 小时。两项均为成本估计，未作为真实证据训练。','',
'训练计时见 [阶段数据](PHASES.json)。按 UTC 对齐每 2 秒的 nvidia-smi 与训练记录，用生成及更新计时窗口估算阶段峰值。PyTorch 数字为训练日志 perf/max_memory_*，可含前一步高水位，不能将保留量等同活跃张量。GiGPO 按每个环境步一行，其他方法按整条轨迹。','',
'9B 的 80,798–81,110 MiB 高水位均发生在更新，训练进程保留约 76 GiB、分配约 54 GiB。这里有分配器缓存，不能断言 81 GB 全部刚性占用，也不能把它归为采样 KV。将第 2 步每行有效长度全部翻倍，最长 41,288，四个 9B 组合都未越过 65,536。此推算只核对长度，不保证显存够。4,096 行分块限制了单块输出规模，激活、KV、批内同时活跃的序列仍会随长度变化。','',
'## 逐项判断','',
'1. 策略 MTP。安装的 SGLang 0.5.10 speculative/eagle_info.py 第 281–291、330–377 行使用目标分布验证，top_k、top_p 重归一化。layers/utils/logprob.py 第 332–366 行由验证 logits 取 logprob。但 sampling/penaltylib/orchestrator.py 第 72–77 行让同组草稿共享验证前的惩罚。构造两个等强候选，第一个草稿 token 新出现且被接受后，同一 token 下个位置的原生概率为 0.249740，批量验证为 0.5。不能对 EG 统一上线。此项在 CPU 即有分布反例，未进行四方法投机采样或引用预期倍数。','',
'2. Judge。TP2 已有两步 MTP，单个请求的用时含等待。原温度 0 的 9B 休眠版第 2 步，95% 请求结束后还剩 80.1 秒，末两次完成相差 19.3 秒。双副本能分流，但不会直接加快单个请求解码。','',
'3. 训练。CPU 用实际 core_algos.py 第 918 行和 masked_mean 构造 1、3 个有效 token 的两行。每行 loss 为 1、2。微批 1 的 loss 1.5、梯度权重 0.5/0.5，直接用微批 2 得到 1.75、0.25/0.75。见 [CPU 对照](CPU_SEMANTICS.json)。差异来自分母，不能视为浮点噪声。继续单行去空白。','',
'4. 分卡。2+2 同时跑仅在两卡实测达到吞吐要求时有意义。只测 GRPO 无法判定 GiGPO 的并行效率。GiGPO 的 rank 内虚拟 16 行组随分卡变化，可能改变 loss 权重，不能直接减卡。','',
'5. 显存。4B 最大并行数已可覆盖每卡 32 条，9B 的 GRPO 日志显示部分副本最多 27 条，显存比例小测优先看 9B。']
if (out/'DUAL.json').exists():
    q=read('DUAL.json');a=q['single'];b=q['dual']
    lines+=['','## 临时 Judge 并发测试','','相同的 242 份 CW 9B 第 2 步请求，开思考，使用推荐参数和 MTP 2。总并发 128，双副本时各 64。两个独立样本不投票，不写回奖励。','',
    '| 服务 | 请求跨度 s | 最长请求 s | 解析成功 | 未闭合 | 生成 token | 总吞吐 token/s |','|---|---:|---:|---:|---:|---:|---:|']
    for k,z in [('TP2',a),('2×TP2',b)]:
        lines.append(f"| {k} | {z['seconds']:.2f} | {z['longest']:.2f} | {z['status']['ok']}/242 | {z['no_end']} | {z['generated']} | {z['tps']:.1f} |")
    lines+=['',f"双副本独立重放比单副本少 {a['seconds']-b['seconds']:.2f} 秒。两次抽样的生成量和前缀缓存状态不同。这里没有计入双服务启动、睡眠和唤醒，不能直接替换整步秒数。"]
    with (out/'additions.txt').open('a') as f:f.write('dualctrl.py\\ndualbench.py\\ndualreport.py\\nDUAL.json\\n')
(out/'ANALYSIS.md').write_text('\n'.join(lines)+'\n')
with (out/'additions.txt').open('a') as f:f.write('analysis9.py\nANALYSIS.md\nPHASES.json\nphases.py\nsemprobe.py\nCPU_SEMANTICS.json\n')
