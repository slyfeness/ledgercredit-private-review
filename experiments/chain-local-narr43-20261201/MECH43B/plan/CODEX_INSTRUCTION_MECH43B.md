# Codex 指令：v4.3 第二阶段 · 三组表示的机制判别对照（Qwen3.8）

**本指令取代 `chain-narr43-plan-20261201/CODEX_INSTRUCTION_NARR43.md` 的第 5 节，那一节不要执行。**

**前提**：第一阶段已经完成并上传，运行文件夹 `C:\Users\24413\.codex\chain-local-narr43-20261201\` 里已有：
- `RAW/needs/`
- `OUT/NORMALISED/`
- `OUT_V42/NORMALISED/`
- `REUSED/v2/`
- `INPUTS`（或封存输入目录）

任何一项缺失，停下报告。

## 0. 做什么，为什么

我们要弄清楚两件事：
1. 让模型整理信息，到底有没有帮助？
2. 写成完整的自然语言叙述，有没有额外帮助？

为此，用同一个 Judge、同一套两步提示词、同样的原文回查上限（16 项），对五组表示做机制判别：

| 组 | 内容 | 链数 |
|---|---|---|
| A 骨架 | 只有程序骨架，没有任何模型写的内容 | 8 条轨迹 × 判别 2 次 = 16 |
| B 结构化 | v4.3 输出中的结构化部分，去掉叙述 | 两遍 = 16 |
| C 完整链 | v4.3 完整输出 | 两遍 = 16 |
| v4.2 | v4.2 完整输出（复用） | 16 |
| v2 | v2 链（复用） | 16 |

共 80 条链，每条两步，共 **160 次调用**。

判别结果的好坏由 Claude 计分和判断，你不评价，也不按版本做任何统计。

## 1. 冻结文件（先核对哈希，对不上就停下报告）

方案文件夹 `C:\Users\24413\.codex\chain-mech43b-plan-20261201\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `mech43b.py` | 五组的统一渲染、两步请求生成、原文截取、汇总 |
| `mech43.py`、`narr42.py`、`narr41.py`、`narr4.py`、`narr4s.py`、`narr3l.py`、`narr3.py`、`stage_chain.py` | 依赖模块 |
| `PROMPT_MECH43B_STEP1.md`、`PROMPT_MECH43_STEP2.md` | 判别提示词，由 `mech43b.py` 读取 |
| `test_mech43b.py` | 离线测试 |

把方案文件夹复制到运行文件夹的 `MECH43B/plan/`，复制后再核一遍哈希。

## 2. 硬约束

和第一阶段相同：
- 测试分片绝不打开；
- 不调外部接口；
- 只按第 7 节上传；
- 只用作业 `205054` 的四张卡，跑完停服，四卡回到空闲读数；
- 不改冻结程序和提示词，请求只用 `mech43b.py` 生成；
- 不调参、不挑结果、不放宽上限；
- 不评价，回执里不贴链、判别结果的正文。

## 3. 服务与通用规则

服务配置、输出上限、调度、自检（写 `RESIDENT_READY_MECH43B.json`）、解析和重试、每次调用的保存字段，都和 `CODEX_INSTRUCTION_NARR43.md` 第 3 节完全相同。

## 4. 离线测试（通过了才能调用模型）

```
python MECH43B/plan/test_mech43b.py <输入目录> <运行文件夹>/OUT_V42/NORMALISED <运行文件夹>/REUSED/v2/narr <运行文件夹>/RAW/needs
```

必须输出 `ALL TESTS PASSED`，结果存成 `MECH43B/TESTS.log`。

## 5. 清单与盲化

1. 列出 80 条链，needs 一律用 `RAW/needs/<轨迹>.json`。轨迹是 new20c_06、09、10、13、15、16、18、19。

   | 组 | kind | parsed | 每条轨迹几条 |
   |---|---|---|---|
   | A | `skeleton` | `null` | 2 条，分别记为副本 r1、r2 |
   | B | `struct` | `OUT/NORMALISED/<pass>/<轨迹>.json` | pass1、pass2 各 1 |
   | C | `v4x` | `OUT/NORMALISED/<pass>/<轨迹>.json` | pass1、pass2 各 1 |
   | v4.2 | `v4x` | `OUT_V42/NORMALISED/<pass>/<轨迹>.json` | pass1、pass2 各 1 |
   | v2 | `v2` | `REUSED/v2/narr/<pass>/<轨迹>.json` | pass1、pass2 各 1 |

2. 用固定种子 `20261202` 把 80 条随机排列，依次编号 `m01`…`m80`。写两个文件：
   - `MECH43B/manifest.json`：字段 chain_id、kind、tid、parsed、needs；
   - `MECH43B/KEY.json`：chain_id → 组（A/B/C/v4.2/v2）、遍次或副本、轨迹。
   
   KEY.json 只用于事后对应，不进入任何请求。
3. 运行：
   ```
   python MECH43B/plan/mech43b.py render <输入目录> MECH43B/manifest.json MECH43B/J1
   ```

## 6. 判别

1. **第一步**：80 次调用。请求用 `MECH43B/J1/<id>.step1.json`；`cache_salt` 写 `mech43b-20261201-<id>-s1`。结果存到 `MECH43B/S1/<id>.json`。
   - A 组同一条轨迹的两个副本，是两次独立调用，`cache_salt` 不同，不能拿一个结果复制成另一个。
2. **生成第二步的请求**：
   ```
   python MECH43B/plan/mech43b.py step2 <输入目录> MECH43B/manifest.json MECH43B/S1 MECH43B/J2
   ```
3. **第二步**：80 次调用。请求用 `MECH43B/J2/<id>.step2.json`；`cache_salt` 写 `mech43b-20261201-<id>-s2`。结果存到 `MECH43B/S2/<id>.json`。
   - 第一步最终解析失败的链，不做第二步，在报告里列出。
4. **汇总**：
   ```
   python MECH43B/plan/mech43b.py collect MECH43B/manifest.json MECH43B/S1 MECH43B/S2 MECH43B/PREDICTIONS.json
   ```

## 7. 报告与上传

`MECH43B/REPORT_MECH43B.md` 和 `.json`：
1. **哈希**：方案文件夹、引用的第一阶段文件是否全部核对通过。
2. **JSON**：两步各自的首次有效率、修复、重试（按原因分）、截断、最终失败。
3. **回查**：每条链要求看原文的次数的分布，按链编号列出，不按组汇总；格式不对、无法截取的项数。
4. **耗时与用量**：两步分开报，含输入、输出 token，MTP 接受率，KV 峰值。
5. **GPU**：停服与空闲读数。

写好运行文件夹的 `SHA256SUMS` 后，上传：
- 仓库 `slyfeness/ledgercredit-private-review`，上传前先确认仍是私有仓库；
- 分支 `review/chain-local-narr43-20261201`，在第一阶段的提交之后新增提交，不改历史，不强推；
- 传 `MECH43B/` 全部内容（含 KEY.json 和 plan 副本）、报告和日志；
- 不传：key、凭据、模型权重、缓存、单个超过 50 MB 的文件、测试分片、评估文件夹 `chain-narr43-review-20261201/`；
- 提交前扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并核对文件清单，有一项不过就不提交，停下报告；
- 提交后写 `RESULT_COMMIT_MECH43B.json`。

## 8. 回执

用中文、大白话写：
- 报告要点；
- 文件路径；
- 分支、commit 和链接。

不要评价，也不要贴链或判别结果的内容。
