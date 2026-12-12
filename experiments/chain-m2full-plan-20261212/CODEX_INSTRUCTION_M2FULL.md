# Codex 指令：M2 整轨迹四列思维链（用户新提示词）· NEW20C 全部 20 条 × 2 遍（Qwen3.8）

**一次性做完，中间不要停下来问。** 只有遇到第 6 节列出的情况才停下报告。最后只汇报一次，内容按第 7 节。

## 0. 做什么，为什么

用户写了一版新的 M2 Judge 提示词：**每条轨迹只调用一次**，把原题、冻结的需求表和整条真实轨迹一次性交给模型，由模型直接输出四列思维链表格，以及表格后的作答和终止记录。这一版不分窗口，也不单独抽证据。

这一轮要看的是：这版提示词在 NEW20C 全部 20 条轨迹上能不能稳定产出完整的表格，长度、耗时和 token 各是多少。质量由 Claude 和用户评，**你不评价质量，回执里也不贴链的正文。**

提示词、渲染程序、检查程序和测试都已写好并冻结，由 Claude 制作，离线测试已通过。你要做五件事：

1. 准备运行文件夹，跑离线测试；
2. 起服务，20 条轨迹各独立跑 2 遍，共 40 次调用；
3. 用冻结的 `m2full.py check` 做结构检查，并把每条链存成 md；
4. 上传 GitHub，给出链接；
5. 停服，汇报。

**不做的事：**

- 不改提示词和程序；
- 不做先行试跑，不调参，不挑结果；
- 不读参考稿；
- 不跑其他版本；
- 不训练。

## 1. 冻结文件

方案文件夹 `C:\Users\24413\.codex\chain-m2full-plan-20261212\` 只读。先按其中的 `SHA256SUMS` 核对，对不上就停下报告。

| 文件 | 说明 |
|---|---|
| `PROMPT_M2FULL_SYSTEM.md` | 用户写的提示词，原文逐字照用，作为 system 消息 |
| `m2full.py` | 渲染整条轨迹（T0 → 每次调用的 Qk / Ok / Tk → 结束），生成请求，做结构检查 |
| `test_m2full.py` | 离线测试 |
| `stage_chain.py`、`narr44.py` | 与 v4.7、v4.8 中的同名文件逐字节相同，用于解析轨迹 |
| `NEEDS_REF/` | 冻结的原题信息需求表，与 v4.4–v4.8 相同 |
| `CODEX_INSTRUCTION_M2FULL.md` | 本指令 |

**输入只读**，使用前核对 `SHA256SUMS`：

- `C:\Users\24413\.codex\chain-local-e2e-v135-r451-20261130\NEW20C_INPUTS_V12_NOGOLD\` 下的 `new20c_01` 至 `new20c_20`。

**禁止读取：**

- 所有 `chain-*-review-*` 文件夹；
- 桌面上的 `NEW20C_M2_理想思维链与账本_完整20条参考稿.md`；
- `NEW20C_M2_完整20条_JSON与逐题链.zip`，以及任何理想参考链。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。只用本地 Qwen3.8-27B 服务。
- **GPU**：
  - 先看常驻四卡作业 `207439` 是否还在运行。在，就和以前一样用它，用完停服、保留作业。
  - 不在了，就用和 207439 相同的分区、账户和四卡配置，提交**一个**新的四卡作业，时限 4 小时。服务也按 207439 的方式起。跑完停服，立刻 `scancel` 这个新作业。
  - 排队超过 60 分钟还没拿到卡，就取消排队，停下报告。
  - 无论哪种情况，**都不碰任何别的作业**，包括 MuSiQue / SAGE 相关的作业和进程。
- **不设输出上限**：
  - `max_tokens = 98304 - 输入 token 数`，与 v4.5–v4.8 相同，余量为 0；
  - 重试时也不调小；
  - 不截断、不删减输入。
- **两遍独立**：`cache_salt` 由 `m2full.py jobs` 生成，格式 `ledger-m2full-20261212-<pass>-<tid>`，40 个互不相同。每次尝试都保留。
- **仓库**：主代码仓库的 main 和 709a6b44 不碰。

## 3. 运行

### 3.1 准备

- 新建运行文件夹 `C:\Users\24413\.codex\chain-local-m2full-20261212\`，把方案文件夹整体复制进去，复制后再核一遍哈希。集群上的对应目录照 v4.8 的做法建。
- 驱动和服务脚本从 `chain-local-narr48-20261204\` 复制，**改名为 `*_m2full*` 后再改**，原文件不动。驱动只允许改以下几处：
  1. 请求来源改为 `m2full.py jobs` 生成的 `JOBS.jsonl`：共 40 条，每条有 `config="M2FULL"`、`pass`、`tid`、`job_id=tid`、`salt`、`messages`。`planned_jobs` 的断言相应改为：40 条，salt 互不相同，pass1 与 pass2 的 messages 完全相同。
  2. `cache_salt` 用每条请求自带的 `salt`。
  3. 结果保存到 `RAW_M2FULL/<pass>/<tid>.json`。
  4. **输出不是 JSON，是 markdown**，所以去掉 JSON 解析和修复。判定有效的条件是：`finish_reason == "stop"`，且 `content` 去掉空白后非空。
     - 重试：HTTP 出错、`finish_reason` 不是 `stop`、`content` 为空，都重试，最多 3 次；`reasoning_content` 为空，重试 1 次。
     - 每次尝试都保留在 `attempts` 里。
     - 最终仍无效的调用，`valid=false`，原样保存。
     - 其余字段（`usage`、`input_tokens`、`max_tokens`、耗时、`messages_sha256` 等）与 v4.8 相同，`stage` 字段写 `"full"`。
  5. 原来调用 `narr48.py merge` 的那一步，换成第 4 节的 `m2full.py check`。
- 驱动自带的离线测试（`--offline`）改成对应的 markdown 判定后一起跑，存成 `DRIVER_TESTS.log`。

### 3.2 离线测试

```
python -B test_m2full.py <输入目录> NEEDS_REF
```

必须输出 `ALL TESTS PASSED`，存成 `TESTS.log`。

### 3.3 预演和冻结

```
python -B m2full.py plan <输入目录> NEEDS_REF PLAN_M2FULL.json
python -B m2full.py jobs <输入目录> NEEDS_REF pass1,pass2 JOBS.jsonl
```

把以下内容写进 `FROZEN_M2FULL.json`：

- 方案文件、输入、驱动和服务脚本的哈希；
- `JOBS.jsonl` 和 `PLAN_M2FULL.json` 的哈希；
- 服务配置。

### 3.4 服务配置（与 v4.8 相同）

- 模型：Qwen3.8-27B，权重在 `/file_storage01/home/weiyu/lanyi/models/Qwen3.8-27B`；
- 两个 TP2 副本，上下文 98,304；
- 开思考，`temperature=0.6`，`top_p=0.95`；
- 开前缀缓存；MTP 每次 2 个 token；固定编译缓存，开 CUDA graph，捕获上限 512；
- 不开服务端 JSON 约束解码。

正式调用前只允许做一次很短的服务自检（"Reply only with OK."），结果写进 `RESIDENT_READY_M2FULL.json`。

### 3.5 调用

- 先用 `/tokenize` 量出 40 条请求的输入 token 数，写进 `DISPATCH.json`。
  - 最长的几条（new20c_03、08、16、10）输入可能在 4 万到 6 万 token，留给思考和输出的空间较少。
  - 这是预期情况，照常发，**不截断输入，不改上下文长度**。被截断的就如实记为 `finish_reason=length`。
- 40 次调用一开始全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。
- 服务端的 MTP 接受率、KV Cache 使用率写进 `SERVER_METRICS.json`；思考和正文的 token 数写进 `REASONING_TOKENS.json`，做法同 v4.8。

## 4. 结构检查

```
python -B m2full.py check <输入目录> NEEDS_REF JOBS.jsonl RAW_M2FULL OUT
```

产出：

- `OUT/M2FULL_CHECKS.json`：每次调用的计数，加上汇总。
- `OUT/CHAINS_FOR_CLAUDE/<pass>/<tid>.md`：模型输出原文，供 Claude 和用户评估。

检查只数结构，不代表质量：

- 表格行数是否等于调用次数，有没有缺行、重行、多行，顺序对不对；
- 每行引用的文档编号是否在该行对应的调用之后才首次送达（时间越界候选）；
- 每行提到的更晚 Stage（候选，可能合法）；
- 结论词出现的次数；
- 各列字数。

## 5. 上传

- 仓库：公开仓库 `slyfeness/ledgercredit-private-review`，新分支 `review/chain-local-m2full-20261212`，基于当前默认分支。不 force push。
- 路径：
  - `experiments/chain-m2full-plan-20261212/`：方案文件夹原样；
  - `experiments/chain-local-m2full-20261212/`：运行文件夹，包括 `RAW_M2FULL/`、`OUT/`、`JOBS.jsonl`、`DISPATCH.json`、各类 JSON 回执和日志、驱动与服务脚本。
- 上传前做秘密扫描：`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`，命中必须为 0。
- 不传以下内容：key、凭据、.env、权重、缓存、`__pycache__`、单个超过 50 MB 的文件、测试分片、review 文件夹、参考稿及其 zip。
- 结果写进 `RESULT_COMMIT_M2FULL.json`：仓库、分支、commit、文件数、字节数、扫描结果。

## 6. 什么时候停下报告（其余情况按本指令自行处理，不要问）

- 哈希对不上；
- 离线测试或驱动测试没通过；
- 207439 不在，新作业排队超过 60 分钟；
- 服务起不来，或自检不是 OK；
- 秘密扫描有命中；
- 需要改冻结文件才能继续。

单次调用最终无效**不算**停下的理由。如实记录，照常完成其余部分。

## 7. 最后只汇报一次，内容如下（不贴链正文，不评价质量）

1. 用了哪个 GPU 作业；如果是新作业，写作业号，以及已经 `scancel` 的确认。停服后四卡的显存读数。
2. 40 次调用中：
   - 有效多少；
   - `finish_reason=length` 的是哪些（写 tid / pass）；
   - 重试次数和原因。
3. 每条轨迹的以下数字，列一张表，两遍各一列：
   - 输入 token；
   - 思考 token；
   - 正文 token；
   - 耗时。
4. `M2FULL_CHECKS.json` 的汇总：
   - `structure_ok` 多少次；
   - 缺行、重行的是哪些；
   - 时间越界候选的总数和所在调用；
   - 结论词总次数。
5. 正式调用的总墙钟时间。
6. GitHub 分支和 commit 的完整链接，以及 `CHAINS_FOR_CLAUDE` 目录的完整链接。
