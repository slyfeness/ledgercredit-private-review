# LedgerCredit 基本框架

本次交付重点是 **M4 → M5 → M6 → M7**。依据用户 2026-12-04 提供的二值确认版《实验方案.md》。M1–M3 等待合适的真实输入，本版只提供原生轨迹适配、共享结构、模拟/回放输入和本地模型客户端接口；**未运行真实 Judge，也未评价语义准确率或任务正确率提升**。

## 已连接的计算

| 模块 | 文件 | 行为 |
|---|---|---|
| M1 输入 | `ledger_grpo/framework/core.py::build_trace` + 既有 `hf_native.py` | 用原生 Token 和 logprob 重建阶段坐标；并行调用同一步，Final 独立，真实未完成生成保留，工具返回掩码为 0 |
| M2/M3 接口 | `semantic.py`、`rollout.py` | 原题需求、候选绑定、逐字来源与时序检查；mock/replay/live 来源分明，未匹配回执不会默认为无问题 |
| M4 | `core.py::settle` | 等权需求、获取/确认分别兑现共享预算；当前状态可撤销，历史预算不回退；E/O 行为去重，遗漏机会按实际决策位置递减，W 范围并集避免重复计费 |
| M5 | `utility / score_group / score_batch` | 单候选当前确认覆盖，固定 H 面积；统一效用；同题留一比较，不除标准差 |
| M6 | `allocate` | 按 P/E/O/W 判角色；Final/混合保持原优势；正成功给贡献、负失败给责任；按事件大小分整步总额，按 Token 数换回优势；封顶后继续分余量 |
| M7 | `training.py` + 既有 `hf_pilot_train.py::run_update` | 真实采样旧 logprob 的 PPO clipped loss，固定全批分母，实际 backward/AdamW step、检查点保存与重载 |

旧训练器的默认损失和历史调用不变，只增加 `loss_function` 注入参数。新版不使用旧 `same_forward_detached` 作为分母，也不重复叠加 TIS。KL 默认关闭；独立参考概率的可选损失接口与采样旧策略明确区分。本版实际验证单进程 CPU；HF 单进程适配器已实现，**未验证大模型/FSDP 多卡更新**，多 rank 保存入口主动拒绝，避免产生伪完整检查点。

## 快速运行

需要现成 Python 3.10+、PyTorch。示例不下载权重、不联网、不启动任何服务；无需安装本包，目录内设置 `PYTHONPATH` 即可。集群必须在获准的 Slurm 作业内执行。

```bash
export PYTHONPATH="$PWD/ledger-grpo/src"
python -m unittest discover -s ledger-grpo/tests -v
python -m ledger_grpo.framework.cli demo --output /your/output/demo
python -m ledger_grpo.framework.cli replay \
  --native-batch /your/output/demo/native_batch.json \
  --semantics /your/output/demo/semantic_input.json \
  --config /your/output/demo/config.json --output /your/output/replay
```

输出目录必须不存在，防止覆盖已验收结果。demo 真正从随机初始化的小型自回归 GRU 策略采样 8 条轨迹，记录采样概率，再做一次实际参数更新。环境反馈、正确性与语义事件是合成夹具，不冒充 Judge 判定。工具观察仍进入后续生成上下文，但不计直接策略损失；共享网络的梯度可通过上下文表示传播，不能把“掩码为 0”说成工具位置所有内部激活梯度为 0。

### 接真实训练输入

1. 上游提供 `native_batch.json` 和相同 ID 的已核验语义结果，格式见 `SCHEMA.md`。
2. 填完整生产配置，尤其 D_e、B_e、W 计量；正式配置不允许 demo 的未定义分支 fallback。
3. 采用 checkpoint-bound 插件 `make_training(batch, config) -> (model, optimizer, policy_id)`。本地 HF 示例：

```bash
export LEDGER_ACTOR_CHECKPOINT=/your/existing/actor/checkpoint
export LEDGER_ACTOR_DEVICE=cpu  # 正式设备按已获批准资源指定
python -m ledger_grpo.framework.cli train --plugin ledger_grpo.framework.hf_backend \
  --native-batch native_batch.json --semantics verified_semantics.json \
  --config production.json --output /your/output/update
```

采样与训练须使用相同的 `HFCausalAdapter` 参数命名与 `policy_state_sha256`；不同 checkpoint、不同轨迹顺序或不同输入摘要拒绝更新。保存的历史自然轨迹只有在原生 Token、采样概率和对应模型快照俱全时才可能具备训练资格，文本重分词不能补齐这些要求。

`live` 入口需显式插件同时提供 `make_semantics(traces, cfg)` 和 `make_training`。本地 `LocalJSONProvider` 仅是客户端，不捏造已成熟的 M2/M3 提示词与真实输出。上游合适输入到位后替换这层，M4–M7 无须重写。

## 研究规则与演示配置

- 原始需求各 `1/m`；获取/确认各 `0.5/m`，跨候选共享历史份额。当前确认撤销不撤回原合理贡献、不重发预算。
- `U = Y - 0.2 N + 0.3 J - Y min(W, 0.2)`；`J` 用 H=20，不用旧 Phi。高进展未交卷可高于低进展错答，保留方案参数，不声称三类结局严格排序。
- `Ahat` 按实际完整同题组 G=8 留一；本版完整组要求明确，未知判分/基础设施失败整组隔离，不能默认为错答。
- E `D_e` 与 O `B_e` 的定义尚未冻结。`explicit_verified` 是**经外部核验输入值的接口**，不是让 Judge 给主观严重度；`confirmation_share` 是显式可选 O 基线，不默认开启。
- W 可选 `fixed_stage` 或 `scoped_tokens`；后者必须指定归一化常数与真实浪费子调用/生成范围，并行共享部分只计一次。本次演示使用 `fixed_stage`，不代表最终算法已选定。
- 原方案失败且有 E/O 时责任中 W 乘 0.1；M5 的 W 不降权。P+W 在 M6 仍属贡献；P+E/O 属混合。本版不擅自改变这一边界。
- outcome/advantage 符号不一致、没有接收者，demo 显式 identity 并写原因；生产遇到未冻结分支拒绝，不能悄悄带入正式训练。
- κ=3；接收容量不足丢弃余量并报告。守恒的是 Token 加权标量信用，不是梯度向量。
- 固定损失分母演示用 512，学习率 1e-6；二者为配置项。正例辅助监督、分叉续跑、真实 FSDP 训练不在本轮验收范围。

## 交付范围与结果

`REPORT.md` 是远端实际作业生成的验收报告；`artifacts/` 仅发布合成数据、计算明细和脱敏测试结果。检查点保存在远端，未上传。未打开任何训练/测试数据集、未调用外部或本地 Judge、未申请或切换 GPU 服务。本次结果仅证明后半段可运行、可核查且进入真实更新。
