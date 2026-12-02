# Codex 指令：REF20D 按机制配判别材料核对 vs 读整条原始轨迹核对（Qwen3.8，开思考）

**执行时机**：GPU 空闲时执行。

## 0. 做什么，为什么

在同样的 20 条轨迹上：
1. **第一步**：读原始轨迹（不带编号）找候选，用上一轮 REF20B 效果最好的提示词，20 次调用。
2. **合并**：程序按（类型，行）去重。
3. **两种核对，同一批候选**：
   - **full**：整条原始轨迹 + 候选清单，直接核对；
   - **packet**：先"指认"（Judge 读原始轨迹，为每个候选指出要看的句子编号），程序检查编号并组装"判别材料"，再"核对"（Judge 只看判别材料）。

全部开思考。每次最多 10 个候选，调用数由合并结果决定。计分和分析由 Claude 做，你不评价，也不按类型统计对错。

## 1. 冻结文件和输入（先核对哈希，对不上就停下报告）

方案文件夹 `C:\Users\24413\.codex\chain-ref20d-plan-20261202\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `ref20d.py` | 第一步请求、两种核对的请求、组装判别材料、汇总 |
| `ref20c.py`、`ref20.py`、`ref20b.py` | 带编号的原始轨迹、不带编号的原始轨迹、第一步汇总、合并、判定规则 |
| `PROMPT_B_RAW.md`、`PROMPT_C_S2_RAW.md`、`PROMPT_D_POINT.md`、`PROMPT_D_VERIFY.md` | 四份提示词（第一步、full 核对、指认、packet 核对） |
| `PROMPT_C_S1_RAW.md` | 上一轮的文件，这一轮不用 |
| `NEEDS_FROZEN/` | 冻结的信息需求 |
| `stage_chain.py`、`ledger5.py`、`narr3.py`、`narr42.py`、`narr41.py`、`narr43.py`、`narr4.py`、`narr4s.py`、`narr3l.py` | 依赖模块 |
| `test_ref20d.py` | 离线测试 |

输入目录 `C:\Users\24413\.codex\chain-local-e2e-v135-r451-20261130\NEW20C_INPUTS_V12_NOGOLD\` 中的 new20c_01 至 new20c_20，和该目录的 `SHA256SUMS` 一致。

**运行文件夹**：新建 `C:\Users\24413\.codex\chain-local-ref20d-20261202\`，把方案文件夹复制到 `REF20D/plan/`，复制后再核一遍哈希。
- 旧文件夹一律只读。
- 所有 `chain-ref20*-review-*` 文件夹是 Claude 的评估文件夹，不要读、不要上传。

## 2. 硬约束

- 测试分片绝不打开；外部接口一律不调用；key 不落盘。
- 只按第 8 节上传。
- GPU 只用四卡作业 `207439`，跑完停服，四卡回到空闲读数。
- 不改冻结程序、提示词；请求一律由 `ref20d.py` 生成。
- 不调参、不挑结果、不放宽上限、不评价。

## 3. 服务

和以往正式各轮相同：
- Qwen3.8-27B，两个 TP2 副本，上下文 98,304；
- **开思考**（全部请求 `meta.enable_thinking` 为 true），`temperature=0.6`，`top_p=0.95`；
- 前缀缓存；MTP 2；CUDA graph 捕获上限 512；不开服务端 JSON 约束解码。

**输出上限**：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。原始轨迹输入较长（最长约 19 万字符），照公式算，不另外放宽。如果某个请求超出上下文无法发送，记录下来，不截断输入，停下报告。

**调度**：每个阶段的请求一开始全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。自检请求写进 `RESIDENT_READY_REF20D.json`，确认 `reasoning_content` 非空。

**解析和重试**：
1. 先修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
3. `reasoning_content` 为空，重试 1 次。
4. 字段缺失不算解析失败，原样保存。
5. 每次尝试都保留。

**每次调用存一个文件**，字段同以往：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`、`repaired`、重试原因、全部 `attempts`、`elapsed`、时间戳、输入 token 数、`max_tokens`、messages 的 SHA-256。**结果文件名与请求文件名相同**。`cache_salt` 一律写 `ref20d-20261202-<文件名去掉.json>`。

## 4. 离线测试（通过了才能调用模型）

```
python REF20D/plan/test_ref20d.py <输入目录>
```

必须输出 `ALL TESTS PASSED`，结果存成 `REF20D/TESTS.log`。

## 5. 渲染

`<20条>` 指 `new20c_01,new20c_02,...,new20c_20`（逗号分隔）。

```
python REF20D/plan/ref20b.py render-raw <输入目录> REF20D/plan/NEEDS_FROZEN <20条> REF20D/CHAINS_RAW
python REF20D/plan/ref20c.py render-raw-ids <输入目录> REF20D/plan/NEEDS_FROZEN <20条> REF20D/CHAINS_RAWID
```

`CHAINS_RAW`（不带编号）只用于第一步；`CHAINS_RAWID`（带编号）用于第二步的两种核对和指认。

## 6. 运行（按阶段进行，前一阶段全部完成再进行下一阶段）

**阶段一：第一步**
```
python REF20D/plan/ref20d.py s1-jobs REF20D/CHAINS_RAW <20条> REF20D/S1_JOBS
```
20 个请求，结果存到 `REF20D/S1_RESULTS/`。然后：
```
python REF20D/plan/ref20c.py s1-collect REF20D/S1_JOBS REF20D/S1_RESULTS <输入目录> REF20D/plan/NEEDS_FROZEN REF20D/S1_PREDICTIONS.json
python REF20D/plan/ref20c.py union REF20D/S1_PREDICTIONS.json REF20D/UNION.json
```

**阶段二：full 核对和 packet 指认（这两组互不依赖，可以同批发出）**
```
python REF20D/plan/ref20d.py full-jobs REF20D/UNION.json REF20D/CHAINS_RAWID REF20D/FULL_JOBS
python REF20D/plan/ref20d.py point-jobs REF20D/UNION.json REF20D/CHAINS_RAWID REF20D/POINT_JOBS
```
结果分别存到 `REF20D/FULL_RESULTS/` 和 `REF20D/POINT_RESULTS/`。

**阶段三：组装判别材料并核对**
```
python REF20D/plan/ref20d.py packets REF20D/UNION.json REF20D/POINT_JOBS REF20D/POINT_RESULTS <输入目录> REF20D/plan/NEEDS_FROZEN REF20D/PACKETS
python REF20D/plan/ref20d.py packet-jobs REF20D/UNION.json REF20D/PACKETS REF20D/PACKET_JOBS
```
结果存到 `REF20D/PACKET_RESULTS/`。

**阶段四：汇总**
```
python REF20D/plan/ref20d.py collect REF20D/FULL_JOBS REF20D/FULL_RESULTS <输入目录> REF20D/plan/NEEDS_FROZEN REF20D/UNION.json - REF20D/S2_FULL.json
python REF20D/plan/ref20d.py collect REF20D/PACKET_JOBS REF20D/PACKET_RESULTS <输入目录> REF20D/plan/NEEDS_FROZEN REF20D/UNION.json REF20D/PACKETS REF20D/S2_PACKET.json
```
最后把 `S2_FULL.json` 和 `S2_PACKET.json` 按键合并成 `REF20D/S2_PREDICTIONS.json`，不改任何内容。

## 7. 报告：`REF20D/REPORT_REF20D.md` 和 `.json`

开头写一句：「判别质量由 Claude 计分和判断；程序记录只说明流程，不代表判得对不对。」然后报告：

1. **哈希和离线测试**：是否全部通过。
2. **调用**（第一步、full 核对、packet 指认、packet 核对分开报）：调用数、首次有效率、修复、重试（按原因分）、截断、最终失败；墙钟时间、输入 token、输出 token（其中思考多少）、单次最长用时。
3. **流程记录**：第一步每条轨迹的候选数和 log 条数；合并后每条轨迹的候选数；`PACKETS/PACKETS_SUMMARY.json` 里有程序检查问题的材料数、指认缺失数、改了行的数（只报数）；第二步每个 `<轨迹>__<组>` 的事件数和 log 条数。不贴内容，不按类型、判定或参考答案统计。
4. **GPU**：停服与空闲读数。

## 8. 上传

- 仓库 `slyfeness/ledgercredit-private-review`，上传前先确认它仍是私有仓库。
- 新建分支 `review/chain-local-ref20d-20261202`，放在 `experiments/` 下。
- **传**：运行文件夹全部内容，包括 plan 副本、带编号的原始轨迹、各阶段请求和结果、判别材料、PREDICTIONS、UNION、报告、日志。
- **不传**：key、凭据、模型权重、缓存、单个超过 50 MB 的文件、测试分片、评估文件夹。
- 提交前扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并核对文件清单。有一项不过就不提交，停下报告。
- 不强推、不改历史。提交后写 `RESULT_COMMIT_REF20D.json`。

## 9. 回执

用中文、大白话写：报告要点、文件路径、分支、commit 和链接。不要评价，也不要贴候选、材料或判定内容。
