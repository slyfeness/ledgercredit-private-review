# V31 重跑：修好搜索词后，两套建链各跑两遍

## 这轮做什么（先说人话）

之前 V31（26 条有删步标注的 BC-Plus 轨迹，324 步）的输入是坏的。转换脚本只认工具名 `search`，而 V31 的工具名是 `search-server-search`，结果 326 次搜索全被写成了 `open None`。查询目标（T）一次真实的搜索词都没看到，所以以前在 V31 上的结论全部作废。

修好的输入已经在 `chain-v201-v31fix-20261127/` 里。这一轮用它重跑两套建链：

| 臂 | 流程 | Judge |
|---|---|---|
| A | v16.3（T、Q 三次投票；读返回用 DG） | gpt-oss-120b |
| B | v20.1（R0 / T / D / Q / V / G） | Qwen3.5-27B |

> **更新（2026-11-27）：** 臂 B 的 a 遍已经在 `chain-v201-v31fix-20261127/holdout42/results/V31/` 里跑完了，评估结果也有了（`V31_ABLATION_EVAL.md`）。所以这一轮：**臂 A 照下面的第 2 节跑满 a、b 两遍；臂 B 只补 V31 这 26 条的 b 遍。** 配置和 v31fix 的 a 遍完全相同，结果放在本目录 `results_B_v201/`，不重跑 a 遍，也不重跑 G 和评估器。第 4 节的 `B_a` 直接指向 v31fix 里的 a 遍结果。

- **只跑，不改。** 规则、提示词、代码逻辑一律不动。这一轮要的是两套现有流程在真实输入上的基线。
- **先建链，后读标签。** 两臂全部建完以后，才读删步标注，做逐 stage 对齐表。
- **分工。** v20.1 自带的评估器照跑一份。v16.3 的角色判定和两臂的对比分析由本公主来做，你只需要交出对齐表。

## 0. 约束

- 只用 V31 这 26 条轨迹。BC-Plus 的 166 道测试题、SAGE 的评测分片、DSW 的 377 道预留题都不碰。
- 参考目录只读，不复制改写，也不覆盖：`chain-v163-20261126/`、`chain-v201-qwen27b-20261127/`、`chain-v201-v31fix-20261127/`、`chain-generality-v16-20261126/`。所有新文件都写到本目录。
- 正确答案只进臂 A 的 DG 调用，以及臂 B 的 G 调用，和原流程一样，代码本来就是这么实现的。
- 两个服务：
  - gpt-oss-120b 常驻服务：不停、不重启，并发不超过平时的水平。
  - Qwen3.5-27B：按 v20.1 的方式起服务，配置相同（`serve_v201_qwen.sh`）。用完按 v20.1 的方式收尾，并把 gpt-oss 恢复到原端口。
  - 其他 GPU 任务不动。
- 输入、标签和结果里都有真实轨迹和答案，只能进私有分支 `review/v31rerun-20261127`。推送前先确认仓库是私有的。不推公开仓库，不推 main，不开 PR，不强推，旧提交 `709a6b44` 不要动。

## 1. 开跑前校验（全部通过才开始）

1. `chain-v201-v31fix-20261127/` 里跑 `sha256sum -c SHA256SUMS`。
2. 输入 `chain-v201-v31fix-20261127/INPUTS_v163_v31fix.internal.json`：
   - SHA-256 应为 `09bd32ef5fc489efa98b69a659c51e156f9117a70ac37f29c6cb35f524c6018f`；
   - `V31` 组有 26 条轨迹、324 步；
   - 所有 `query` 都不含 `open None`，也不为空。
3. `chain-v163-20261126/` 里跑 `sha256sum -c SHA256SUMS` 和 `python reference/test_v163.py`。
4. `chain-v201-v31fix-20261127/` 里跑 `python -B test_v201.py`。

只用输入里的 `V31` 组。另外三组和以前的输入完全相同，这一轮不跑。

## 2. 臂 A：v16.3

照 `chain-v163-20261126/INSTRUCTION.md` 第 1、3 节的做法跑，只换输入，并且只跑 V31 组。要点：

- **Judge 客户端：** 签名 `judge(kind, system_text, user_obj, sample=0)`。温度和 seed 与 v16.3 相同：sample 0 用温度 0；sample 1、2 用温度 0.7；a、b 两遍的 seed 按原表。其余要求：
  - medium，`response_format` 用 json_object，截断就重跑一次；
  - 只要回答能被 `json.loads` 解析成 dict，就原样返回，解析失败返回 `None`；
  - 每次调用记一行日志：kind、sample、user 原文、模型原始输出、是否解析成功、回执。
- **跑法：**

```python
import json, sys
sys.path.insert(0, "C:/Users/24413/.codex/chain-v163-20261126/reference")
import ledger_v163 as L
P = L.load_prompts("C:/Users/24413/.codex/chain-v163-20261126/reference")
I = json.load(open("C:/Users/24413/.codex/chain-v201-v31fix-20261127/INPUTS_v163_v31fix.internal.json", encoding="utf-8"))["V31"]
G = json.load(open("C:/Users/24413/.codex/chain-v163-20261126/GOLD_v163.internal.json", encoding="utf-8"))["V31"]
vj = L.make_voting_judge(judge, n=3)
# 每条轨迹、每一遍（a、b）：
T = L.run_targets(I[q], vj, P)
D, Dcalls = L.run_docs(I[q], T, vj, P, use_gold=True, gold=G[q])
chain = L.run_chain(I[q], T, D, vj, P, mode="query", gold=G[q])
```

- 条件用输入里自带的 `conditions`（来自 v13.1 的 Q0），不重跑 Q0。
- 同一条轨迹内按步号顺序跑。不同轨迹、不同遍之间可以并行，`run_docs` 里的各篇文档也可以并行。
- **存储：** `results_A_v163/V31/<轨迹>/` 下放 `T_{a,b}.json`、`D_{a,b}.json`、`CHAIN_{a,b}.jsonl`（每步一行）、`calls_{a,b}.jsonl`。

## 3. 臂 B：v20.1

- 代码和提示词用 `chain-v201-v31fix-20261127/` 里冻结的那份，按 `SHA256SUMS` 校验后原样使用。服务和请求配置与 v20.1 相同：温度 0、固定 seed、`enable_thinking=false`、上下文 16384。
- 只跑 V31 的 26 条轨迹，a、b 两遍都跑。现有的 subsets 里没有"只跑 V31"这一项，就在**本目录**新建一个 subsets 文件，传给 `--subsets`，不要改 v31fix 里的文件。R0 可以复用已有的角色清单回执，在回报里写明复用了几条。
- 建链完成后，照 v20.1 的流程跑 G，再跑 `evaluate_v201.py`，No-Gold 和 Answer-Aware 两个口径都要。
- **上下文超限（HTTP 400）：** v20.1 的留出集里出现过两次。遇到时，把这次请求的 `max_tokens` 降到 1024 重试一次。还不行，就记为未判，在回报里逐条列出组、轨迹、遍、步。**不要偷偷截断输入。**
- **存储：** `results_B_v201/` 下按 v20.1 的原有结构存放，包括回执、链、G 和评估输出。

## 4. 读标签、做对齐表（两臂都建完以后再做）

- **标签文件：** `chain-generality-v16-20261126/found/V31/FINAL_ANNOTATIONS.jsonl`，共 162 个 stage。
- **对齐规则：** 和 `align_v31_v201.py` 相同，用 `frozen_stage.round` 对上输入步的 `round_id`。一个 stage 对上多步，或一步都对不上，都照实记下来。
- **输出：** 本目录下的 `STAGE_TABLE.internal.jsonl`，每个 stage 一行，字段如下：

| 字段 | 内容 |
|---|---|
| `trajectory_id`、`stage_id`、`round` | 照抄标注 |
| `steps` | 对上的步号列表，可以为空 |
| `class`、`original`、`subtype`、`median_saved_valid` | 照抄标注，不重新推导 |
| `branches_summary` | 每个分支的 `replicate`、`valid`、`state`、`votes`、`same_product`，照抄 |
| `v201_frozen_label` | v20.1 评估器给这个 stage 的冻结标签（C / R / K），以及它的两个口径的预测角色 |
| `A_a`、`A_b`、`B_a`、`B_b` | 每个臂、每一遍，这一步的链记录在哪：文件名加行号 |

- 臂 A 的角色不要算，本公主来算。

## 5. 回报（简短）

- 做完没有，两臂各用了多久；没跑完的写出来。
- 每个臂、每种 kind 的调用数、未判数、截断数；上下文超限的逐条列出。
- 臂 A 投票没有过半数的次数：T 看 `_low_conf`，Q 看 `_low_conf_bet`。
- 臂 B 的 `evaluate_v201.py` 结果：两个口径的混淆矩阵，以及"必需步被标 R"的比例。
- 对齐表的覆盖情况：162 个 stage 里有几个对上了步、几个没对上，以及没对上的原因。
- 私有分支的提交号。结果在本目录也放一份。
