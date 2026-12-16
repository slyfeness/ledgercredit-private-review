# GPU_GO2 数值异常停机记录

本轮在 CW 框架 GRPO 4B 的第 1 步，完成了 128 条轨迹采样和独立旧策略 logprob 重算。采样阶段耗时 630.10 秒。488 次模型调用中有 6 次生成到 10,000 token，占 1.23%。平均每条 3.81 轮、4,580.29 个生成 token。586,277 个生成 token 的 ID 全部与 SGLang 返回一致，工具增量共计 1,080,724 token。

训练端对生成段重算 logprob 后，绝对差均值为 0.207586，P95 为 1.081297，最大值为 38.760039。未取得完整 PPO 步及第 2 步墙钟。独立重算的完成记录与整体 PPO 步完成是两个检查点。阶段总耗时、奖励及有效动作统计在完整步结束时收集，本轮这些字段未测。

## 左 padding 诊断

CW 入口的 `ppo_micro_batch_size_per_gpu` 为 1，Qwen3.5 分支使用原生 HF forward。SGLang 收到未补齐请求 token，训练框架在组装批次时对 prompt 左侧补齐。当前环境的 `modeling_qwen3_5.py` 第 193 行将屏蔽 padding 的操作限定在 batch size 大于 1。CPU 复核读取了实际 Qwen3.5-4B 权重中 padding token 的 embedding，L2 范数为 **0.640489**。

| 同一个有效序列 | valid-token logits 最大绝对差 | valid-token logprob 平均绝对差 | valid-token logprob 最大绝对差 |
|---|---:|---:|---:|
| 微批 1，补 19 个左 padding | 0.022378221 | 0.001124541 | 0.003391743 |
| 相同样本重复成微批 2，再补左 padding | 9.31e-8 | 未统计 | 未统计 |

这是使用相同模型类的小模型 CPU 定位试验。它证实了微批 1 的左 padding 会改变有效 token 的分布。GPU 实跑中的最大 logprob 差 38.760039 仍需单独归因。

按数值异常停机条件，在 UTC 09:00:23 触发停止。实际测速和检索步骤 227951.261、227951.236 在 UTC 09:00:24 结束。常驻 Judge 在 UTC 07:28:48 已结束，换算芝加哥时间为 12 月 16 日 01:28:48。只剩 227951.batch，作业保持 RUNNING，卡 1、2、3、7 读数均为 1 MiB。

## 对交付和后继实验的影响

- GRPO 4B 起初遇到未注册工具和 CPU 检索超时。改回历史 SPEED 的 GPU Flat 后默认配置在 old logprob 的 softmax 上 OOM，最后一次使用经 CPU 对照的序列分块取得了采样和独立重算数据。
- GRPO 9B 的最后一次默认尝试中，SGLang 的 KV 池不足以支持承诺的 65,536 上下文。它报告 46,899 的实际输入上限，拒绝 47,474 token 的输入。预备的缓存修复未进入正式尝试。
- GiGPO 两套测速和两套接线导出在停机时均未开始。临时 Judge 未启动，CW-GRPO Judge 请求数、失败、解析失败及回落没有产生批次记录。
- FAST_PIPE 尚未启动。UNIFY_OURS 已撤回，轮数和采样配置沿用各自原值。

[CPU 诊断结果](PADDING_DIAGNOSTIC.json) · [GPU 热身步 ID 和 logprob 统计](ROLLOUT_AUDIT_STEP1.json) · [各作业步终态](LOGS/stop-accounting.txt) · [实际配置及尝试状态](CONFIG)
