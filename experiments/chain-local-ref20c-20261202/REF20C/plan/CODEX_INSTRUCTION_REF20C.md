# Codex 指令：REF20C 第一步 v2 + 第二步核对，读原始轨迹对读链（Qwen3.8，开思考）

**执行时机**：GPU 空闲时执行。

## 0. 做什么，为什么

在同样的 20 条轨迹上做两步：
1. **第一步 v2（发现）**：s1-raw 读带编号的原始轨迹，s1-chain 读参考链，各 20 次调用。
2. **合并**：程序把两边的候选按（类型，行）合并去重。
3. **第二步（核对）**：同一批合并后的候选，s2-raw 在原始轨迹上核对一次，s2-chain 在参考链上核对一次。每次最多 10 个候选，调用数由合并结果决定。

全部开思考。计分和分析由 Claude 做，你不评价，也不按类型统计对错。

## 1. 冻结文件和输入（先核对哈希，对不上就停下报告）

方案文件夹 `C:\Users\24413\.codex\chain-ref20c-plan-20261202\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `REF20_CHAINS.md` | 20 条人工参考链（与 REF20 相同） |
| `ref20.py` | 渲染参考链（与 REF20 相同） |
| `ref20c.py` | 带编号的原始轨迹、两步请求、汇总、合并 |
| `PROMPT_C_S1_RAW.md`、`PROMPT_C_S1_CHAIN.md`、`PROMPT_C_S2_RAW.md`、`PROMPT_C_S2_CHAIN.md` | 四份提示词 |
| `NEEDS_FROZEN/` | 冻结的信息需求 |
| `ref20b.py`、`stage_chain.py`、`ledger5.py`、`narr3.py`、`narr42.py`、`narr41.py`、`narr43.py`、`narr4.py`、`narr4s.py`、`narr3l.py`、`PROMPT_B_*.md` | 依赖模块和上一轮的文件（只作依赖，不调用模型） |
| `test_ref20c.py` | 离线测试 |

输入目录 `C:\Users\24413\.codex\chain-local-e2e-v135-r451-20261130\NEW20C_INPUTS_V12_NOGOLD\` 中的 new20c_01 至 new20c_20，和该目录的 `SHA256SUMS` 一致。

**运行文件夹**：新建 `C:\Users\24413\.codex\chain-local-ref20c-20261202\`，把方案文件夹复制到 `REF20C/plan/`，复制后再核一遍哈希。
- 旧文件夹一律只读。
- 所有 `chain-ref20*-review-*` 文件夹是 Claude 的评估文件夹，不要读、不要上传。

## 2. 硬约束

- 测试分片绝不打开；外部接口一律不调用；key 不落盘。
- 只按第 8 节上传。
- GPU 只用四卡作业 `207439`，跑完停服，四卡回到空闲读数。
- 不改冻结程序、提示词和链；请求一律由 `ref20c.py` 生成。
- 不调参、不挑结果、不放宽上限、不评价。

## 3. 服务

和以往正式各轮相同：
- Qwen3.8-27B，两个 TP2 副本，上下文 98,304；
- **开思考**（全部请求 `meta.enable_thinking` 为 true），`temperature=0.6`，`top_p=0.95`；
- 前缀缓存；MTP 2；CUDA graph 捕获上限 512；不开服务端 JSON 约束解码。

**输出上限**：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。原始轨迹输入较长（最长约 19 万字符），照公式算，不另外放宽。如果某个请求超出上下文无法发送，记录下来，不截断输入，停下报告。

**调度**：每个阶段的请求一开始全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。自检请求写进 `RESIDENT_READY_REF20C.json`，确认 `reasoning_content` 非空。

**解析和重试**：
1. 先修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. `reasoning_content` 为空，重试 1 次。
4. 字段缺失不算解析失败，原样保存。
5. 每次尝试都保留。

**每次调用存一个文件**，字段同以往：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`、`repaired`、重试原因、全部 `attempts`、`elapsed`、时间戳、输入 token 数、`max_tokens`、messages 的 SHA-256。**结果文件名与请求文件名相同**。

## 4. 离线测试（通过了才能调用模型）

```
python REF20C/plan/test_ref20c.py <输入目录>
```

必须输出 `ALL TESTS PASSED`，结果存成 `REF20C/TESTS.log`。

## 5. 渲染

20 条轨迹是 `new20c_01,new20c_02,...,new20c_20`（逗号分隔，下同记作 `<20条>`）。

```
python REF20C/plan/ref20c.py render-raw-ids <输入目录> REF20C/plan/NEEDS_FROZEN <20条> REF20C/CHAINS_RAWID
python REF20C/plan/ref20.py render REF20C/plan/REF20_CHAINS.md <输入目录> REF20C/plan/NEEDS_FROZEN REF20C/CHAINS_ORIG
```

## 6. 运行（三个阶段依次进行，前一阶段全部完成再进行下一阶段）

**阶段一：第一步 v2**
```
python REF20C/plan/ref20c.py s1-jobs REF20C/CHAINS_RAWID REF20C/CHAINS_ORIG <20条> REF20C/S1_JOBS
```
应有 40 个请求。调用模型，结果存到 `REF20C/S1_RESULTS/`，`cache_salt` 写 `ref20c-20261202-<文件名去掉.json>`。然后：
```
python REF20C/plan/ref20c.py s1-collect REF20C/S1_JOBS REF20C/S1_RESULTS <输入目录> REF20C/plan/NEEDS_FROZEN REF20C/S1_PREDICTIONS.json
```

**阶段二：合并**
```
python REF20C/plan/ref20c.py union REF20C/S1_PREDICTIONS.json REF20C/UNION.json
```

**阶段三：第二步核对**
```
python REF20C/plan/ref20c.py s2-jobs REF20C/UNION.json REF20C/CHAINS_RAWID REF20C/CHAINS_ORIG REF20C/S2_JOBS
```
调用模型，结果存到 `REF20C/S2_RESULTS/`，`cache_salt` 同上规则。然后：
```
python REF20C/plan/ref20c.py s2-collect REF20C/S2_JOBS REF20C/S2_RESULTS <输入目录> REF20C/plan/NEEDS_FROZEN REF20C/UNION.json REF20C/S2_PREDICTIONS.json
```

## 7. 报告：`REF20C/REPORT_REF20C.md` 和 `.json`

开头写一句：「判别质量由 Claude 计分和判断；程序记录只说明流程，不代表判得对不对。」然后报告：

1. **哈希和离线测试**：是否全部通过。
2. **调用**（s1-raw、s1-chain、s2-raw、s2-chain 分开报）：调用数、首次有效率、修复、重试（按原因分）、截断、最终失败；墙钟时间、输入 token、输出 token（其中思考多少）、单次最长用时。
3. **流程记录**：第一步每个 `<轨迹>__<组>` 的候选数和 log 条数；合并后每条轨迹的候选数；第二步每个 `<轨迹>__<组>` 的事件数和 log 条数。只报数，不贴内容，不按类型、判定或参考答案统计。
4. **GPU**：停服与空闲读数。

## 8. 上传

- 仓库 `slyfeness/ledgercredit-private-review`，上传前先确认它仍是私有仓库。
- 新建分支 `review/chain-local-ref20c-20261202`，放在 `experiments/` 下。
- **传**：运行文件夹全部内容，包括 plan 副本、两类输入、两阶段请求和结果、PREDICTIONS、UNION、报告、日志。
- **不传**：key、凭据、模型权重、缓存、单个超过 50 MB 的文件、测试分片、评估文件夹。
- 提交前扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并核对文件清单。有一项不过就不提交，停下报告。
- 不强推、不改历史。提交后写 `RESULT_COMMIT_REF20C.json`。

## 9. 回执

用中文、大白话写：报告要点、文件路径、分支、commit 和链接。不要评价，也不要贴候选或判定内容。
