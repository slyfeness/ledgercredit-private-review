# Codex 指令：参考链上的机制候选发现（第一阶段，Qwen3.8）

**执行时机**：GPU 空闲时执行。

## 0. 做什么，为什么

用 20 条人工整理的高质量参考链，测试 Judge 能不能找到机制**可能**存在的位置。

- 两组提示词：`read`（阅读式，主组）和 `scan`（逐类扫描，对照组）。链完全相同，只换提示词。
- 每组每条链在两种模式下各调用 1 次：开思考（think）和不开思考（nothink）。2 组 × 2 种模式 × 20 条，共 80 次。只跑这一次，没有第二遍。
- Judge 只列候选：机制类型、涉及需求、可疑位置、需要对照的位置、怀疑理由。
- 不要求最终结论，不做原文补查，没有第二步。
- 计分和分析由 Claude 做。你不评价，也不按类型统计对错。

## 1. 冻结文件和输入（先核对哈希，对不上就停下报告）

方案文件夹 `C:\Users\24413\.codex\chain-ref20-plan-20261202\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `REF20_CHAINS.md` | 20 条人工参考链 |
| `ref20.py` | 对齐、程序填写、渲染、生成请求、汇总 |
| `PROMPT_REF20_READ.md`、`PROMPT_REF20_SCAN.md` | 两组发现提示词 |
| `NEEDS_FROZEN/` | 冻结的信息需求 |
| `stage_chain.py`、`narr3.py`、`narr42.py`、`narr41.py`、`narr4.py`、`narr4s.py`、`narr3l.py` | 依赖模块 |
| `test_ref20.py` | 离线测试 |

输入目录 `C:\Users\24413\.codex\chain-local-e2e-v135-r451-20261130\NEW20C_INPUTS_V12_NOGOLD\` 中的 new20c_01 至 new20c_20，和该目录的 `SHA256SUMS` 一致。

**运行文件夹**：新建 `C:\Users\24413\.codex\chain-local-ref20-20261202\`，把方案文件夹复制到 `REF20/plan/`，复制后再核一遍哈希。
- 旧文件夹一律只读。
- `chain-ref20-review-20261202/` 是 Claude 的评估文件夹，不要读、不要上传。

## 2. 硬约束

- 测试分片绝不打开；外部接口一律不调用；key 不落盘。
- 只按第 8 节上传。
- GPU 只用四卡作业 `207439`，跑完停服，四卡回到空闲读数。
- 不改冻结程序、提示词和链；请求一律由 `ref20.py` 生成。
- 不调参、不挑结果、不放宽上限、不评价。

## 3. 服务

和以往正式各轮完全相同：
- Qwen3.8-27B，两个 TP2 副本，上下文 98,304；
- 思考开关**逐请求**设置：请求文件 `meta.enable_thinking` 为 true 的开思考，为 false 的关思考（`chat_template_kwargs.enable_thinking`）。服务本身不重启、不改配置；
- `temperature=0.6`，`top_p=0.95`，两种模式相同；
- 前缀缓存；MTP 2；CUDA graph 捕获上限 512；不开服务端 JSON 约束解码。

**输出上限**：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。

**调度**：80 个请求一开始全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。自检请求写进 `RESIDENT_READY_REF20.json`：开、关思考各发一条，确认开思考时 `reasoning_content` 非空、关思考时为空。

**解析和重试**：
1. 先修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. 开思考的请求 `reasoning_content` 为空，重试 1 次；关思考的请求不适用这一条。
4. 字段缺失不算解析失败，原样保存。
5. 每次尝试都保留。

**每次调用存一个文件**，字段同以往：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`、`repaired`、重试原因、全部 `attempts`、`elapsed`、时间戳、输入 token 数、`max_tokens`、messages 的 SHA-256。**结果文件名与请求文件名相同**。

## 4. 离线测试（通过了才能调用模型）

```
python REF20/plan/test_ref20.py <输入目录>
```

必须输出 `ALL TESTS PASSED`，结果存成 `REF20/TESTS.log`。

## 5. 渲染和生成请求

```
python REF20/plan/ref20.py render REF20/plan/REF20_CHAINS.md <输入目录> REF20/plan/NEEDS_FROZEN REF20/CHAINS
python REF20/plan/ref20.py jobs REF20/CHAINS new20c_01,new20c_02,new20c_03,new20c_04,new20c_05,new20c_06,new20c_07,new20c_08,new20c_09,new20c_10,new20c_11,new20c_12,new20c_13,new20c_14,new20c_15,new20c_16,new20c_17,new20c_18,new20c_19,new20c_20 read,scan think,nothink REF20/JOBS
```

`REF20/CHAINS/` 里的 20 个 md 就是 Judge 看到的链，保留并上传。`REF20/JOBS/` 应有 80 个请求文件，文件名为 `<轨迹>__<组>__<模式>.json`。

## 6. 运行和汇总

1. 对 `REF20/JOBS/` 的每个请求调用模型，结果存到 `REF20/RESULTS/`，文件名相同。`cache_salt` 写 `ref20-20261202-<文件名去掉.json>`，两组、两种模式因此都不共享缓存。
2. 汇总：
   ```
   python REF20/plan/ref20.py collect REF20/JOBS REF20/RESULTS REF20/PREDICTIONS_REF20.json
   ```

## 7. 报告：`REF20/REPORT_REF20.md` 和 `.json`

开头写一句：「候选发现的质量由 Claude 计分和判断；程序记录只说明流程，不代表找得对不对。」然后报告：

1. **哈希和离线测试**：是否全部通过。
2. **调用**（开思考、关思考分开报）：调用数、首次有效率、修复、重试（按原因分）、截断、最终失败；墙钟时间、输出 token（其中思考多少）、单次最长用时。
3. **流程记录**：每个 `<轨迹>__<组>__<模式>` 的候选数，以及 `log` 条数。只报数，不贴候选内容，不按类型或参考答案统计。
4. **GPU**：停服与空闲读数。

## 8. 上传

- 仓库 `slyfeness/ledgercredit-private-review`，上传前先确认它仍是私有仓库。
- 新建分支 `review/chain-local-ref20-20261202`，放在 `experiments/` 下。
- **传**：运行文件夹全部内容，包括 plan 副本、渲染出的链、请求、结果、PREDICTIONS、报告、日志。
- **不传**：key、凭据、模型权重、缓存、单个超过 50 MB 的文件、测试分片、评估文件夹 `chain-ref20-review-20261202/`。
- 提交前扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并核对文件清单。有一项不过就不提交，停下报告。
- 不强推、不改历史。提交后写 `RESULT_COMMIT_REF20.json`。

## 9. 回执

用中文、大白话写：报告要点、文件路径、分支、commit 和链接。不要评价，也不要贴候选内容。
