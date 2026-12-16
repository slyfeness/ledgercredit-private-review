# FIX_CPU_V2

Qwen3.5 纯文本搜索 rollout 现在把 SGLang 返回的采样 ID 原样送到训练端。两个反例在开、关思考下均通过 CPU 检查。

## 从 V1 改了什么

- V1 的 01、02、04–07 六份补丁按原字节保留。移除 V1 第 03 份的整段重分词和 suffix replacement。实际采样结果直接追加到输入缓冲区，记录每轮的起始位置和原始 ID。规范化的 `tool_calls` 仍供工具执行和消息记录使用。
- 工具返回按工具加入前、加入后各自渲染模板，比较逐 token 前缀，再追加差值。连续返回时，先暂缓写当前 user 块的结束符，后续返回继续加入同一块。只有开始下一次生成或结束请求时才关闭该块。若模板前缀不一致，立即报错，保持已生成的 ID。
- 工具、模板追加的边界和下一轮 generation prompt 的 loss mask 都为 0。引擎确实返回的结束 token 属于采样段，随原始 ID 保留。空间不足时可以截掉非采样尾部，若会截去任何采样 ID 则报错。搜索轨迹中新出现真实 user 消息立即报错。
- 训练响应构造完后按每轮原始 ID 与对应区间逐项比较，并核对整个 loss mask。新检查替代 Qwen3.5 纯文本路径用规范化全文比较采样段的旧检查。其他模型与多模态路径使用原检查。

## CPU 实测

| 检查 | 结果 |
|---|---|
| 分段编码拼接，同样文字却产生不同采样 ID | 开、关思考 × Processor / Tokenizer，4 个用例通过 |
| 工具调用里的空格和紧凑 JSON 与模板标准写法不同 | 开、关思考 × Processor / Tokenizer，4 个用例通过 |
| 实际 SGLang rollout 控制流程 | 用模拟引擎跑通 3 次，包括解析后的工具调用、下一轮输入和训练响应 |
| 边界检查 | 真实 user 拒绝、模板前缀不等拒绝、缺采样 ID 拒绝、logprob 对错 ID 拒绝、空工具返回位置保留、预算耗尽时采样段保留 |
| 模拟 logprob | 38/38 采样 token 对齐，绝对差均值、P95、最大值均为 0.25；mask 外注入的 NaN 未参与统计 |
| 算法与补丁 | 18 项算法 SHA-256 一致，GiGPO 搜索目录 17 个文件一致；12 组固定样例已保存的 1,485 个数字复核一致。两种补丁入口分别在独立目录重放并逐文件核对。 |

[CPU 原始测试记录](EVIDENCE/CPU_TESTS.json) · [测试日志](EVIDENCE/CPU_VERIFY.log) · [算法哈希](EVIDENCE/HASHES.md) · [测试程序](CODE/test_sampled_ids.py)

## 下次 GPU 验证

Qwen3.5 纯文本训练请求默认打开 `LEDGER_ROLLOUT_AUDIT=1` 的诊断。每轮从实际生成响应读取 `output_ids` 和同轮 `output_token_logprobs`，并在训练响应组装时核对 ID，匹配必须达到 100%。`QWEN35_SAMPLED_ROLLOUT_AUDIT` 同时记录每轮匹配数、每段工具增量的渲染和保留 token 数，以及在生成 mask 内对比 SGLang 采样时 logprob 与训练 actor 独立重算 logprob 的绝对差均值、P95 和最大值。工具增量计数包括随返回增加的模板包装。既有训练 logprob 和优势计算继续使用原有字段，审计使用独立字段。如果配置绕过训练 actor 的独立重算，则直接报错，避免比较同一份推理数据。

CPU 测试验证了接线和统计公式。真实 GPU 上的推理与训练 logprob 差异仍待获批后的实跑测量。

## 补丁入口

- 已经有 V1 隔离源码树时，使用 [V1_TO_V2.patch](PATCHES/V1_TO_V2.patch)。
- 从原 UPGRADE_V1 隔离源码树开始时，使用 [UPGRADE_TO_V2.patch](PATCHES/UPGRADE_TO_V2.patch)。
- 两种入口任选其一，在含 `CW-GRPO/` 和 `verl-agent/` 的源码目录运行 `git apply --check` 后应用。其余带编号文件是来自 V1 的原始补丁留档。
- 集群已验证的 V2 源码位于 `/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/fix-cpu-v2/work`。本轮只提交独立 CPU 作业。
