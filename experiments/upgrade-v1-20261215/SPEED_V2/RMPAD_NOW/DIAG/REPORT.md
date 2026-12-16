# RMPAD_DIAG

按新的 FP32 对照规则，去空白诊断未通过。本轮只运行前向和反向诊断，未启动正式测速。

固定 Qwen3.5-4B 权重和上一轮相同的两条截取序列。D 使用无 padding 的单序列 HF FP32、原生 torch 线性注意力及 SDPA，TF32 关闭。两条 BF16 路径沿用上次的填充和去空白实现，均用 FLA 线性注意力。三条路径用相同的固定优势和冻结脚本的 token-mean 聚合。

## 最大差的坐标

| 范围 | 轨迹 | 词表预测位置所在段 | 有效下标 | 填充序列下标 | 目标掩码 | 词表 ID | BF16 互差 | D logit | padded | rmpad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 所有有效位置 | 26 | prompt | 168 | 177 | 否 | 17 | 12.750000 | 20.523146 | 18.250000 | 31.000000 |
| 生成目标的预测位置 | 26 | response | 1195 | 1204 | 是 | 4119 | 6.218750 | 10.546636 | 5.656250 | 11.875000 |
| 字面 response mask=1 | 26 | response | 1195 | 1204 | 是 | 4119 | 6.218750 | 10.546636 | 5.656250 | 11.875000 |

下标从 0 开始。填充序列下标是距序列开头的距离，有效下标是距左 padding 之后第一个 token 的距离。自回归损失取目标位置前一格的 logits，因此同时报告训练口径和字面掩码口径。两条短序列的截取范围都在第一次工具返回之前，pad 位置没有去空白对应项。

全有效 logits 的 12.75 最大差在本轮复现。

## 生成 token 与 FP32 对照

| 路径 | Δlogp 均值 | P95 | 最大 | loss 相对差 | 梯度范数相对差 | 全参数梯度余弦 |
| --- | --- | --- | --- | --- | --- | --- |
| padded | 0.01193290 | 0.05470508 | 0.25933835 | 0.00128052 | 0.00915545 | 0.9728845620 |
| rmpad | 0.01141138 | 0.05384517 | 0.18211722 | 0.00268850 | 0.02312521 | 0.9748775421 |

两条 BF16 路径互比的生成目标绝对 logprob 差，均值 0.01287119，P95 0.07273883，最大 0.37121999。这些 logprob 对完全相同的采样 token 用 FP32 log-softmax 读出。loss 和梯度沿用上一轮和原脚本的原生 logprob 及聚合。

D 的 loss 为 -0.54999983，梯度范数为 12.32476511。梯度按参数名逐元素对齐。两条路径都没有梯度的参数作为零，对全向量余弦无贡献。无定义的单张量余弦不参加最低五项排序。

### padded 余弦最低的五个参数

| 参数 | 与 D 的余弦 |
| --- | --- |
| model.language_model.layers.1.input_layernorm.weight | 0.2393679924 |
| model.language_model.layers.4.input_layernorm.weight | 0.7268747437 |
| model.language_model.layers.0.linear_attn.dt_bias | 0.8062040939 |
| model.language_model.layers.0.linear_attn.in_proj_a.weight | 0.8083551734 |
| model.language_model.layers.1.linear_attn.dt_bias | 0.8235296554 |

### rmpad 余弦最低的五个参数

| 参数 | 与 D 的余弦 |
| --- | --- |
| model.language_model.layers.1.input_layernorm.weight | 0.2466549830 |
| model.language_model.layers.2.input_layernorm.weight | 0.8153362221 |
| model.language_model.layers.4.input_layernorm.weight | 0.8247556118 |
| model.language_model.layers.0.linear_attn.in_proj_a.weight | 0.8252753078 |
| model.language_model.layers.0.linear_attn.dt_bias | 0.8546182896 |

## 同路复跑噪声

| 路径 | logits 最大差 | loss 相对差 | 梯度范数相对差 | 两次 loss | 两次梯度范数 |
| --- | --- | --- | --- | --- | --- |
| padded | 0.00000000 | 0.00000000 | 0.00013298 | -0.54929554 / -0.54929554 | 12.21192638 / 12.21030240 |
| rmpad | 0.00000000 | 0.00000000 | 0.00044783 | -0.54852116 / -0.54852116 | 12.03975235 / 12.04514413 |

## 判据

| 量 | padded 对 D 误差 | rmpad 对 D 误差 | rmpad / padded | 满足 10% |
| --- | --- | --- | --- | --- |
| mean | 0.01193290 | 0.01141138 | 0.95630 | 是 |
| p95 | 0.05470508 | 0.05384517 | 0.98428 | 是 |
| max | 0.25933835 | 0.18211722 | 0.70224 | 是 |
| loss_relative | 0.00128052 | 0.00268850 | 2.09953 | 否 |
| grad_norm_relative | 0.00915545 | 0.02312521 | 2.52584 | 否 |

全有效极值位置额外条件通过。该词表 logit 对 D 的绝对差，padded 为 2.27314568，rmpad 为 10.47685432。

## 逐层定位

| 极值位置 | 检查点 | 层 | 类型 | padded 相对 D 的 L2 | rmpad 相对 D 的 L2 | 两条 BF16 hidden 最大差 |
| --- | --- | --- | --- | --- | --- | --- |
| global | 首次超过 110% | 3 | linear_attention | 0.00641613 | 0.01012771 | 0.01562500 |
| global | 最后一层 | 32 | full_attention | 0.07674067 | 0.87454623 | 5.39843750 |
| response | 首次超过 110% | 6 | linear_attention | 0.00640891 | 0.00941760 | 0.01562500 |
| response | 最后一层 | 32 | full_attention | 0.23882955 | 0.27333078 | 2.23828125 |

生成目标 logits 极值的预测位置上，第 1 层输出首次出现可测的 BF16 分叉。该层类型为 linear_attention。padded 和 rmpad 相对 D 的 hidden state L2 相对差分别为 0.00444573 和 0.00447306。

按生成目标预测位置汇总，32 层中未出现 rmpad 的 hidden state 均值误差超过 padded 的 110%。

这里记录的是首次观察到差异的层输出。逐层读数不能单独证明该层是误差根因。

去空白自身最大的生成目标误差出现在轨迹 26 的目标下标 1085，词表 ID 846。去空白与带填充的误差分别为 0.18211722 和 0.21483678。
[三个生成目标极值](SELECTED_TARGET_MAXIMA.json)

两条 BF16 路径各自复跑时，前向 logits 与 loss 均逐值一致。梯度范数有小幅复跑波动，但不足以解释两条路径之间的损失和梯度范数差异。

[全部原始读数](RESULTS.json) · [逐参数余弦](GRAD_rmpad.json) · [局部逐层读数](HIDDEN_LOCAL.json) · [作业及显存](IDLE.txt) · [算法哈希](HASHES.md)

当前已结束诊断并释放本轮作业步。等待用户确认下一步。
