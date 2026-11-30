# 建链 v13.5 与信用分配 v2.2 接入验收

- 公开分支 `feat/credit-v21`，提交 `4428c2297eac7fa3f7bf67e52da5784e318966a3`。
- 私有分支 `impl/credit-v22-20261126`，提交 `0145a165849c48b57f57969b3a1d39b025b4b9e7`。
- 从首个测试文件创建到交付约 39 分钟。真实 Judge 调用 0 次，GPU 分配 0 张。
- 公开变更共 14 个文件。冻结参考文件的 23 项 SHA-256 核验通过。公开内容扫描无泄漏，短内容扫描的 2 个候选均为既有 SHA-256 字面值碰撞。

- `ledger-grpo/CREDIT_V22.md`
- `ledger-grpo/src/ledger_grpo/credit/config.py`
- `ledger-grpo/src/ledger_grpo/credit/events.py`
- `ledger-grpo/src/ledger_grpo/credit/group.py`
- `ledger-grpo/src/ledger_grpo/credit/judge.py`
- `ledger-grpo/src/ledger_grpo/credit/ledger_v135.py`
- `ledger-grpo/src/ledger_grpo/credit/metrics.py`
- `ledger-grpo/src/ledger_grpo/credit/pipeline.py`
- `ledger-grpo/src/ledger_grpo/credit/providers.py`
- `ledger-grpo/src/ledger_grpo/credit/schema.py`
- `ledger-grpo/src/ledger_grpo/credit/training.py`
- `ledger-grpo/tests/test_credit_providers.py`
- `ledger-grpo/tests/test_credit_training.py`
- `ledger-grpo/tests/test_credit_v22.py`

## 合成测试与一致性

- 信用合成测试 118/118。包含从参考移植的 5 项与 Q3 消融等价测试 1 项。

| 一致性验证 | 结果 |
|---|---|
| 1. 账本 | 88 遍的 derived 与 uptake 逐字段相同，录制 provider 的 44 组双遍也一致 |
| 2. 信用 | 44 条 × 2 配置及 6 个伪组，浮点最大绝对差 0，字符串完全一致 |
| 3. v2.1.1 回归 | 三个开关全关并使用 v13.4 derived 时，逐字段完全一致 |
| 4. 参考测试 | 装入训练模块后，5 行输出逐行相同 |

## 全量回归

- Ledger-GRPO 489 通过，0 失败，1 跳过。
- Phase1 183 通过，0 失败，0 跳过。
- 信用 118 通过，0 失败，0 跳过。

## CPU 冒烟

Slurm `201551_0` 与 `201551_1` 均正常退出。每个预设输入 44 条冻结轨迹及一个附加空账本组，覆盖 46 条、7 组、49 个原生序列段和 140,454 个生成 token，各执行 1 个优化步。模型为随机初始化的 CPU 小模型，沿用前一轮缓存的初始策略概率。

| 预设 | Loss | 梯度范数 | 有限 | 回退组/轨迹 | 错误路线单元各类 | 保留 E_route | 门控丢弃各类 | 未接住事实 | 秒 |
|---|---:|---:|---|---:|---|---:|---|---:|---:|
| C_W | 0.0193183207 | 0.0201319903 | 是 | 1/2 | 4 / 16 / 30 | 28 | O1 29, W 44, excl 7, route 18 | 222 | 1441.3 |
| C_W_v211 | 0.0208247765 | 0.0212377701 | 是 | 1/2 | 0 / 0 / 0 | 0 | 0 | 0 | 1400.4 |

错误路线列依次为知错不改、坚持无据候选、沿限定走。同一步可有多个标签，计分时最多收一份。

## 发现的问题

- 代码复查发现空账本整组回退、a/b 回放回执和预生成账本版本的接入边界。修正并加入回归后，旧 CPU 作业 201544 在优化前取消，最终两步均绑定修正后的源码。
- 标准录制格式携带账本版本特征。省略这些字段的自定义 provider 仍需保证所供账本与预设匹配。
- 参考实现的接住依赖字面匹配。真实历史轨迹缺少原采样 logprob，CPU 冒烟仅验收接入、数值和回退。
