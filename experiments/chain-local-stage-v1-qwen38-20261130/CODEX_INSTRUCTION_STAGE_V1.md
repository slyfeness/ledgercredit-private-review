# Codex 指令：按 stage 建链 v1（10 条试跑）

## 0. 做什么，为什么

之前的做法是让 27B 一次读完整条轨迹、写出整条链。它一次调用能用的思考长度基本固定，轨迹一长，每一步只来得及挑一句话核对，决定成败的误读、凭记忆的排除常常漏掉。

这一轮改成按 stage 来，每次只读一个 stage：
1. 每条轨迹先调用一次，把题目拆成几个**信息缺口**（G1、G2……，要回答题目必须查清的几件事），不给标准答案。
2. 然后按 stage 依次调用，每次只给 27B 一个 stage 的材料：本步的查询、返回文档和调用后思考，加上**程序记的账本**（哪些缺口已经被哪篇文档证实、agent 对各缺口的认定、未决冲突）和前几步的链。27B 写出这一步的链和几项证据。
3. 程序核对引文、更新账本，再从链上读出机制。

全部程序逻辑写在 `stage_chain.py` 里，包括拆分轨迹、拼输入、记账本、核对引文、判机制和输出可读的链。**你只负责调用模型和调度，不要改这个文件。** 它出错就停下来报告，不要自己修。

链的好坏由 Claude 通读判断，你不评价。

## 1. 冻结文件（先核对哈希，对不上就停下来报告）

| 文件 | SHA-256 |
|---|---|
| `chain-stage-v1-plan-20261130/PROMPT_STAGE_V1_GAPS.json` | 见同目录 `SHA256SUMS` |
| `chain-stage-v1-plan-20261130/PROMPT_STAGE_V1_STEP.json` | 同上 |
| `chain-stage-v1-plan-20261130/stage_chain.py` | 同上 |
| 输入 `chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD/` 里的 10 个文件 | 和该目录的 `SHA256SUMS` 一致 |

- 运行文件夹：新建 `C:\Users\24413\.codex\chain-local-stage-v1-20261130\`。
- 所有旧文件夹只读。
- `chain-stage-v1-review-20261130/` 是 Claude 的评估文件夹，你不读。

## 2. 硬约束

- **测试分片**：BC-Plus 166 test、SAGE 评测分片、DSW 377 held-out，绝不打开，也不使用。
- **外部接口**：一律不调用，key 不落盘。
- **仓库**：不推送任何仓库，不碰 main 和 709a6b44。
- **GPU**：只用常驻作业 `205054` 的四张卡，不中断其他作业。跑完停服，四卡显存回到 0 MiB。
- **不调参、不挑结果**：重试只按第 3.4 节的规则，并记录次数。
- **不评价**：不读也不评价链的内容；回执里不要贴链的正文。

## 3. 运行

### 3.1 样本
`new20c_03, new20c_05, new20c_06, new20c_07, new20c_08, new20c_09, new20c_10, new20c_13, new20c_14, new20c_16`，共 119 个 stage。规则是 NEW20C 里步数 ≥ 4 的轨迹按编号取前 10 条，不要换。

### 3.2 服务
和 R451 完全相同：
- Qwen3.5-27B，两个 TP2 副本，上下文 98,304；
- 开思考，`temperature=0.6`，`top_p=0.95`；
- MTP，固定编译缓存；
- 请求体的其余设置，包括输出 token 上限，沿用 R451 的 `build_payload`；
- 不开服务端 JSON 约束解码；
- `cache_salt` 写成 `ledger-stage-v1-20261130-<pass>-<轨迹>-<step>`。

### 3.3 调度
- 一共两遍（pass1、pass2），两遍完全独立，各自重新拆缺口。
- 每遍每条轨迹的调用顺序：

```python
import json, stage_chain as sc
traj  = sc.parse_traj(open(md_path, encoding='utf-8').read())
state = sc.new_state(traj)
P_G   = json.load(open('PROMPT_STAGE_V1_GAPS.json', encoding='utf-8'))
P_S   = json.load(open('PROMPT_STAGE_V1_STEP.json', encoding='utf-8'))
msgs  = sc.gaps_messages(P_G, traj)          # 调用 → parsed
state = sc.apply_gaps(state, parsed)
for k in range(1, len(traj['stages']) + 1):
    msgs  = sc.step_messages(P_S, traj, state, k)   # 调用 → parsed（失败时传 {}）
    state = sc.apply_step(state, traj, k, parsed)
labels = sc.derive(state, traj)
md     = sc.render_md(state, traj, labels, f'（{pass_name}）')
```

- 同一条轨迹内必须按 stage 顺序执行，因为后一步要用前一步更新过的账本。不同轨迹、不同遍可以并行，并发上限 24。
- 共约 258 次调用：每遍 10 次拆缺口，加 119 次 stage 调用。

### 3.4 JSON 解析和重试（规则事先定好）
1. 先按 R45 第 4.3 节的规则修复 JSON：取第一个 `{` 到最后一个 `}`，再修复字符串里没转义的英文引号。
2. 修复后仍然解析失败、HTTP 出错，或 `finish_reason` 不是 `stop` 的，重试，最多 3 次。
3. `reasoning_content` 为空（模型跳过了思考），重试 1 次；第 2 次仍为空，就用第 2 次的结果。
4. 除此之外一律不重跑。3 次都失败的，按 `parsed = {}` 传入并继续，在报告里列出来。
5. 每一次重试都要记录原因。

### 3.5 自检
正式跑之前，先对 `new20c_05` 做一次真实的拆缺口调用和第 1 步调用，确认能解析、`apply_step` 不报错。结果写进 `RESIDENT_READY_STAGE_V1.json`。

## 4. 保存

运行文件夹里放以下内容：
- `RAW/<pass>/<轨迹>/gaps.json`、`RAW/<pass>/<轨迹>/step_XX.json`：完整回执，包括：
  - `content`、`reasoning_content`、`usage`、`finish_reason`；
  - 解析出的 parsed、`repaired`、转义的引号数、重试次数和原因；
  - 输入的字符数，以及 messages 的 SHA-256。
- `INPUTS_RENDERED/<pass>/<轨迹>/step_XX.txt`：每次实际发出的 user 消息全文。
- `STATE/<pass>/<轨迹>.json`：最终 state。
- `LABELS/<pass>/<轨迹>.json`：`derive` 的输出。
- `CHAINS_FOR_CLAUDE/<轨迹>_<pass>.md`：`render_md` 的输出。

## 5. 报告：`REPORT_STAGE_V1.md` 和 `REPORT_STAGE_V1.json`

开头写一句：「链的质量由 Claude 通读判断。」然后报告：

1. **JSON 情况**：首次有效率、靠修复才有效的数量、各原因的重试次数、最终失败的调用清单。
2. **思考长度**：每次调用 `reasoning_content` 的字符数，给出中位数、最小值、最大值；少于 1,500 字的次数；思考长度和输入长度的相关系数。按遍、按调用类型（拆缺口 / stage）分别报告。
3. **引文核对**：汇总每条轨迹 `state['checks']` 里的 exact、near、missing、bad_gap_ids、bad_conflict_ids，按遍报告。
4. **机制计数**：N1、N2、N3（分严格和宽）、D1、D1_mem、D2_unnoticed、D2_known_unresolved、D3、O_missed 各自的数量，按遍和两遍交集报告。两遍交集指两遍在同一条轨迹、同一 stage 标了同一类。只给数字，不贴内容。
5. **T**：每条轨迹的 `labels['T']`，两遍并列。
6. **成本**：耗时、token、吞吐、MTP 接受率。
7. **GPU**：四卡是否已释放到 0 MiB。

另外：
- 给运行文件夹写一份 `SHA256SUMS`。
- 在桌面放一个复核 ZIP，解压后核验哈希。

## 6. 回执

用中文、大白话写，内容包括：
- 第 5 节第 1、2、3、4、7 项的要点；
- 文件路径。

不要评价链的好坏，也不要贴链的内容。
