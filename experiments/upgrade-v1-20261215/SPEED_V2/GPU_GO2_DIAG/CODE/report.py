from pathlib import Path
import json,collections
out=Path('delivery/SPEED_V2/GPU_GO2_DIAG')
load=lambda name:json.loads((out/name).read_text())
stats=load('STATS.json')
v=stats['vs_D']
old=collections.Counter(r['status'] for r in load('ORIGINAL_TOP20.json'))
rows=load('SAMPLES.json')
assert stats['n']==63345 and len(rows)==8
vs=stats['other']
def fmt(k):return f"{v[k]['mean']:.6f}"
same='逐 token 相同' if vs['B_off vs B_on']['max']==0 else f"绝对差均值 {vs['B_off vs B_on']['mean']:.7f}，最大 {vs['B_off vs B_on']['max']:.7f}"
text=f"""# GPU_GO2_DIAG · Qwen3.5-4B

训练端 C 偏离全精度 D 最多，平均绝对差 {fmt('C')}，误差集中在响应位置编号错位的 7 条轨迹上。

## 生成 token 的 logprob 绝对差

{(out/'TABLES.md').read_text().strip()}

只计 8 条轨迹的 63,345 个生成 token。先逐 token 取绝对差，再合并计算均值、线性插值 P95 与最大值。分桶按去掉 padding 后的完整序列下标，原题及工具返回占位置但不计分。0 起，1k 为 1,024，左闭右开。D 对自身为 0。

## 定位

各路径的分桶均值均未随位置单调增加。C 在 2–4k 为 0.16449，在 ≥8k 为 0.08208。不同长度区间的轨迹构成不同，不能据此推断单条轨迹的误差变化。

- A 与两种 B 都比 C 接近 D。B 关闭和开启 radix 后的读数{same}。16 次预填充的 cached_tokens 都为 0，无法据此排除多轮采样在实际命中缓存时的状态复用问题。[逐条缓存及长度](SAMPLES.json)
- C 在位置对齐的 112 上均值 0.008446，在位置错位的 7 条上为 0.170883。E 对应为 0.008411 和 0.009984。按指定判据，训练端将关键参数保留为 fp32 是候选修法。C 和 E 还同时改变了位置、padding 和执行路径，不能把改善单独归因于精度。位置一致组只有一条，未修正任何位置或追加试验。[逐条读数](BY_POSITION.md)
- CW 对响应 ID、attention mask 和 loss mask 向右补齐，对三轴响应位置却先在各 32 条中向左补齐，随后才向右补到固定长度。FSDP 将三轴转置后直接传给模型。按此规则可逐位重建 128/128 条位置张量。124 条出现错位，涉及 539,193 / 614,764 个生成 token。该错位可从首轮开始，无需先出现工具返回。[源码行号](POSITION_SOURCE.md) · [全批位置核验](ALIGNMENT.json)

## 读数来源

|代号|实际路径|
|---|---|
|A|SGLang 采样时的原生 logprob。保留采样 ID 和逐轮核对记录。|
|B_off / B_on|同一权重发布路径，整条有效 ID 做 teacher forcing，return_logprob 开启，起点为 prompt 长度减 1，跳过首个空值，新增 token 为 0。校验返回 ID 后只取生成位置。|
|C|原版 FSDP compute_log_prob，微批 1，原始位置和掩码不变。两 rank 各 24 个线性注意力层实际调用 FLA chunk_gated_delta_rule，causal_conv1d_fn 不可用。运行时 A_log、dt_bias 与门控 norm 权重均为 bf16，梯度关闭。[rank 0](CONFIG/C-runtime-rank0.json) · [rank 1](CONFIG/C-runtime-rank1.json)|
|D|单卡 HF 全 fp32，禁 TF32，使用原生 torch_chunk_gated_delta_rule。HF 展开 KV 后走高效 SDPA。无 FSDP，无 padding，逐条前向。|
|E|单卡 HF bf16，A_log、dt_bias、全部 norm 权重保留 fp32。使用 FLA。[D 权重类型](CONFIG/D-dtypes.json) · [E 权重类型](CONFIG/E-dtypes.json)|

D/E 使用相同有效 ID 和从 0 开始的连续位置，完整单条前向，输出投影按 256 行分块，float32 log-softmax。所有路径共享目标 token 下标及 ID 核验。[张量](TENSORS/) · [统计代码](CODE/statistics_diag.py)

## 复现边界

[上次提交](https://github.com/slyfeness/ledgercredit-private-review/commit/a6460548705247c95c11f854372aa40adfad939f) 仅留有原 TOP20 的 A/C 数值，未找到完整批次。按原四个引擎种子 388233746、350478675、987736810、109229559，以两卡分两轮各采 64 条，恢复四路负载均衡顺序。原批次下标与新批次下标相同不保证前缀相同。固定 84、108、52、112，另用 Python Random(20261216) 在余下下标无放回抽取 9、57、26、98。[抽样顺序](selection.json)

[原 TOP20 与重采 TOP20](TOP20.md) 分开列出。原项中{'，'.join(f'{k} {n} 项' for k,n in old.items())}。无法补算旧前缀的 B/D/E。重采前 20 项按本次八条内 |A−C| 排列，保留六列实测值。

## 运行记录

仅在 227951 的卡 1、2 做推理。PADMASK 保留，未训练、未更新、未启动 Judge。[18 项算法哈希](HASHES.md) · [引擎参数](CONFIG/engine.json) · [作业步](LOGS/allocation.txt) · [退出后状态](LOGS/idle.txt)

两次显存初始化或分配失败，各重试一次，均在该路径产出首条读数前发生。[原始错误](LOGS/memory.txt)

- B_off 关 radix 后，SGLang 默认按 1,024 个状态预留内存。按 A 对应副本实测值显式分配 93 个状态，并显式关闭调度重叠以保持和 A 相同。线性注意力为 Triton，预填充和解码均未指定单独后端。静态显存比例 0.3、上下文 65,536、分块预填充 8,192 不变。B_on 保留自动分配，实测 144 个状态。[内存分配](LOGS/A01.txt) · [启动差异](POOL.patch)
- D 首次原生 GQA 数学路径显存不足，切换到 HF 自带的 repeat_kv 与 PyTorch 高效 SDPA。未降低精度或截断。E 只执行一次。

"""
(out/'REPORT.md').write_text(text)
