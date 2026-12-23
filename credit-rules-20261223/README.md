# LedgerCredit：多轮搜索智能体的轨迹内信用分配（完整代码）

多轮搜索智能体的 GRPO 训练里，标准做法给一条轨迹的每个词元发同样的优势值。这里的规则把优势改成按动作或按轮分配，其余训练设置和 GRPO 基线保持一致。

## 状态（2026-12-23）

- **GRPO 基线**（`code-grpo/`）：正在训练，接近第 100 步。
- **V4**（`code/`）：GRPO 之后要训练的方法。现在这份用文字规则给动作贴标签。正在把标签换成裁判模型 M2/M3 的输出，接好后再同步一次。没有训练成绩。
- **胜率记分**（第一版在 `code/`，改进版在 `code-winrate-v2/`）：代码写完并核对过，没有训练，已搁置。

## 一步训练怎么走

1. 从训练集取 16 题，每题采 8 条轨迹。模型每轮先思考，再搜索或作答，最多 20 轮。检索服务在 `retrieval/`，采样和更新用 `framework/verl/`。
2. 裁判模型判每条轨迹的最终答案对不对，提示词在 `judge/outcome/`。
3. `credit_runtime.py` 在 GRPO 优势算好之后、策略更新之前，用规则算出的信用改写优势。
4. 策略更新和 GRPO 基线相同。

M2/M3 的位置在第 2 步和第 3 步之间：先整理轨迹，再标出“找到证据、用上证据、出错、白费”等事件，V4 按事件分信用。

## 目录

| 目录 | 内容 |
|---|---|
| `code/` | V4 和胜率记分第一版共用的训练目录，由 `CREDIT_RULE=v4` 或 `winrate` 切换。启动设置见其中的 `LAUNCH_SETTINGS.json` |
| `code-winrate-v2/` | 胜率记分改进版的训练目录 |
| `code-grpo/` | GRPO 基线的训练目录。和 `code/` 对比，就能看到方法之间的全部差别 |
| `framework/verl/` | 三个训练目录共用的 verl，基于 CW-GRPO 官方仓库（Apache 2.0），已打补丁。各训练目录里的 `verl/` 只放再改过的文件，运行时优先使用 |
| `framework/adapters/` | 适配新版 Transformers、SGLang 和 Qwen3.5 的接口，以及测速脚本 |
| `framework/patches/`、`framework/env/` | 对上游仓库的补丁、环境脚本和依赖版本 |
| `retrieval/` | E5 检索服务：给 2023 年版 Wikipedia 编码、建索引、提供查询 |
| `data-filter/` | 从 InfoSeek 里去掉一搜就中的题 |
| `judge/outcome/` | 判最终答案对错：答案抽取和判定提示词 |
| `judge/m2m3/` | 裁判流水线：U6T 拆信息需求 → M2 写四列思维链 → M3 标信用事件。包括程序、已冻结的提示词和设置 |

两份设计文档：

- `LedgerCredit_V4_信用分配算法审阅稿.md`：V4 的设计稿。代码已实现普通组记账（第 4–6 节）和第 7 节的分支信用公式，没有实现同前缀分支采样。损失沿用统一训练框架的写法，没有采用第 8 节的方案。
- `实验方案_胜率记分.md`：胜率记分第一版的方案。里面的模拟数字只用来检查公式和代码，不是训练成绩。

`SOURCE_SHA256.txt` 列出每个文件的哈希，和集群上的原文件一致。

## 主要文件

| 文件 | 作用 |
|---|---|
| `code/v4_text.py`、`v4_file_labels.py` | V4 的动作标签，来自文字规则或标签文件 |
| `code/v4_amounts.py`、`v4_credit.py` | V4 的金额分配和入口 |
| `code/credit_facts.py`、`winrate_credit.py` | 逐轮事实；胜率记分第一版的拟合和打分 |
| `code/credit_runtime.py` | 把信用写回训练批次 |
| `code/rollout_spread.py` | 把同一题的 8 条轨迹分到不同显卡上采样，再按原顺序还原 |
| `code-winrate-v2/winrate_credit.py` | 改进版的打分 |
| `judge/m2m3/ledgercredit/pipeline.py`、`live.py` | M2/M3 的主流程：前者读入轨迹、构造请求、拼表，后者负责发送 |
| `judge/m2m3/ledgercredit/split.py`、`mapping.py` | 解析 M3 的事件表，定位到第几轮 |
| `test_*.py` | 测试 |

## V4 的选项

| 变量 | 取值 | 本次设置 |
|---|---|---|
| `V4_LABELS` | `text`，或标签文件路径 | `text` |
| `V4_WASTE` | `repeat` / `stall` / `judge` | `repeat` |
| `V4_SUBMIT` | `split` / `full` | `split` |
| `V4_SCALE` | `raw` / `grpo` | `grpo` |

## 没有放进来的

- 训练题、参考答案、题目编号、采样轨迹、训练结果、模型权重和索引。依赖这些数据的测试在这里跑不了。
- 5 个写有评测题编号的一次性脚本。
- 第三方依赖包本身，版本见 `framework/env/cw.txt`。
- 其他论文方法的接口，在 [另一个分支](https://github.com/slyfeness/ledgercredit-private-review/tree/review/baselines-v1-20261215/experiments/baselines-v1-20261215)。

脚本里保留了集群的绝对路径，换机器运行需要先改路径。
