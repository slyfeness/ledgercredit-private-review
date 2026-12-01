# Codex 指令：narr v4.2 · 20 条轨迹 · 每条 2 遍（Qwen3.8）

## 0. 做什么，为什么

v4.1 内容没退步，但链又长又漏：
- 原话塞在正文里；
- 同一个计划在两行各写一遍；
- 依据核查铺得太开；
- 旧文档被重新利用时没有记下。

v4.2 改的是提示词和程序：
- 每段思考只写一次：理解进本行，计划进下一行；
- 原话放进单独字段，正文只写短中文；
- 证据分"本次新内容"和"旧证据"；
- 依据核查只核关键说法；
- 程序把"打开旧文档"的片段标成旧文档，并检查年份先后是否矛盾。

这一轮用 v4.2 把 NEW20C 的 20 条各跑两遍，共 **40 次调用**，不复用旧输出。链写得好不好，由 Claude 判断，你不评价。

## 1. 冻结文件（先核对哈希，对不上就停下来报告）

方案文件夹 `C:\Users\24413\.codex\chain-narr42-plan-20261201\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `PROMPT_NARR_V42.json` | v4.2 提示词（system 和 user 模板） |
| `NEEDS_FROZEN/new20c_01.json` … `new20c_20.json` | 冻结好的 20 份信息需求，取 `parsed` 字段 |
| `narr42.py` | 请求拼装（`narr42.narr_messages`，含"打开旧文档"的标注）、核对、搜索反馈、依据核查校验、渲染和账本 |
| `narr41.py`、`narr4.py`、`narr4s.py`、`narr3l.py`、`narr3.py`、`stage_chain.py` | 依赖的核对规则、公共函数和解析器 |
| `test_narr42.py` | 离线测试 |
| `PROMPT_V42_SYSTEM.md`、`make_prompt_v42.py`、`NEEDS_REVIEW.md` | 提示词正文、生成脚本和冻结需求的核对记录，只核对、只上传，不运行 |

另外要核对输入：`chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD/` 里的 20 个 `.md`，和该目录的 `SHA256SUMS` 一致。

文件夹规则：
- 新建运行文件夹 `C:\Users\24413\.codex\chain-local-narr42-20261201\`，把冻结文件复制进去，复制后再核一遍哈希。
- 把 `NEEDS_FROZEN/` 里的 20 个文件原样复制到 `RAW/needs/<轨迹>.json`，复制后核哈希。
- 旧文件夹一律只读。`chain-narr42-review-20261201/` 是 Claude 的评估文件夹，不要读。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。
- **仓库**：只按第 6.5 节上传到私有复核仓库；其他仓库一律不推送，主代码仓库的 main 和 709a6b44 不碰。
- **GPU**：只用常驻作业 `205054` 的四张卡。跑完停服，四卡回到加载模型前的空闲读数。
- **不改冻结程序**：请求用下面的方式拼，不手写：
  ```python
  traj  = stage_chain.parse_traj(输入原文)
  needs = json.load(open('RAW/needs/<轨迹>.json'))['parsed']
  messages = narr42.narr_messages(PROMPT_NARR_V42, traj, needs)
  ```
- **不调参、不挑结果、不放宽输出上限、不改提示词、不改冻结需求**：重试只按第 3.4 节的规则来。
- **不评价**：回执里不贴链的正文。

## 3. 运行

### 3.0 离线测试（通过了才能调用模型）

```
python test_narr42.py <输入目录>
```

必须输出 `ALL TESTS PASSED`，结果存成 `TESTS.log`。

### 3.1 服务（和之前正式各轮完全相同）

- 模型：Qwen3.8-27B，权重在 `/file_storage01/home/weiyu/lanyi/models/Qwen3.8-27B`。
- 两个 TP2 副本，上下文 98,304；开思考，`temperature=0.6`，`top_p=0.95`。
- 开前缀缓存；MTP 每次 2 个 token；固定编译缓存，开 CUDA graph，捕获上限 512。
- 当前常驻的服务是这套配置就直接用，不是就先停掉再按这套启动。
- 不开服务端 JSON 约束解码。
- 输出上限：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。
- `cache_salt` 写 `ledger-n42-20261201-<pass>-<轨迹>`。

### 3.2 调度

40 次调用一开始就全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。

### 3.3 自检

先发一次很短的请求（例如 `max_tokens=64`），确认服务通了，结果写进 `RESIDENT_READY_NARR42.json`，不计入结果。

### 3.4 解析和重试（规则事先定好）

1. 先按 R45 第 4.3 节修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. `reasoning_content` 为空，重试 1 次。
4. 除以上情况一律不重跑。缺 `claim_checks`、`plan_quote`、`read_quotes`、`repeat` 或某个字段内容不全，**不算**解析失败，不重试，原样保存，由程序核对报出来。
5. 每次重试都要记录原因，每次尝试都保留在 `attempts` 里，包括被截断的。

## 4. 保存

每次调用存一个文件：`RAW/narr/<pass>/<轨迹>.json`，`<pass>` 是 `pass1` 或 `pass2`。

每个文件的内容包括：
- **返回内容**：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`；
- **修复和重试**：是否 `repaired`，重试次数和原因，全部 `attempts`；
- **用时**：`elapsed`，以及发出、完成的时间戳；
- **输入**：输入 token 数、`max_tokens`、messages 的 SHA-256、所用需求文件的 SHA-256。

## 5. 程序核对和渲染（全部跑完后执行；20 个轨迹编号用逗号隔开）

```
python narr42.py <输入目录> <运行文件夹>/RAW <运行文件夹>/OUT <20 个轨迹>
```

生成：
- `OUT/NARR42_CHECKS.json`：原样和规整后两种视图的合计、每条轨迹的核对结果、格式修正记录；
- `OUT/CHAINS_FOR_CLAUDE/`：每条轨迹一个文件，两遍并排；
- `OUT/LEDGERS/<pass>/`：每条轨迹的账本和依据核查。

## 5.5 输入核实（只报告，不改输入）

如果能找到生成 `NEW20C_INPUTS_V12_NOGOLD` 的原始轨迹日志，统计"同一篇文档再次返回时，返回片段和第一次不同"的次数，写进报告。现在的输入对再次返回的文档一律写"内容略"，Claude 要据此判断会不会漏掉新内容。找不到原始日志就如实报告找不到，不要为此改输入。

## 6. 报告：`REPORT_NARR42.md` 和 `REPORT_NARR42.json`

开头写一句：「链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。」然后报告以下内容：

1. **哈希**：冻结文件、输入、需求复制是否全部核对通过。
2. **JSON**：首次就有效的比例、靠修复才有效的数量、重试次数（按原因分）、截断次数、最终失败的调用；`parsed` 里缺 `claim_checks` 的份数，以及证据里 `kind` 不是"本次新内容"或"旧证据"的条数（只报条数）。
3. **思考长度**：每次调用 `reasoning_content` 的字符数，附一张表：每条轨迹的调用次数、输入字符数、两遍的思考字符数。
4. **程序核对**：`NARR42_CHECKS.json` 的 `per_pass_totals` 和 `normalized_totals` 原样列出；另附每条轨迹 `problems` 的条数，只报条数。
5. **成本**：
   - 墙钟用时，单次调用用时的中位数和最大值；
   - 输入 token、输出 token（所有尝试合计，其中思考占多少）；
   - MTP 接受率、KV 峰值。
6. **GPU**：四卡是否回到空闲读数。

另外：
- 给运行文件夹写一份 `SHA256SUMS`；
- 在桌面放一个复核 ZIP，解压后核验哈希。

## 6.5 上传到私有复核仓库

全部完成、`SHA256SUMS` 写好之后再上传。

- **仓库和位置**：
  - 仓库：`slyfeness/ledgercredit-private-review`。上传前先确认它仍是私有仓库（例如 `gh repo view --json visibility`），不是私有就停下报告。
  - 新建分支 `review/chain-local-narr42-20261201`，放在 `experiments/` 下。
- **传什么**：
  - 方案文件夹 `chain-narr42-plan-20261201/`；
  - 运行文件夹 `chain-local-narr42-20261201/`：报告、`RAW/`（含 `needs/`）、`OUT/`、驱动程序和测试日志。
- **不传什么**：
  - key、token、密码、`.env`、带凭据的配置；
  - 模型权重；
  - 编译缓存、`__pycache__`；
  - 单个超过 50 MB 的文件；
  - 测试分片；
  - 评估文件夹 `chain-narr42-review-20261201/`。
- **提交前检查**：扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并列出要提交的文件清单核对。有一项不过就不提交，停下报告。
- **不强推、不改历史。**
- **记录**：提交后写 `RESULT_COMMIT.json`，内容包括仓库、是否私有、分支、commit、目录、文件数。

## 7. 回执

用中文、大白话写，内容包括：
- 第 6 节第 1–6 项的要点；
- 文件路径；
- 上传的分支、commit 和链接。

不要评价链的好坏，也不要贴链的内容。
