# Codex 指令：四列建链 narr v3（Qwen3.8，10 条轨迹，信息需求 1 次 + 建链 2 遍）

## 0. 做什么，为什么

这一轮只换建链方式，不判机制，也不重新生成搜索轨迹。分两段：

1. **信息需求**：每条轨迹调用一次 PROMPT_NEEDS_V1。模型只读题目，列出必须查清的信息需求，两遍建链共用这一份。
2. **建链**：每条轨迹跑两遍 PROMPT_NARR_V3。
   - 轨迹由程序重排成"思考段 → 调用 → 思考段……"；
   - 每次真实调用写一行，包括：为什么准备这样搜、搜索得到了什么、怎样理解、追的缺口，另有 facts、judgments 两项后台字段；
   - 实际查询由程序从日志填，模型不写。

链写得好不好，由 Claude 判断，你不评价。

## 1. 冻结文件（先核对哈希，对不上就停下来报告）

方案文件夹 `C:\Users\24413\.codex\chain-narr3-plan-20261130\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `PROMPT_NEEDS_V1.json` | 信息需求提示词 |
| `PROMPT_NARR_V3.json` | 四列建链提示词 |
| `stage_chain.py` | 轨迹解析，保留并行查询 |
| `narr3.py` | 请求拼装、出处与结构核对、可读链、辅助账本、返回索引 |
| `test_narr3.py` | 离线测试，不调用模型 |
| `TRIAL_OFFLINE/make_trial_fixtures.py` | 测试用的手写样例 |
| `make_prompts_v3.py`、`CHANGES_V3.md` | 留档，不要重新运行 |

另外要核对：输入 `chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD/` 里的 10 个文件，和该目录的 `SHA256SUMS` 一致。

- 新建运行文件夹 `C:\Users\24413\.codex\chain-local-narr3-20261130\`。把冻结文件（连同 `TRIAL_OFFLINE/make_trial_fixtures.py`）复制进去，复制后再核一遍哈希，驱动程序从这些副本导入。
- 所有旧文件夹一律只读。
- `chain-narr3-review-20261130/` 是 Claude 的评估文件夹，不要读。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。
- **仓库**：只往私有复核仓库 `slyfeness/ledgercredit-private-review` 上传，具体按第 6.5 节。其他仓库一律不推送，不碰主代码仓库的 main 和 709a6b44。
- **GPU**：只用常驻作业 `205054` 的四张卡，不中断其他作业。跑完停服，四卡显存回到 0 MiB。
- **不改冻结程序**：驱动程序由你新写，放在运行文件夹里。请求一律用 `narr3.needs_messages`、`narr3.narr_messages` 拼，不要自己重写。
- **不调参、不挑结果**：重试只按第 3.4 节的规则来，并记录次数。
- **不评价**：不评价链的内容，回执里不贴链的正文。

## 3. 运行

### 3.0 离线测试（通过了才能调用模型）

运行：

```
python test_narr3.py <输入目录>
```

必须输出 `ALL TESTS PASSED`，结果存成 `TESTS.log`。你给驱动程序写的测试也一并记录。

### 3.1 样本

`new20c_03, new20c_05, new20c_06, new20c_07, new20c_08, new20c_09, new20c_10, new20c_13, new20c_14, new20c_16`

调用次数：信息需求 10 次；建链 20 次（每条轨迹 pass1、pass2 各一次）。

### 3.2 服务（沿用已验证的最快配置，和 narr v2 那一轮相同）

- **模型**：Qwen3.8-27B，权重在 `/file_storage01/home/weiyu/lanyi/models/Qwen3.8-27B`。
- **服务配置**：
  - 两个 TP2 副本，上下文 98,304；
  - 开思考，`temperature=0.6`，`top_p=0.95`；
  - 开前缀缓存；MTP 投机解码，每次 2 个 token；固定编译缓存，开 CUDA graph。
  - CUDA 图捕获上限 512，和 narr v2 正式那一轮完全一样。
  - **当前常驻的如果是测速用的四 TP1、MTP=4，先停掉，再按上面的双 TP2、MTP=2 重新启动。** 测速结果：四 TP1 的 KV 缓存占满，被抢占 874 次，总用时多了 23%。
  - 服务起来后两段一直复用，不要中途重启。
- **服务和中转**：沿用上一轮的 `serve_r46.sh`、`relay_r46.py`、`client_relay_r46.py`、`service_backend.py`，复制到新运行文件夹使用。
- **不开服务端 JSON 约束解码。**
- **输出上限**：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。除此之外，不要为了提速限制思考长度或输出长度。
- **`cache_salt`**：
  - 信息需求：`ledger-needs1-20261130-<轨迹>`
  - 建链：`ledger-narr3-20261130-<pass>-<轨迹>`

### 3.3 调度：先跑 05、14，过了闸门再跑其余 8 条

**第一批：`new20c_05`、`new20c_14`。**
1. 先发这两条的信息需求。
2. 某条一旦有效（见 3.4），立刻发它的两遍建链，请求为 `narr3.narr_messages(PROMPT_NARR_V3, traj, 信息需求结果)`，其中 `traj = stage_chain.parse_traj(输入原文)`。
3. 两条都跑完后，对这两条执行第 5 节的 `narr3.py`。

**闸门：只看格式，不看质量。** 以下全部满足才继续：
- 两条的信息需求都有效；
- 4 次建链调用最终都得到有效 JSON；
- `NARR3_CHECKS.json` 里两遍的 `coverage_ok_trajs` 都等于 2，`duplicate_calls` 都等于 0；
- 程序运行没有报错。

不满足就停下：停服，报告原因和失败的调用，**不要改提示词或程序，也不要重跑**。第一批的结果写进 `GATE_NARR3.json`。

**第二批：其余 8 条**（03、06、07、08、09、10、13、16）。过闸门后，8 次信息需求一起发出，每条有效后立刻发它的两遍建链。

- 第一批的结果算正式结果，不重跑。两批的配置完全相同。
- 两个副本轮流分配，按输入长度从长到短排队，每个副本并发上限 12。
- 某条轨迹的信息需求最终失败，就不发它的建链调用，在报告里写明。

### 3.4 解析和重试（规则事先定好，两段相同）

1. 先按 R45 第 4.3 节修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. `reasoning_content` 为空，重试 1 次。
4. 除以上情况一律不重跑。每次重试都记录原因。

### 3.5 自检

正式跑之前，先发一次很短的请求（例如 `max_tokens=64`），确认服务和中转是通的，结果写进 `RESIDENT_READY_NARR3.json`。这一次不用提示词，也不计入结果。真正的格式检查由 3.3 的闸门负责。

## 4. 保存

`RAW/` 下每个文件存一次调用：

| 段 | 路径 |
|---|---|
| 信息需求 | `RAW/needs/<轨迹>.json` |
| 建链 | `RAW/narr/<pass>/<轨迹>.json` |

每个文件的内容包括：
- **返回内容**：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`；
- **修复和重试**：是否 `repaired`，重试次数和原因；
- **时间**：`elapsed`，以及发出、完成的时间戳；
- **输入**：输入 token 数、`max_tokens`、messages 的 SHA-256。

## 5. 程序核对和渲染（全部跑完后执行）

```
python narr3.py <输入目录> <运行文件夹>/RAW <运行文件夹> <10 个轨迹，用逗号隔开>
```

它会生成：
- `NARR3_CHECKS.json`
- `CHAINS_FOR_CLAUDE/<轨迹>.md`
- `LEDGERS/<pass>/<轨迹>.json` 和 `.md`
- `RETURNS_INDEX/<轨迹>.json`

## 6. 报告：`REPORT_NARR3.md` 和 `REPORT_NARR3.json`

开头写一句：「链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。」然后报告以下内容：

1. **闸门和 JSON**：闸门各项是否满足；两段分开报首次就有效的比例、靠修复才有效的数量、重试次数（按原因分）、最终失败的调用。
2. **思考长度（两段分开）**：每次调用 `reasoning_content` 的字符数，按遍给出中位数、最小值、最大值。另附一张表：每条轨迹的调用次数、输入字符数、两遍的思考字符数。
3. **程序核对**：把 `NARR3_CHECKS.json` 里 `per_pass_totals` 的全部计数原样列出，包括 `needs` 那一项。另附每条轨迹的 `problems` 条数，只报条数，不贴内容。
4. **每栏平均字数**：why、got、read，以及每行 target，按遍计算。
5. **成本（两段分开，再给合计）**：
   - 墙钟用时，单次调用用时的中位数和最大值；
   - 输入 token、输出 token（其中思考占多少）、吞吐；
   - MTP 接受率、KV 峰值占用；
   - 和 narr v2 写链段对比：18 分 23 秒，输出 380,772 个 token。
6. **GPU**：四卡是否已释放到 0 MiB。

另外：
- 给运行文件夹写一份 `SHA256SUMS`；
- 在桌面放一个复核 ZIP，解压后核验哈希。

## 6.5 上传到私有复核仓库

全部完成、`SHA256SUMS` 写好之后再上传。

- **仓库和位置**：
  - 仓库：`slyfeness/ledgercredit-private-review`。上传前先确认它仍是私有仓库，例如用 `gh repo view --json visibility`。不是私有就停下报告。
  - 新建分支 `review/chain-local-narr3-20261130`，放在目录 `experiments/` 下。
- **传什么**：
  - 方案文件夹 `chain-narr3-plan-20261130/`；
  - 运行文件夹 `chain-local-narr3-20261130/`：报告、`RAW/`、`CHAINS_FOR_CLAUDE/`、`LEDGERS/`、`RETURNS_INDEX/`、核对结果、驱动程序和测试日志。
- **不传什么**：
  - key、token、密码、`.env`、带凭据的配置；
  - 模型权重（`*.safetensors`、`*.bin`、`*.pt`、`*.gguf`）；
  - 编译缓存、`__pycache__`；
  - 单个超过 50 MB 的文件；
  - 测试分片的任何内容；
  - Claude 的评估文件夹 `chain-narr3-review-20261130/`（你不读它，也不传它）。
- **提交前做两项检查，有一项不过就不提交，停下报告**：
  - 扫描要提交的文件里有没有疑似密钥，例如 `sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`；
  - 列出要提交的文件清单，核对里面没有上面"不传"的东西。
- **不强推、不改历史。**
- **记录**：提交后写 `RESULT_COMMIT.json`，内容包括仓库、是否私有、分支、commit、目录、文件数。

## 7. 回执

用中文、大白话写，内容包括：
- 第 6 节第 1–6 项的要点；
- 文件路径；
- 上传结果：分支、commit 和 GitHub 链接。

不要评价链的好坏，也不要贴链的内容。
