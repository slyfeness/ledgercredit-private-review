# Codex 指令：20 条轨迹 · narr v2 与 narr v4 自拆需求版对照（Qwen3.8，每条 2 遍）

## 0. 做什么，为什么

建链提示词已经冻结，这一轮不改。要回答的是：链能不能可靠地还原轨迹里真实发生的事。所以把样本扩到 NEW20C 全部 20 条，两版各跑两遍，Claude 会对照原始轨迹逐项核查。

- **v2**：PROMPT_NARR_V2.json（sha 91fb3e17…）。
- **v4 自拆需求版**：PROMPT_NARR_V4_SELF_NEEDS.json（sha 1cb6f226…）。模型在同一次回复里先从题目拆出信息需求，再写链。

**已有的、条件完全相同的输出直接复用，不重跑**。模型、采样参数、服务配置、输入和输出上限都一样：

| 版本 | 复用 | 新跑 |
|---|---|---|
| v2 | 03、05、06、07、08、09、10、13、14、16，各 2 遍，共 20 份，来自 `chain-local-narr2-mech1-20261130/RAW/narr/` | 01、02、04、11、12、15、17、18、19、20，各 2 遍，共 **20 次调用** |
| v4 自拆 | 05、09、13、06，各 2 遍，共 8 份，来自 `chain-local-narr4-20261201/SELF_NEEDS/RAW/narr/` | 其余 16 条，各 2 遍，共 **32 次调用** |

新跑一共 52 次。链写得好不好，由 Claude 判断，你不评价。

## 1. 冻结文件（先核对哈希，对不上就停下来报告）

方案文件夹 `C:\Users\24413\.codex\chain-narr4s20-plan-20261201\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `PROMPT_NARR_V2.json`、`narr2.py` | v2 提示词，以及请求拼装（`narr2.narr_messages`）、核对和渲染程序 |
| `PROMPT_NARR_V4_SELF_NEEDS.json`、`narr4s.py` | v4 自拆需求版提示词，以及请求拼装（`narr4s.messages`）、核对、账本 |
| `narr4.py`、`narr3l.py`、`narr3.py`、`stage_chain.py` | 依赖的核对规则、公共函数和解析器 |
| `test_narr4s.py` | 离线测试，覆盖两版的请求拼装 |

另外要核对：
- **输入**：`chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD/` 里的 20 个 `.md`，和该目录的 `SHA256SUMS` 一致。
- **复用的输出**：上表两个来源文件夹里的对应文件，和各自运行文件夹的 `SHA256SUMS` 一致。

文件夹规则：
- 新建运行文件夹 `C:\Users\24413\.codex\chain-local-narr4s20-20261201\`，把冻结文件复制进去，复制后再核一遍哈希。
- 复用的输出原样复制到：
  - v2：`RAW/v2/narr/<pass>/<轨迹>.json`
  - v4 自拆：`RAW/v4s/narr/<pass>/<轨迹>.json`
- 写一份 `REUSED.json`，逐个列出复用文件的来源路径和哈希。
- 旧文件夹一律只读。`chain-narr4s20-review-20261201/` 是 Claude 的评估文件夹，不要读。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。
- **仓库**：只按第 6.5 节上传到私有复核仓库；其他仓库一律不推送，主代码仓库的 main 和 709a6b44 不碰。
- **GPU**：只用常驻作业 `205054` 的四张卡。跑完停服，四卡回到加载模型前的空闲读数。
- **不改冻结程序**：
  - v2 的请求用 `narr2.narr_messages(PROMPT_NARR_V2, 输入原文)` 拼；
  - v4 自拆的请求用 `narr4s.messages(PROMPT_NARR_V4_SELF_NEEDS, traj)` 拼，其中 `traj = stage_chain.parse_traj(输入原文)`。
- **不调参、不挑结果、不放宽输出上限、不改提示词**：重试只按第 3.4 节的规则来。
- **不评价**：回执里不贴链的正文。

## 3. 运行

### 3.0 离线测试（通过了才能调用模型）

```
python test_narr4s.py <输入目录>
```

必须输出 `ALL TESTS PASSED`，结果存成 `TESTS.log`。

### 3.1 服务（和之前正式各轮完全相同）

- 模型：Qwen3.8-27B，权重在 `/file_storage01/home/weiyu/lanyi/models/Qwen3.8-27B`。
- 两个 TP2 副本，上下文 98,304；开思考，`temperature=0.6`，`top_p=0.95`。
- 开前缀缓存；MTP 每次 2 个 token；固定编译缓存，开 CUDA graph，捕获上限 512。
- 当前常驻的服务是这套配置就直接用，不是就先停掉再按这套启动。
- 不开服务端 JSON 约束解码。
- 输出上限：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。
- `cache_salt`：
  - v2 写 `ledger-n2x20-20261201-<pass>-<轨迹>`；
  - v4 自拆写 `ledger-n4s20-20261201-<pass>-<轨迹>`。

### 3.2 调度

52 次调用一开始就全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。

### 3.3 自检

先发一次很短的请求（例如 `max_tokens=64`），确认服务通了，结果写进 `RESIDENT_READY_NARR4S20.json`，不计入结果。

### 3.4 解析和重试（规则事先定好）

1. 先按 R45 第 4.3 节修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. `reasoning_content` 为空，重试 1 次。
4. 除以上情况一律不重跑。每次重试都要记录原因，每次尝试都保留在 `attempts` 里，包括被截断的。

## 4. 保存

新跑的每次调用存一个文件：
- v2：`RAW/v2/narr/<pass>/<轨迹>.json`
- v4 自拆：`RAW/v4s/narr/<pass>/<轨迹>.json`

每个文件的内容包括：
- **返回内容**：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`；
- **修复和重试**：是否 `repaired`，重试次数和原因，全部 `attempts`；
- **用时**：`elapsed`，以及发出、完成的时间戳；
- **输入**：输入 token 数、`max_tokens`、messages 的 SHA-256。

复用的文件按原样保存，不改。

## 5. 程序核对和渲染（全部跑完后执行；20 个轨迹编号用逗号隔开）

```
python narr4s.py <输入目录> <运行文件夹>/RAW/v4s <运行文件夹>/V4S_OUT <20 个轨迹>
python narr2.py  <输入目录> <运行文件夹>/RAW/v2/narr <运行文件夹>/V2_OUT <20 个轨迹>
```

- 第一条生成 `V4S_OUT/NARR4S_CHECKS.json`（原样和规整后两种视图）、`V4S_OUT/CHAINS_FOR_CLAUDE/`、`V4S_OUT/LEDGERS/`。
- 第二条生成 `V2_OUT/NARR2_CHECKS.json`、`V2_OUT/CHAINS_FOR_CLAUDE/`。

## 6. 报告：`REPORT_NARR4S20.md` 和 `REPORT_NARR4S20.json`

开头写一句：「链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。」然后报告以下内容：

1. **复用和新跑**：两版各自复用了哪些文件、新跑了哪些调用，哈希是否全部核对通过。
2. **JSON**（只算新跑的调用，两版分开报）：首次就有效的比例、靠修复才有效的数量、重试次数（按原因分）、截断次数、最终失败的调用。
3. **思考长度**：两版分开，每次调用 `reasoning_content` 的字符数，附一张表：每条轨迹的调用次数、输入字符数、两遍的思考字符数（复用的也列，注明"复用"）。
4. **程序核对**：
   - v4 自拆：`NARR4S_CHECKS.json` 的 `per_pass_totals` 和 `normalized_totals` 原样列出；
   - v2：`NARR2_CHECKS.json` 的 `per_pass_totals` 原样列出；
   - 另附每条轨迹 `problems` 的条数，只报条数。
5. **成本**（只算新跑的调用，两版分开）：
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
  - 新建分支 `review/chain-local-narr4s20-20261201`，放在 `experiments/` 下。
- **传什么**：
  - 方案文件夹 `chain-narr4s20-plan-20261201/`；
  - 运行文件夹 `chain-local-narr4s20-20261201/`：报告、`RAW/`、`V4S_OUT/`、`V2_OUT/`、`REUSED.json`、驱动程序和测试日志。
- **不传什么**：
  - key、token、密码、`.env`、带凭据的配置；
  - 模型权重；
  - 编译缓存、`__pycache__`；
  - 单个超过 50 MB 的文件；
  - 测试分片；
  - 评估文件夹 `chain-narr4s20-review-20261201/`。
- **提交前检查**：扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并列出要提交的文件清单核对。有一项不过就不提交，停下报告。
- **不强推、不改历史。**
- **记录**：提交后写 `RESULT_COMMIT.json`，内容包括仓库、是否私有、分支、commit、目录、文件数。

## 7. 回执

用中文、大白话写，内容包括：
- 第 6 节第 1–6 项的要点；
- 文件路径；
- 上传的分支、commit 和链接。

不要评价链的好坏，也不要贴链的内容。
