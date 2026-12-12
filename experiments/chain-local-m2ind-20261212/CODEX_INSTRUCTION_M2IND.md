# Codex 指令：M2 独立片段四列思维链（用户新提示词 "M2 Judge Prompt（独立片段提取版）"）· NEW20C 全部 20 条 × 2 遍（Qwen3.8）

**一次性做完，中间不要停下来问。** 只有遇到第 6 节列出的情况才停下报告。最后只汇报一次，内容按第 7 节。

## 0. 做什么，为什么

用户取消了 M2COL（逐列＋读账本），换成这版"独立片段提取"提示词。**M2COL 集群上的 `RAW_M2COL` 原地留着，不用、不传、不删。**

这一版：

- 每个 Stage 的每一列单独调用一次 Judge，每次只给原题、冻结的需求表，以及这一列要读的那段原始片段：
  - 第一列：调用前的思考；
  - 第二列：实际查询；
  - 第三列：本次返回；
  - 第四列：返回后的思考。
- **不给账本，不给其他列的结果，也不给未来的轨迹，所以所有调用互不依赖，可以一次全部发出。**
- 账本在全部调用完成后，由程序用第三列、第四列的输出拼出来。

每遍 687 次 Judge 调用，两遍共 1374 次。请求全部由 `m2ind.py jobs` 预先生成并冻结在 `JOBS.jsonl` 里。

质量由 Claude 和用户评，**你不评价质量，回执里也不贴链的正文。**

要做的事：

1. 准备运行文件夹，跑离线测试；
2. 在常驻作业上起服务，跑完 1374 次调用；
3. 用冻结的 `m2ind.py check` 拼出每条链和账本，做结构检查；
4. 上传 GitHub，给出链接；
5. 停服，汇报。

**不做的事：**

- 不改提示词和程序（第 3.1 节允许的改名除外）；
- 不做先行试跑，不调参，不挑结果；
- 不读参考稿；
- 不跑其他版本；
- 不训练。

## 1. 冻结文件

方案文件夹 `C:\Users\24413\.codex\chain-m2ind-plan-20261212\` 只读。先按其中的 `SHA256SUMS` 核对，对不上就停下报告。

| 文件 | 说明 |
|---|---|
| `PROMPT_M2IND_USER.md` | 用户写的提示词原文。程序按标题切成第 0–5 节：每次调用的 system＝第 0 节＋该列那一节，逐字照用；第 5 节（时间归属与账本约定）由程序执行，不发给 Judge |
| `m2ind.py` | 生成请求、拼链和账本、结构检查 |
| `run_m2ind.py` | 集群驱动（调用你复制改名后的请求层） |
| `test_m2ind.py` | 离线测试 |
| `stage_chain.py`、`narr44.py` | 与 M2FULL 中的同名文件逐字节相同，用于解析轨迹 |
| `NEEDS_REF/` | 冻结的原题信息需求表，与 M2FULL 相同 |
| `CODEX_INSTRUCTION_M2IND.md` | 本指令 |

**输入只读**，使用前核对 `SHA256SUMS` 里 `INPUT/` 开头的行：`C:\Users\24413\.codex\chain-local-e2e-v135-r451-20261130\NEW20C_INPUTS_V12_NOGOLD\` 下的 `new20c_01` 至 `new20c_20`。

**禁止读取：**

- 所有 `chain-*-review-*` 文件夹；
- 桌面上的 `NEW20C_M2_理想思维链与账本_完整20条参考稿.md`；
- `NEW20C_M2_完整20条_JSON与逐题链.zip`，以及任何理想参考链。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。只用本地 Qwen3.8-27B 服务。
- **GPU：只用常驻四卡作业 `214928`**，和 M2FULL、M2COL 一样以作业步的方式起服务。
  - 跑完只停服务和本次的作业步，**绝不 `scancel 214928`**。
  - **不提交任何新作业。** 214928 不在了，就停下报告。
  - 不碰任何别的作业，包括 MuSiQue / SAGE 相关的作业和进程。
  - 开跑前用 `squeue -j 214928 -o %L` 记下剩余时间。
- **不设输出上限**：`max_tokens = 98304 - 输入 token 数`，请求层已经这样做。重试时也不调小；不截断、不删减输入。
- **两遍独立**：`cache_salt` 写在 `JOBS.jsonl` 每条请求里，格式 `ledger-m2ind-20261212-<pass>-<tid>-S<kk>-c<列>`，1384 条互不相同。每次尝试都保留。
- **仓库**：主代码仓库的 main 和 709a6b44 不碰。

## 3. 运行

### 3.1 准备

- 新建运行文件夹 `C:\Users\24413\.codex\chain-local-m2ind-20261212\`，把方案文件夹整体复制进去，复制后再核一遍哈希。输入复制到运行文件夹的 `inputs/`。集群上的对应目录照 M2FULL 的做法建。
- 从 `C:\Users\24413\.codex\chain-local-m2full-20261212\` 复制请求层和服务脚本，改名后再改，原文件不动：
  - `request_m2full.py` → `request_m2ind.py`
  - `service_backend_m2full.py` → `service_backend_m2ind.py`
  - `serve_m2full.sh` → `serve_m2ind.sh`
  - `batch_m2full.sh` → `batch_m2ind.sh`
  - `smoke_m2full.py` → `smoke_m2ind.py`
  - 以及 `serve` / `batch` 脚本在集群上调用的**其他所有辅助文件**。
  - M2COL 第一次起服务失败，就是因为集群上缺了 `smoke_m2col.py`。这次上传前请逐个核对：脚本引用到的每个文件，集群上都在。
- **只允许改这些地方：**
  1. 文件里的 `m2full` / `M2FULL` 名称和路径改成 `m2ind` / `M2IND`，包括：
     - `RAW_M2FULL` → `RAW_M2IND`；
     - `RESIDENT_READY_M2FULL.json` → `RESIDENT_READY_M2IND.json`；
     - 停止文件、服务日志名等。
  2. `request_m2ind.py` 结果里的 `stage='full'` 改成 `stage='c%d' % job.spec['column']`。
  3. `batch_m2ind.sh` 里调用驱动的那一行改成 `python -B run_m2ind.py`；渲染和检查改由第 4 节单独做。
  - 服务配置、重试规则、`max_tokens` 计算、`messages_sha256` 的算法都不改，`m2ind.py check` 要靠它核对请求。
- `run_m2ind.py` 不改。它做的事：
  - 读 `JOBS.jsonl`，按输入从长到短排序，轮流分给两个副本，每个副本并发上限 16；
  - 每次调用用 `generate(relay, replica, Job(spec, None), ROOT)`；
  - 结果存在 `RAW_M2IND/<pass>/<tid>/S<kk>_c<列>.json`。
- **会续跑：** `RAW_M2IND` 里已有结果的请求不再重发。中途断了，重新运行同一条命令即可。不要手动删 RAW 文件。

### 3.2 离线测试

在运行文件夹里依次运行：

```
python -B test_m2ind.py inputs NEEDS_REF
python -B m2ind.py jobs inputs NEEDS_REF pass1,pass2 JOBS.jsonl
python -B run_m2ind.py --offline
```

- 第一条必须输出 `ALL TESTS PASSED`，存成 `TESTS.log`。
- 第二条必须输出 `1384 specs, 1374 judge calls`。
- 第三条必须输出 `ALL DRIVER TESTS PASSED`，存成 `DRIVER_TESTS.log`。
- **日志用 Python 按 UTF-8 写**，不要用 PowerShell 重定向。

### 3.3 预演和冻结

```
python -B m2ind.py plan inputs NEEDS_REF PLAN_M2IND.json
```

确认 `judge_calls_per_pass == 687`。然后写 `FROZEN_M2IND.json`，格式和 M2FULL 的 `FROZEN_M2FULL.json` 一样。

`files` 里写运行文件夹内下列文件的哈希。键＝相对运行文件夹的文件名，因为驱动的 `verify()` 用 `ROOT/name` 核对：

- 方案文件；
- `inputs/` 下的 20 个输入；
- `NEEDS_REF/` 下的 20 个需求表；
- 请求层和服务脚本，包括所有辅助文件；
- `JOBS.jsonl`；
- `PLAN_M2IND.json`。

另外写进服务配置。

### 3.4 服务配置（与 M2FULL 相同）

- 模型：Qwen3.8-27B，权重在 `/file_storage01/home/weiyu/lanyi/models/Qwen3.8-27B`；
- 两个 TP2 副本，上下文 98,304；
- 开思考，`temperature=0.6`，`top_p=0.95`；
- 开前缀缓存；MTP 每次 2 个 token；固定编译缓存，开 CUDA graph，捕获上限 512；
- 不开服务端 JSON 约束解码。

驱动开头只做一次很短的服务自检（"Reply only with OK."），结果写进 `RESIDENT_READY_M2IND.json`。

### 3.5 调用

- 运行 `python -B run_m2ind.py`。它把 1374 次调用一次全部排上队，每完成 50 次打印一行进度，写进 `RUN.log`。
- 服务端指标、思考和正文的 token 数，由驱动分别写进 `SERVER_METRICS.json`、`REASONING_TOKENS.json`。完成后写 `RUN_DONE.json`。
- 单次调用最终无效，**不算**停下的理由：链里这一列标"无有效输出"，账本不追加。

## 4. 拼链和结构检查（不调模型）

```
python -B m2ind.py check inputs NEEDS_REF JOBS.jsonl RAW_M2IND OUT
```

产出：

- `OUT/CHAINS_FOR_CLAUDE/<pass>/<tid>.md`：每个 Stage 四列的 Judge 原文。第二列前面附程序保留的原始查询，结尾附程序拼出的证据与认知账本。供 Claude 和用户评估。
- `OUT/LEDGERS/<pass>/<tid>.json`：账本。
- `OUT/M2IND_CHECKS.json`：结构计数，不代表质量。

## 5. 上传

- 仓库：公开仓库 `slyfeness/ledgercredit-private-review`，新分支 `review/chain-local-m2ind-20261212`，基于当前默认分支。不 force push。
- 路径：
  - `experiments/chain-m2ind-plan-20261212/`：方案文件夹原样；
  - `experiments/chain-local-m2ind-20261212/`：运行文件夹，包括：
    - `RAW_M2IND/`，约 1374 个文件；
    - `OUT/`；
    - `JOBS.jsonl`、`PLAN_M2IND.json`、`FROZEN_M2IND.json`；
    - 各类 JSON 回执和日志；
    - 请求层与服务脚本。
  - `inputs/` 不必重复上传，与 M2FULL 分支里的相同。
- 上传前做秘密扫描：`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`，命中必须为 0。
- 不传以下内容：
  - key、凭据、.env；
  - 权重、缓存、`__pycache__`；
  - 单个超过 50 MB 的文件（`JOBS.jsonl` 若超过 50 MB，就不传，在回执里写明它的大小和哈希）；
  - 测试分片、review 文件夹、参考稿及其 zip；
  - M2COL 的任何产物。
- 上传后核对远端的文件数和哈希。结果写进 `RESULT_COMMIT_M2IND.json`：仓库、分支、commit、文件数、字节数、扫描结果。

## 6. 什么时候停下报告（其余情况按本指令自行处理，不要问）

- 哈希对不上；
- 离线测试或驱动测试没通过，或者 `jobs` 的数目不对；
- 214928 不在了，或者在跑完之前就结束了；
- 服务起不来，或者自检不是 OK；
- 秘密扫描有命中；
- 需要改冻结文件，或第 3.1 节允许范围以外的地方，才能继续。

## 7. 最后只汇报一次，内容如下（不贴链正文，不评价质量）

1. GPU：
   - 用的哪个作业，开跑前的剩余时间；
   - 停服后四卡的显存读数；
   - 确认没有 `scancel 214928`，也没有提交新作业。
2. 1374 次调用：
   - 有效多少次；
   - `finish_reason=length` 的是哪些；
   - 重试的次数和原因。
3. 每条轨迹一行，两遍各一列，写：
   - Judge 调用数；
   - 单次调用输入 token 的最大值；
   - 思考 token 总数；
   - 正文 token 总数。
4. `M2IND_CHECKS.json` 的 `summary`，原样贴出。
5. 正式调用的总墙钟时间。
6. 完整链接：GitHub 分支、commit、`OUT/CHAINS_FOR_CLAUDE` 目录。
