# Codex 指令：建链 narr v4（Qwen3.8，4 条轨迹 × 2 遍）

## 0. 做什么，为什么

这一版用用户定稿的提示词（PROMPT_NARR_V4.json，原文一字未改）。它保留 v2 的提取质量和 v3-lite 的四列对照结构：每行写 why、targets、evidence、read，最后写 ending。"得到了什么"和辅助账本由程序根据这些记录拼出来。

- 只跑 05、09、13、06 四条，每条两遍，共 8 次建链调用。
- **不调用信息需求提示词**，直接复用 narr v3 运行里这 4 条的信息需求输出。
- 链写得好不好，由 Claude 判断，你不评价。

## 1. 冻结文件（先核对哈希，对不上就停下来报告）

方案文件夹 `C:\Users\24413\.codex\chain-narr4-plan-20261201\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `PROMPT_NARR_V4.json` | v4 建链提示词（用户定稿原文） |
| `narr4.py` | 请求拼装、核对、可读链、账本 |
| `narr3l.py`、`narr3.py`、`stage_chain.py` | `narr4.py` 依赖的公共函数和解析器 |
| `test_narr4.py`、`TRIAL_OFFLINE/make_expected_05.py` | 离线测试和测试用的预期链 |
| `make_prompt_v4.py` | 留档，不要重新运行 |
| `DRAFT_CLAUDE/` | Claude 之前的草稿，仅留档，不使用 |

另外两处输入也要核对：
- **轨迹**：`chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD/` 里的 `new20c_05/09/13/06.md`，和该目录的 `SHA256SUMS` 一致。
- **信息需求**：`chain-local-narr3-20261130/RAW/needs/` 里这 4 条的 `.json`，和该运行文件夹的 `SHA256SUMS` 一致。

文件夹规则：
- 新建运行文件夹 `C:\Users\24413\.codex\chain-local-narr4-20261201\`，把冻结文件复制进去，复制后再核一遍哈希。
- 把上面 4 份信息需求原样复制到运行文件夹的 `RAW/needs/`。
- 驱动程序从运行文件夹里的副本导入。
- 旧文件夹一律只读。`chain-narr4-review-20261201/` 是 Claude 的评估文件夹，不要读。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。
- **仓库**：只按第 6.5 节上传到私有复核仓库，其他仓库一律不推送；主代码仓库的 main 和 709a6b44 不碰。
- **GPU**：只用常驻作业 `205054` 的四张卡。跑完停服，四卡回到加载模型前的空闲读数。
- **不改冻结程序**：请求一律用 `narr4.narr_messages(PROMPT_NARR_V4, traj, 信息需求)` 拼，`traj = stage_chain.parse_traj(输入原文)`。
- **不调参、不挑结果、不放宽输出上限**：重试只按第 3.4 节的规则来，并记录次数。
- **不评价**：回执里不贴链的正文。

## 3. 运行

### 3.0 离线测试（通过了才能调用模型）

```
python test_narr4.py <输入目录> <运行文件夹>/RAW/needs
```

必须输出 `ALL TESTS PASSED`，结果存成 `TESTS.log`。

### 3.1 服务（和 narr v2、v3 正式那两轮完全相同）

- 模型：Qwen3.8-27B，权重在 `/file_storage01/home/weiyu/lanyi/models/Qwen3.8-27B`。
- 两个 TP2 副本，上下文 98,304；开思考，`temperature=0.6`，`top_p=0.95`。
- 开前缀缓存；MTP 每次 2 个 token；固定编译缓存，开 CUDA graph，捕获上限 512。
- 当前常驻的服务如果不是这套配置，先停掉，再按这套配置启动。
- 服务和中转沿用上一轮的 `serve_r46.sh`、`relay_r46.py`、`client_relay_r46.py`、`service_backend.py`，复制到新运行文件夹使用。
- 不开服务端 JSON 约束解码。
- 输出上限：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。不要为了提速限制思考或输出长度。
- `cache_salt`：`ledger-narr4-20261201-<pass>-<轨迹>`。

### 3.2 调度

- 8 次调用一开始就全部发出。
- 按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。

### 3.3 自检

先发一次很短的请求确认服务通了（例如 `max_tokens=64`），结果写进 `RESIDENT_READY_NARR4.json`，不计入结果。

### 3.4 解析和重试（规则事先定好）

1. 先按 R45 第 4.3 节修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. `reasoning_content` 为空，重试 1 次。
4. 除以上情况一律不重跑。每次重试都要记录原因，每次尝试都保留在 `attempts` 里，包括被截断的。

## 4. 保存

每次调用存成一个文件：`RAW/narr/<pass>/<轨迹>.json`。

每个文件的内容包括：
- **返回内容**：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`；
- **修复和重试**：是否 `repaired`，重试次数和原因，全部 `attempts`（每次尝试的 `usage` 和 `finish_reason`）；
- **用时**：`elapsed`，以及发出、完成的时间戳；
- **输入**：输入 token 数、`max_tokens`、messages 的 SHA-256。

## 5. 程序核对和渲染（全部跑完后执行）

```
python narr4.py <输入目录> <运行文件夹>/RAW <运行文件夹> new20c_05,new20c_09,new20c_13,new20c_06
```

它会生成：
- `NARR4_CHECKS.json`
- `CHAINS_FOR_CLAUDE/<轨迹>.md`
- `LEDGERS/<pass>/<轨迹>.json` 和 `.md`

## 6. 报告：`REPORT_NARR4.md` 和 `REPORT_NARR4.json`

开头写一句：「链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。」然后报告以下内容：

1. **JSON**：首次就有效的比例、靠修复才有效的数量、重试次数（按原因分）、截断次数、最终失败的调用。
2. **思考长度**：每次调用 `reasoning_content` 的字符数，附一张表：每条轨迹的调用次数、输入字符数、两遍的思考字符数。
3. **程序核对**：把 `NARR4_CHECKS.json` 的 `per_pass_totals` 原样列出；另附每条轨迹 `problems` 的条数，只报条数。
4. **成本**：
   - 墙钟用时，单次调用用时的中位数和最大值；
   - 输入 token、输出 token（所有尝试合计，其中思考占多少）；
   - MTP 接受率、KV 峰值；
   - 和同样本对比：v3 的 8 次调用完成 7 次，所有尝试合计输出 376,870 个 token；v3-lite 8/8 完成，224,149 个 token。
5. **GPU**：四卡是否回到空闲读数。

另外：
- 给运行文件夹写一份 `SHA256SUMS`；
- 在桌面放一个复核 ZIP，解压后核验哈希。

## 6.5 上传到私有复核仓库

全部完成、`SHA256SUMS` 写好之后再上传。

- **仓库和位置**：
  - 仓库：`slyfeness/ledgercredit-private-review`。上传前先确认它仍是私有仓库（例如 `gh repo view --json visibility`），不是私有就停下报告。
  - 新建分支 `review/chain-local-narr4-20261201`，放在 `experiments/` 下。
- **传什么**：
  - 方案文件夹 `chain-narr4-plan-20261201/`；
  - 运行文件夹 `chain-local-narr4-20261201/`：报告、`RAW/`、`CHAINS_FOR_CLAUDE/`、`LEDGERS/`、核对结果、驱动程序和测试日志。
- **不传什么**：
  - key、token、密码、`.env`、带凭据的配置；
  - 模型权重；
  - 编译缓存、`__pycache__`；
  - 单个超过 50 MB 的文件；
  - 测试分片；
  - 评估文件夹 `chain-narr4-review-20261201/`。
- **提交前检查**：扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并列出要提交的文件清单核对。有一项不过就不提交，停下报告。
- **不强推、不改历史。**
- **记录**：提交后写 `RESULT_COMMIT.json`，内容包括仓库、是否私有、分支、commit、目录、文件数。

## 7. 回执

用中文、大白话写，内容包括：
- 第 6 节第 1–5 项的要点；
- 文件路径；
- 上传的分支、commit 和链接。

不要评价链的好坏，也不要贴链的内容。
