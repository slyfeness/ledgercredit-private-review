# 读链测试：Judge 能不能从思维链上读出机制

## 这轮做什么（先说人话）

现在的流程分两段：先由 Judge 逐步建出思维链，再由程序按规则从链上读出机制。这轮要回答一个问题：如果改由 Judge 像人一样读链、直接判断每一步的机制，读得准不准、稳不稳？

我已经把材料都准备好了。每个请求里是一段思维链，机制那一行已经删掉，Judge 要判断每一步属于哪些情况、定什么档位。链有两种来源：
- **ref：** 我手写的 6 条参考链，内容是干净的。用来测 Judge 纯粹的读链能力。
- **judge：** v13.1 中 Judge 自己建的同样 6 条链（a 遍），里面有噪声。用来看读链能不能像人一样忽略噪声。

读法也有两种：
- **逐步读（R_stage）：** 每次给前文摘要加上本步完整的一段，只判断本步。
- **整条读（R_whole）：** 一次给整条链，判断每一步。

你只负责调用 Judge、校验格式、保存原始输出。打分由我来做。

## 0. 约束

- 输入里有 BC-Plus 的内容，只能放在私有仓库，推送前先确认仓库是私有的。不推 main，不开 PR，公开仓库什么都不放。
- 不改输入，也不改提示词。跑完不要自行重跑。
- Judge 设置同冻结版：198830 上的 gpt-oss-120b，四副本 TP1，reasoning_effort = medium，temperature 0，seed 2026112004，输出上限 16384，前缀缓存开启。用完交还共享卡，常驻分配保留。
- 截断不设停止线：截断就重跑一次，仍然截断的按未判处理。
- 运行前核对下表哈希。

| 文件（本目录） | 哈希 |
|---|---|
| prompt_R_stage.txt | `b3bc69ca…a6e5` |
| prompt_R_whole.txt | `4fce3431…b8ce` |
| inputs/R_stage.jsonl（142 行） | `e0fa312d…e998` |
| inputs/R_whole.jsonl（12 行） | `ed8ad1dd…df9d` |

本目录里的 REF_LABELS.internal.json 是我打分用的，**不要放进任何请求**。build_reader_inputs.py 和 ledger_v133.py 是我生成输入用的，你不需要运行。

## 1. 运行

- 每一行是一个请求：system 用这一行 `prompt` 字段指定的提示词文件全文，user 用这一行的 `user` 字段，原样发送，不加任何东西。
- R_stage 的 142 行和 R_whole 的 12 行，各跑两遍（run a、run b），每遍从头开始，一共 308 次调用。同一遍内可以并发。
- **校验（程序做）：**
  - 输出必须是 JSON；
  - `labels` 里每一项都必须在这 10 个之内：有进展、重复核实、原地打转、自加限定、查没问的、追已排除、放过线索、漏采证据、改正、冲突不改；
  - `tier` 必须是“有进展 / 冗余 / 跑偏 / 无进展”之一；
  - R_whole 的 `steps` 必须覆盖 1 到该行 `steps` 字段的每一步，不多也不少。
  - 不合格的，把错误附在提示后面重试，最多 2 次；仍不合格的记为未判。不要替 Judge 修改内容。

## 2. 产出

**结果目录 `results/`：**
- R_stage_a.jsonl、R_stage_b.jsonl、R_whole_a.jsonl、R_whole_b.jsonl。
- 每行包含：id、passed、attempts（每次尝试的错误）、parsed、assistant_content、reasoning_full、input_tokens、output_tokens、finish_reason。

**REPORT.md 只写以下内容：**
- 各类请求的通过、重试、未判、截断次数；
- 平均输入和输出 token；
- 前缀缓存命中率；
- 文件链接。

私有分支：`review/chain-reader-test-20261125`

## 3. 回报（简短）

回报以下内容：
- 跑完没有；
- 未判和截断的情况；
- 结果文件的位置。
