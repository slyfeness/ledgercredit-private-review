# Codex 指令：narr v4.3 · 8 条回归集 · 建链与机制判别对照（Qwen3.8）

## 0. 做什么，为什么

复核发现，v4.2 的链在几处关键关系上写错了：
- 用实际查询改写了原计划；
- 把材料内容写成了 agent 的认知；
- 计划和旧证据的利用放错了行；
- 把讨论过的候选写成"始终未处理"。

v4.3 改了提示词和程序，专门针对这几处。这一轮分两个阶段：

- **第一阶段（建链）**：用 v4.3 把 8 条轨迹各独立生成 2 遍，共 16 次调用，程序核对并渲染，上传，**然后停下**。Claude 先按封存的关系检查复核这 16 份输出。
- **第二阶段（机制判别）**：只有收到用户"执行第二阶段"的明确指示才做。用同一个 Judge，对 v4.3、v4.2、v2 三个版本各 16 条链做两步判别，共 96 次调用，输出预测结果，上传。

链和判别结果的好坏都由 Claude 判断，你不评价。本轮不扩大到 20 条，不改训练和奖励模块。

## 1. 冻结文件（先核对哈希，对不上就停下报告）

方案文件夹 `C:\Users\24413\.codex\chain-narr43-plan-20261201\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `PROMPT_NARR_V43.json` | v4.3 建链提示词（system 和 user 模板） |
| `PROMPT_V43_SYSTEM.md`、`make_prompt_v43.py` | 提示词正文和生成脚本，只核对、只上传，不运行 |
| `NEEDS_FROZEN/new20c_*.json` | 冻结的信息需求，与 v4.1、v4.2 相同 |
| `narr43.py` | 建链的请求拼装（`narr43.narr_messages`）、核对、文档号规整、渲染、账本 |
| `narr42.py`、`narr41.py`、`narr4.py`、`narr4s.py`、`narr3l.py`、`narr3.py`、`stage_chain.py` | 依赖模块 |
| `mech43.py` | 机制判别：把链渲染成不带版本标识的统一文本，生成两步判别的请求，截取原文，汇总结果 |
| `PROMPT_MECH43_STEP1.md`、`PROMPT_MECH43_STEP2.md` | 判别提示词，由 `mech43.py` 读取 |
| `test_narr43.py`、`test_mech43.py` | 离线测试 |
| `CHANGES_V43.md`、`NEEDS_REVIEW.md` | 说明文件，只上传 |

还要核对三样东西：
- **输入**：`chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD/` 中的 8 个 `.md`（new20c_06、09、10、13、15、16、18、19），与该目录的 `SHA256SUMS` 一致。
- **复用的 v4.2 输出**：`chain-local-narr42-20261201/RAW/narr/pass1|pass2/` 下这 8 条，与该运行文件夹的 `SHA256SUMS` 一致，对应 commit 129d7996。
- **复用的 v2 输出**：`chain-local-narr4s20-20261201/RAW/v2/narr/pass1|pass2/` 下这 8 条，与该运行文件夹的 `SHA256SUMS` 一致，对应 commit ed1a4e81。

文件夹规则：
- 新建运行文件夹 `C:\Users\24413\.codex\chain-local-narr43-20261201\`。把冻结文件复制进去，复制后再核一遍哈希。
- 把这 8 条的冻结需求复制到 `RAW/needs/<轨迹>.json`。
- 复用的输出原样复制：
  - v4.2 → `REUSED/v42/narr/<pass>/<轨迹>.json`
  - v2 → `REUSED/v2/narr/<pass>/<轨迹>.json`
  
  另写一份 `REUSED.json`，列出来源路径和哈希。
- 旧文件夹一律只读。`chain-narr43-review-20261201/` 是 Claude 的评估文件夹，不要读、不要上传。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。建链和判别都只用本地的 Qwen3.8-27B 服务。
- **仓库**：只按第 7 节上传到私有复核仓库；其他仓库一律不推送，主代码仓库的 main 和 709a6b44 不碰。
- **GPU**：只用常驻作业 `205054` 的四张卡。每个阶段跑完都要停服，四卡回到加载模型前的空闲读数。
- **不改冻结程序和提示词。** 请求一律用下面的函数拼，不手写：
  - 建链：`narr43.narr_messages(PROMPT_NARR_V43, traj, needs)`
  - 判别：由 `mech43.py render` 和 `mech43.py step2` 生成
- **不调参、不挑结果、不放宽输出上限**：
  - 两遍是两次独立调用，`cache_salt` 不同；
  - 不能拿同一份输出充当两遍；
  - 每次尝试都保留，包括失败和截断的。
- **不评价**：回执里不贴链、判别结果的正文。

## 3. 服务与通用规则（两个阶段相同）

**服务配置**和之前正式各轮完全相同：
- 模型：Qwen3.8-27B，权重在 `/file_storage01/home/weiyu/lanyi/models/Qwen3.8-27B`；
- 两个 TP2 副本，上下文 98,304；
- 开思考，`temperature=0.6`，`top_p=0.95`；
- 开前缀缓存；MTP 每次 2 个 token；固定编译缓存，开 CUDA graph，捕获上限 512；
- 不开服务端 JSON 约束解码。

**输出上限**：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。

**调度**：每个阶段的调用一开始就全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。正式调用前，先发一次很短的自检请求（例如 `max_tokens=64`），结果写进 `RESIDENT_READY_<阶段>.json`，不计入结果。

**解析和重试**（规则事先定好）：
1. 先修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. `reasoning_content` 为空，重试 1 次。
4. 字段缺失或内容不全，**不算**解析失败，不重试，原样保存。
5. 每次重试都记录原因，每次尝试都保留在 `attempts` 里。

**每次调用存一个文件**，内容包括：
- `parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`；
- 是否 `repaired`，重试次数和原因，全部 `attempts`；
- `elapsed`，以及发出、完成的时间戳；
- 输入 token 数、`max_tokens`、messages 的 SHA-256。

## 4. 第一阶段：建链（16 次调用）

### 4.0 离线测试（通过了才能调用模型）

```
python test_narr43.py <输入目录>
python test_mech43.py <输入目录> <运行文件夹>/REUSED/v42/narr <运行文件夹>/REUSED/v2/narr <运行文件夹>/RAW/needs
```

两条都必须输出 `ALL TESTS PASSED`，结果存成 `TESTS.log`。

注意：`test_mech43.py` 用到 new20c_10 的冻结需求，所以要先完成第 1 节的复制。

### 4.1 生成

- 8 条 × 2 遍 = 16 次调用；`cache_salt` 写 `ledger-n43-20261201-<pass>-<轨迹>`。
- 保存到 `RAW/narr/<pass>/<轨迹>.json`。

### 4.2 程序核对和渲染

```
python narr43.py <输入目录> <运行文件夹>/RAW <运行文件夹>/OUT <8 个轨迹，逗号分隔>
python narr43.py <输入目录> <运行文件夹>/REUSED/v42 <运行文件夹>/OUT_V42 <同上>
```

第二条用同一套程序处理复用的 v4.2 输出，作为同口径对照。处理之前，先把 `RAW/needs/` 复制到 `REUSED/v42/needs/`。

两条命令各生成：
- `NARR43_CHECKS.json`：原样视图和规整后视图都有；
- `CHAINS_FOR_CLAUDE/`、`NORMALISED/`、`LEDGERS/`。

### 4.3 第一阶段报告：`REPORT_NARR43_STAGE1.md` 和 `.json`

开头写一句：「链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题，疑点不等于错误。」然后报告：

1. **哈希**：冻结文件、输入、需求、复用输出是否全部核对通过。
2. **JSON**：首次就有效的比例、靠修复才有效的数量、重试次数（按原因分）、截断、最终失败的调用；缺 `leads`、`plan_quote`、`read_quotes` 的份数。
3. **思考长度和耗时**：每次调用的思考字符数、用时；输入、输出 token。
4. **程序核对**：`OUT/NARR43_CHECKS.json` 和 `OUT_V42/NARR43_CHECKS.json` 两份的 `per_pass_totals_raw`、`per_pass_totals_normalised` 原样列出；每条轨迹 `problems` 的条数，只报条数。
5. **文档号规整**：按 leading_id / title / ambiguous / unknown 分别计数。
6. **GPU**：是否停服，四卡是否回到空闲读数。

然后写 `SHA256SUMS`，按第 7 节上传，回执按第 8 节写。**到这里停下，不进入第二阶段。**

## 5. 第二阶段：机制判别（收到"执行第二阶段"后才做，96 次调用）

### 5.1 清单与盲化

1. 列出 48 条链：

| 版本 | 遍次 | 用哪份输出 | kind |
|---|---|---|---|
| v4.3 | 2 遍 | `OUT/NORMALISED/<pass>/<轨迹>.json` | `v4x` |
| v4.2 | 2 遍 | `OUT_V42/NORMALISED/<pass>/<轨迹>.json` | `v4x` |
| v2 | 2 遍 | `REUSED/v2/narr/<pass>/<轨迹>.json` | `v2` |

   每版本各 16 条。needs 一律用 `RAW/needs/<轨迹>.json`。
2. 用固定种子 `20261201` 把 48 条随机排列，依次编号 `c01`…`c48`。写两个文件：
   - `MECH/manifest.json`：字段 chain_id、kind、tid、parsed、needs；
   - `MECH/KEY.json`：chain_id → 版本、遍次、轨迹。
   
   **KEY.json 只用于事后对应，不进入任何请求。** manifest 里的路径也不进入请求，`mech43.py` 只读取文件内容。
3. 运行 `python mech43.py render <输入目录> MECH/manifest.json MECH/J1`，生成每条链的统一文本 `<id>.chain.md` 和第一步请求 `<id>.step1.json`。

### 5.2 第一步：48 次调用

- 请求用 `MECH/J1/<id>.step1.json` 里的 messages。
- `cache_salt` 写 `mech43-20261201-<id>-s1`。
- 结果存到 `MECH/S1/<id>.json`，格式同第 3 节。

### 5.3 第二步：48 次调用

- 运行 `python mech43.py step2 <输入目录> MECH/manifest.json MECH/S1 MECH/J2`。
- 请求用 `MECH/J2/<id>.step2.json` 里的 messages。
- `cache_salt` 写 `mech43-20261201-<id>-s2`。
- 结果存到 `MECH/S2/<id>.json`。
- 第一步最终解析失败的链，不做第二步，在报告里列出。

### 5.4 汇总

```
python mech43.py collect MECH/manifest.json MECH/S1 MECH/S2 MECH/PREDICTIONS.json
```

### 5.5 第二阶段报告：`REPORT_NARR43_STAGE2.md` 和 `.json`

1. **JSON**：两步各自的首次有效率、修复、重试（按原因分）、截断、最终失败。
2. **回查**：每条链要求看原文的次数的分布，以及有多少项格式不对、无法截取（数 `MECH/J2/*.windows.json` 和窗口里的说明文字）。
3. **耗时与用量**：两步分开报，含 MTP 接受率、KV 峰值。
4. **GPU**：停服与空闲读数。

**不要**根据 KEY.json 去按版本统计判别结果，计分由 Claude 来做。

写好 `SHA256SUMS` 后，上传到同一分支（新增提交，不改历史），回执按第 8 节写。

## 6. 由谁负责什么

| 事项 | 负责人 |
|---|---|
| 运行、保存、程序核对、渲染、盲化、汇总、上传 | Codex |
| 16 份 v4.3 输出的关系复核（按封存检查表）、是否进入第二阶段 | Claude 复核，用户决定 |
| 判别结果计分、逐条判断误判和漏判来自链还是来自 Judge、结论 | Claude |

## 7. 上传到私有复核仓库

两个阶段都在 `SHA256SUMS` 写好之后再上传。

- **仓库和位置**：
  - 仓库：`slyfeness/ledgercredit-private-review`。上传前先确认它仍是私有仓库（例如 `gh repo view --json visibility`），不是私有就停下报告。
  - 分支 `review/chain-local-narr43-20261201`，放在 `experiments/` 下。
  - 第二阶段在同一分支上新增提交。
- **传什么**：
  - 方案文件夹 `chain-narr43-plan-20261201/`；
  - 运行文件夹 `chain-local-narr43-20261201/`：报告、`RAW/`、`REUSED/`、`OUT/`、`OUT_V42/`、`MECH/`（含 KEY.json）、驱动程序和测试日志。
- **不传什么**：
  - key、token、密码、`.env`、带凭据的配置；
  - 模型权重；
  - 编译缓存、`__pycache__`；
  - 单个超过 50 MB 的文件；
  - 测试分片；
  - 评估文件夹 `chain-narr43-review-20261201/`。
- **提交前检查**：扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并列出要提交的文件清单核对。有一项不过就不提交，停下报告。
- **不强推、不改历史。**
- **记录**：每次提交后写 `RESULT_COMMIT_<阶段>.json`，内容包括仓库、是否私有、分支、commit、目录、文件数。

## 8. 回执

用中文、大白话写，内容包括：
- 本阶段报告的要点；
- 文件路径；
- 上传的分支、commit 和链接。

第一阶段的回执最后写一句：「第一阶段已完成，等待 Claude 复核和用户指示，未进入第二阶段。」

不要评价链和判别结果的好坏，也不要贴它们的内容。
