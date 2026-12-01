# Codex 指令：LEDGER v5 试点 · 按 stage 局部抽取 · 关思考与开思考对照（Qwen3.8）

**执行时机**：等 `CODEX_INSTRUCTION_MECH43B.md`（第二阶段判别）全部完成、上传、停服之后再开始。两件事共用同一组 GPU，不要同时跑。

## 0. 做什么，为什么

现在的建链是一个模型一次写完整条链：
- 每次调用平均输出约 3.9 万 token、约 25 分钟；
- 其中 78% 是思考；
- 长轨迹会撞上 49,152 的输出上限。

这次试点换一种做法，把任务拆成很多个小调用，全部并行，最后由程序组装：
1. **证据抽取**：每次返回一个调用，只看这次返回的文档；
2. **stage 整理**：每个 stage 一个调用，只看前后两段思考和已经抽出的事实；
3. **说法核查**：每条要核的说法一个调用，只看当时可见的材料；
4. **程序组装**：输出 v4.3 的字段格式，用 `narr43.py` 检查和渲染。

模型一律只写编号，不抄原文；原文由程序按编号填。

要比的是速度，以及**关掉思考模式**后质量能不能保持。为此跑三组：
- **L5-off**：关思考，2 遍；
- **L5-on**：开思考，1 遍，作对照。

质量由 Claude 判断，你不评价。

## 1. 冻结文件（先核对哈希，对不上就停下报告）

方案文件夹 `C:\Users\24413\.codex\chain-ledger5-plan-20261201\`，哈希见同目录 `SHA256SUMS`：

| 文件 | 说明 |
|---|---|
| `ledger5.py` | 生成三个阶段的请求、按编号建立事实、核对编号、组装 |
| `PROMPT_L5_EVID.md`、`PROMPT_L5_STAGE.md`、`PROMPT_L5_CLAIM.md` | 三个阶段的提示词，由 `ledger5.py` 读取 |
| `narr43.py`、`narr42.py`、`narr41.py`、`narr4.py`、`narr4s.py`、`narr3l.py`、`narr3.py`、`stage_chain.py` | 检查、渲染、解析模块 |
| `NEEDS_FROZEN/`、`NEEDS_REVIEW.md` | 冻结的信息需求 |
| `test_ledger5.py` | 离线测试 |

**输入**：`chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD/` 中的 8 个 `.md`（new20c_06、09、10、13、15、16、18、19），与该目录的 `SHA256SUMS` 一致。

**运行文件夹**：新建 `C:\Users\24413\.codex\chain-local-ledger5-20261201\`。把方案文件夹复制进去，复制后再核一遍哈希。旧文件夹一律只读。`chain-ledger5-review-20261201/` 是 Claude 的评估文件夹，不要读、不要上传。

## 2. 硬约束

- 测试分片绝不打开；外部接口一律不调用；key 不落盘。
- 只按第 7 节上传。
- GPU 只用当前的四卡作业 `207439`，跑完停服，四卡回到空闲读数。
- 不改冻结程序和提示词，请求一律由 `ledger5.py` 生成。
- 不调参，不挑结果，不放宽上限，不评价。

## 3. 服务

- 服务配置与之前完全相同：
  - Qwen3.8-27B，两个 TP2 副本，上下文 98,304；
  - 前缀缓存；MTP 2；CUDA graph 捕获上限 512；
  - 不开服务端 JSON 约束解码。
- **采样参数不变**：`temperature=0.6`，`top_p=0.95`。**三组只改思考开关。**
- **思考开关逐个请求设置**：
  - L5-off：`chat_template_kwargs: {"enable_thinking": false}`；
  - L5-on：`chat_template_kwargs: {"enable_thinking": true}`。
- 正式调用前，先各发一次很短的自检请求，结果写进 `RESIDENT_READY_LEDGER5.json`：
  - 关思考：`reasoning_content` 为空，`content` 不为空；
  - 开思考：`reasoning_content` 不为空。

  **如果当前服务无法按请求关闭思考**，停下报告，不要自行换服务参数重启。
- **输出上限**：`max_tokens = min(49152, 98304 - 输入token数 - 512)`。
- **调度**：每个阶段的调用一开始就全部发出，按输入长度从长到短排队，轮流分给两个副本，每个副本并发上限 12。
- **解析和重试**：
  1. 先修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文双引号。
  2. 修复后仍解析失败、HTTP 出错，或 `finish_reason` 不是 `stop`，就重试，最多 3 次。
  3. "`reasoning_content` 为空就重试 1 次"这一条**只适用于 L5-on**。
  4. 字段缺失、编号不对，都不算解析失败，原样保存，由程序在组装时丢弃并记录。
  5. 每次尝试都保留。
- **每次调用存一个文件**，字段同以往：`parsed`、`content`、`reasoning_content`、`usage`、`finish_reason`、`repaired`、重试原因、全部 `attempts`、`elapsed`、发出和完成的时间戳、输入 token 数、`max_tokens`、messages 的 SHA-256。

## 4. 离线测试（通过了才能调用模型）

```
python test_ledger5.py <输入目录>
```

必须输出 `ALL TESTS PASSED`，结果存成 `TESTS.log`。

## 5. 运行

按 `off/pass1` → `off/pass2` → `on/pass1` 的顺序，每一组的一遍独立跑完下面 5 步。下文 `<A>` 指 `L5/<组>/<pass>`，`<T>` 指 8 个轨迹编号（逗号分隔），`<IN>` 指输入目录，`<ND>` 指 `NEEDS_FROZEN`。

1. **证据抽取**：
   ```
   python ledger5.py evid-jobs <IN> <ND> <T> <A>/J_EVID
   ```
   对 `<A>/J_EVID/` 中的每个请求调用模型，结果用同名文件存到 `<A>/EVID/`。
2. **stage 整理**：
   ```
   python ledger5.py stage-jobs <IN> <ND> <T> <A>/EVID <A>/J_STAGE <A>/PROPS
   ```
   对 `<A>/J_STAGE/` 中的每个请求调用模型，结果存到 `<A>/STAGE/`。
3. **说法核查**：
   ```
   python ledger5.py claim-jobs <IN> <ND> <T> <A>/PROPS <A>/STAGE <A>/J_CLAIM
   ```
   对 `<A>/J_CLAIM/` 中的每个请求调用模型，结果存到 `<A>/CLAIM/`。
4. **组装**：
   ```
   python ledger5.py assemble <IN> <ND> <T> <A>/PROPS <A>/STAGE <A>/CLAIM L5/<组>/RAWLIKE <pass>
   ```
5. **检查和渲染**（该组所有遍都组装完后执行）：
   ```
   python narr43.py <IN> L5/<组>/RAWLIKE L5/<组>/OUT <T>
   ```

- `cache_salt` 写 `l5-20261201-<组>-<pass>-<阶段>-<文件名去掉.json>`，阶段为 evid、stage 或 claim。
- 某一步有调用最终失败，照常继续后面的步骤（程序会记录缺失），并在报告里列出。

## 6. 报告：`REPORT_LEDGER5.md` 和 `.json`

开头写一句：「质量由 Claude 判断；程序检查只代表出处和结构，疑点不等于错误。」然后报告：

1. **哈希和离线测试**：是否全部通过。
2. **思考开关自检**：两种开关的实际表现。
3. **速度**：按"组 × 遍"列一张表：
   - 三个阶段各自的调用数、墙钟时间、输出 token（所有尝试合计，其中思考部分多少）、最长的单次调用；
   - 三个阶段合计的墙钟时间和输出 token；
   - 截断次数、最终失败的调用。
4. **程序记录**：`RAWLIKE/narr/<pass>/<轨迹>.json` 的 `l5` 字段里各类记录的条数（只报条数）；`OUT/NARR43_CHECKS.json` 的 `per_pass_totals_normalised` 原样列出。
5. **GPU**：停服与空闲读数。

写好 `SHA256SUMS` 后按第 7 节上传。

## 7. 上传

- 仓库 `slyfeness/ledgercredit-private-review`，上传前先确认它仍是私有仓库。
- 新建分支 `review/chain-local-ledger5-20261201`，放在 `experiments/` 下。
- **传**：方案文件夹，以及运行文件夹的全部结果、报告、日志。
- **不传**：key、凭据、模型权重、缓存、单个超过 50 MB 的文件、测试分片、评估文件夹 `chain-ledger5-review-20261201/`。
- 提交前扫描疑似密钥（`sk-`、`hf_`、`ghp_`、`github_pat_`、`api_key`、`Authorization: Bearer`），并核对文件清单。有一项不过就不提交，停下报告。
- 不强推、不改历史。提交后写 `RESULT_COMMIT_LEDGER5.json`。

## 8. 回执

用中文、大白话写：报告要点、文件路径、分支、commit 和链接。不要评价，也不要贴链的内容。
