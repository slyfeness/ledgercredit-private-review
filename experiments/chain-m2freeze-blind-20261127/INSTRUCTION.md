# M2 正式冻结封版 + 无调参扩大盲测（60 条全新训练轨迹）

## 这轮做什么（先说人话）

`v21.4 V1` 已经过双人逐条复核并正式批准按 **`M2-frozen = v21.4 V1 + 2 处确定性单行修补`** 冻结（详见同目录 `M2_FREEZE_RECORD.md` 与 `reference/RULES_m2_frozen.md`）。

本轮按两阶段执行，**扩大盲测期间严禁改动任何规则或提示词**：

1. **阶段 A（M2 冻结封版校验）**：
   - 合入已批准的 2 处单行修补：**修补 ① 去掉 `v_role_mismatch`**、**修补 ② `R0` 自动将 `answer_role` 对齐到合法的 `condition_roles["A"]`**；
   - 更新并新增单元测试（合计 ≥ 62 项，全通过）；
   - 先做纯 CPU 复放核对修补 ① 在 `v21.4` 50 条回执上的精确变化（确认 V31 重做步判 R 从 `17/45` 降至 `16/45 = 35.56%`、`183 s3` 多报消失、`853 s1/s4` 照常判出）；
   - 切到 Qwen3.5-27B 32K 后，用修补 ② 顺带补跑原本 `R0` 兜底的 2 条开发轨迹（`DSW7 46f7...__rep6`、`V31 495__rep1`）的两遍 `T/D/Q/V/G`，合并产出 **0 未判 / 0 兜底 / 0 复放差异的 M2-frozen 50 条开发集基线**（含开发集各机制每百步触发率基线）。
2. **阶段 B（60 条全新训练轨迹无调参扩大盲测 + 18 条两遍稳定性 + 10 条人工精读包）**：
   - 从 **BCP（24 条）、SAGE（18 条）、DSW（18 条）** 三个训练池严格抽样 **60 条从未见过的训练轨迹**（全为 Qwen3.5-9B 轨迹，**严格代码断言 0 重叠**：避开已用 50 条开发轨迹、BC-Plus 166 道测试题、SAGE 评测 parquet、DSW 377 道预留测试题）；
   - 在完全冻结的 M2 规则和 7 份冻结提示词（`Q0 → R0 → T → D → Q → V → G`）下跑完 60 条轨迹（单遍），并对其中的 **18 条分层子集（6 BCP + 6 SAGE + 6 DSW）加跑 `b` 遍** 测两遍核心账本与角色稳定率；
   - 记录精确的兜底率（门禁 `< 0.5%`）、分 kind 请求数、每条轨迹耗时并换算 **M3 GRPO 训练阶段调用量与耗时钟表**；对比盲测集与 50 条开发集各机制每百步触发率（重点紧盯 **`无效排除`** 和 **`知错不改`** 是否出现误报扩散）；
   - 从盲测结果中导出 **10 条完整链（`manual_review_10/`）** 供 Claude 并排人工抽查原始思考与账本（覆盖长轨迹、答错轨迹、SAGE 和 DSW）。

---

## 0. 约束与红线

- **只读参考目录**：`chain-v163-20261126/`、`chain-v201-v31fix-20261127/`、`chain-v21-20261127/`、`chain-v212-20261127/`、`chain-v213-20261127/`、`chain-v214-20261127/` 一律只读。从 `chain-v214-20261127/code/` 复制代码到本目录 `code/` 下再做上述 2 处单行修补和新增盲测脚本；输出写到 `freeze_run/`（阶段 A）、`blind_run/`（阶段 B）与 `manual_review_10/`（10 条人工抽查包）。
- **校验清单**：
  - 本目录先按 `SHA256SUMS` 校验 `INSTRUCTION.md`、`M2_FREEZE_RECORD.md`、`reference/RULES_m2_frozen.md`、`reference/prompt_m2_Q0.txt`；
  - 7 份冻结提示词须逐一校验 SHA-256 与 `M2_FREEZE_RECORD.md` 第 1.1 节完全一致，**一字不改**：
    - `Q0`：`reference/prompt_m2_Q0.txt`（`5880b684d6b5425ceac7419185bba842c3f82161d3d11ddaf263bae231b9f18e`）
    - `R0 / T / D / G`：`chain-v21-20261127/reference/prompt_v21_{R0,T,D,G}.txt`
    - `Q / V`：`chain-v214-20261127/reference/prompt_v214_{Q,V}.txt`
- **数据防泄漏红线（必须先跑代码 `assert` 落盘凭证，再启动任何 GPU 调用！）**：
  - **绝对禁止触碰**以下四个集合的任何题目或轨迹：
    1. 已用过的 50 条开发轨迹（`chain-v201-v31fix-20261127/INPUTS_v163_v31fix.internal.json` 全部 50 条所属题目）；
    2. **BC-Plus 166 道测试题**：`/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-v11-20261124-89561ca1/split.json` 的 `test`（166 题；盲测 BCP 只能从该文件的 `train` 664 题中抽取）；
    3. **SAGE 独立评测分片**：`/file_storage01/home/weiyu/lanyi/projects/新实验/data/long_pilot/sage/10turn_2to5_steps_gemini-2.5-flash_e5_top3_10turn_best_of_2_to_7_300_samples_each_test.parquet`；
    4. **DSW 377 道预留测试题**：`/file_storage01/home/weiyu/lanyi/datasets/long-horizon-benchmarks-20261111/deepsearch-world/test_v1.jsonl`（SHA-256 `fbbed24cb3a4b281a963eca542dda95e71379442900ef0d3a21f9d0b35db3c09`）。**特别警告：严禁使用 `Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/` 目录（该目录基于 `test_v1.jsonl` 377 题生成）！DSW 盲测只能使用下方指定的 `deepsearch-world-pilot/pilot-184534` 训练去重池。**
- **无调参红线**：阶段 B 盲测期间**严禁修改任何提示词、阈值或判定规则**；发现异常或疑似误报一律如实记入报告异常日志，留待 M3 前统一处理。
- **服务与恢复红线**：
  - 在线运行使用 **Qwen3.5-27B（温度 0、固定 seed、`enable_thinking=false`、上下文 32K、4 副本 BF16 TP=1）**，启动先过 5 条冒烟（覆盖 `Q0 / R0 / Q / V` JSON 结构校验）；
  - 单 kind 或总兜底率 `> 0.5%` 或服务异常立即停机；
  - **无论成功完成还是中途门禁停机，结束前必须把原 4 个端口恢复回 `gpt-oss-120b` 并通过 4/4 冒烟测试**；不动其他 GPU 任务，不修改本机 SSH 配置。
- **Git 推送红线**：只推私有分支 **`review/chain-m2freeze-blind-20261127`**，推前确认仓库私有；不推 `main`，不开 PR，不强推，不动旧提交 `709a6b44`。不上传私钥、密钥、凭证或敏感日志。

---

## 1. 阶段 A：M2-frozen 两处单行修补、单测与 50 条开发集封版

### 1.1 代码修改（严格限于以下 2 处单行修补，不动任何其他规则）
1. **修补 ①（移除 `v_role_mismatch`）**：
   - `code/rules_v212.py` 的 `verify_exclusion()`：移除 `role_bad` 判定对 `in_question` 的影响（`in_question = False if quote_bad else in_question`，`v_role_mismatch` 固定为 `False` 或移除该阻断分支）；
   - `code/ledger_v21.py`：`D-支持反驳` 仅判断 `decision["v_quote_overlap"] is not None and not decision["v_quote_mismatch"]`（不再因 `v_role_mismatch` 拦截）。
2. **修补 ②（`R0` 自动以 `condition_roles["A"]` 对齐 `answer_role`）**：
   - `code/ledger_v201.py` 的 `augment_roles()`：当 `isinstance(roles, dict)` 且 `"A" in roles` 且 `valid(roles["A"])` 且 `answer != roles["A"]` 时，令 `answer = roles["A"]`（记 `r0_answer_role_aligned = True`），再执行 `valid_roles` 校验；`merge_linked_roles()` 照常把全部非 `answer_role` 的条件角色并入 `linked_roles`。

### 1.2 单元测试（合计 ≥ 62 项，全部通过再切服）
- 更新 `test_v214.py` 中 `test_v_quote_and_role_checks...`：确认 `condition_quote` 合法且重合 ≥ 50% 时，即使 `by_role[condition_id] not in obj_roles`，也不置 `in_question=False`、不触发 `无效排除`；而 `condition_quote` 重合 < 50% 或为 `null` 时仍置 `in_question=False` 并触发 `无效排除`。
- 新增 `R0` 对齐单测（至少 3 个子用例）：
  1. 类似 `DSW7 46f7`（`answer_role="religious_figure"`、`condition_roles["A"]="book"`）→ 自动对齐 `answer_role="book"`、`role_fallback=False`，经 `merge_linked_roles()` 后 `linked_roles=["religious_figure"]`；
  2. 类似 `V31 495`（`answer_role="parent_actor"`、`condition_roles["A"]="child"`、`linked_roles=["child"]`）→ 自动对齐 `answer_role="child"`、`role_fallback=False`，经 `merge_linked_roles()` 后 `linked_roles=["parent_actor"]`；
  3. `condition_roles` 缺条件 ID 或含非法角色名 → 仍正常触发 `role_fallback=True`。

### 1.3 50 条开发集封版验证
1. **纯 CPU 复放验证修补 ①（0 GPU）**：在 `chain-v214-20261127/online_run` 原回执上跑 M2-frozen（此时暂不重跑 `46f7/495` 的 T/D），验证：`1046__rep1 s6` 和 `183 s3` 误报消失、`853 s1/s4` 照常判 `无效排除`、V31 重做步判 R 由 `17/45 (37.78%)` 降至 **`16/45 (35.56%)`**，理想 10 条 `≥ 84/106`、留出 `29/35`、`C↔R = 0`。
2. **在线补齐 2 条 `R0` 修补轨迹（切上 Qwen3.5-27B 后先跑，约 15 秒）**：用修补 ② 校验 `DSW7 46f7...__rep6` 和 `V31 495__rep1` 的 `R0` 回执（应 100% 自动对齐且 `role_fallback = False`、`0` 未判），仅对这 2 条受角色变化影响的轨迹跑完整两遍 `T / D / Q / V / G`，与其余 48 条的修补 ① 复放结果合并写入 `freeze_run/V1/results/`，执行一次全量 CPU 复放（要求 `0` 不一致），运行冻结尺 `score_ruler.py`，并计算 **50 条开发集（`a` 遍）各机制每百步触发率基线**（总计及 BCP10+V31 / SAGE7 / DSW7 分组），作为阶段 B 分布对比基准。

---

## 2. 阶段 B：60 条全新训练轨迹无调参扩大盲测

### 2.1 三数据源验证路径与严格分层抽样（总计 60 条，固定种子 `20261127`）

所有盲测轨迹均先转换为与 `INPUTS_v163_v31fix.internal.json` 一致的统一步格式（`question / steps[{step, query, before, after, docs, answer?}]`），且跳过 `0` 步（无任何查询/思考步）或空输出终止轨迹。**抽样脚本须先写入 `blind_run/BLIND_COHORT_MANIFEST.json` 并跑完全部防泄漏断言，确认 `0` 违例后再开始模型调用。**

| 数据组 | 盲测条数 | 唯一允许的训练数据来源路径（HPC） | 必须执行的防泄漏代码断言 | 分层抽样要求（固定种子 `20261127`） |
|---|---:|---|---|---|
| **BCP** | **24 条**（24 道不同新题） | 轨迹：`/file_storage01/home/weiyu/lanyi/projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/BrowseCompPlus/trajectories/`（1,600 条 Qwen3.5-9B，均来自 664 dev ID）<br>答案/判分：`.../EVALUATION_ONLY/BrowseCompPlus.json` 及 `.../EVALUATION_ONLY/BrowseCompPlus/` | 1. 每条 `query_id ∈ split["train"]`（664 题）且 `∉ split["test"]`（166 题）<br>2. 每条 `query_id ∉ (BCP10 ∪ V31)`（避开已用 36 题） | 4 层 × 6 条：答对短中（2–9 步）、答对长（≥10 步）、答错短中（2–9 步）、答错长（≥10 步）；每题只抽 1 条（如某层不足则优先向长/答错层补齐并如实记录） |
| **SAGE** | **18 条**（18 道不同新题） | 轨迹：`/file_storage01/home/weiyu/lanyi/projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124/natural_sage_sci/SAGE/trajectories/`（569 条 Qwen3.5-9B，均来自官方 4 个 `*_train.parquet`）<br>答案/判分：`.../EVALUATION_ONLY/SAGE.json` 及 `.../EVALUATION_ONLY/SAGE/`（若个别分层条数不足，可从同属 `*_train.parquet` 的 `/persist_data/home/weiyu/lanyi/projects/新实验/outputs/TRAJECTORY_POOL/SAGE/SAGE_NEW1000_BATCH03` 补齐并注明） | 1. 题面归一 SHA-256 与 `source_id` 均 `∉ SAGE test.parquet`（`10turn_2to5_steps_..._test.parquet`）<br>2. 均 `∉ SAGE7`（避开已用 7 题） | 尽量均衡覆盖答对 / 答错（各约 9 条）与短中 / 长轨迹（长轨迹 ≥8 步不少于 8 条）；每题只抽 1 条 |
| **DSW** | **18 条**（来自 9 道完全未见新题 × 每题 2 条） | 轨迹：`/file_storage01/home/weiyu/lanyi/projects/deepsearch-world-pilot/pilot-184534/trajectories/`（128 条 Qwen3.5-9B，16 道去重训练题 × 8 遍）<br>答案：`/file_storage01/home/weiyu/lanyi/projects/deepsearch-world-pilot/dedup-183955/PILOT_PRIVATE.json`<br>判分：`/file_storage01/home/weiyu/lanyi/projects/deepsearch-world-pilot/pilot-184534/verdicts/` | 1. **严禁触碰 `Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/`**<br>2. 每条题面归一哈希与 ID 均 `∉ test_v1.jsonl`（377 预留题）<br>3. **排除 `DSW7` 全部 7 道题目 ID**，仅从其余 **9 道完全未见的训练题**中抽取 | 9 道未见题每题抽 2 条（跳过 `EMPTY_MODEL_STOP` / 0 步轨迹），优先每题取 1 条答对 + 1 条答错（若该题全对或全错则取 1 条较短 + 1 条较长），确保覆盖长轨迹（≥10 步）与未交卷/答错轨迹 |

> **说明（关于无标准链时的 `G`）**：上述三个训练集均拥有各自私有标准答案（且均未接触测试集），本轮完整运行 `Q0 → R0 → T → D → Q → V → G` 全 7 个 Judge，以便：
> 1. 完整统计全部 10 个机制（含依赖 `G` 的 `放过线索` 和 `无效排除 G-命中答案`）与开发集同口径对比；
> 2. 在成本测算中**同时给出「含 G」和「不含 G」两套 M3 调用量估算**。

### 2.2 在线运行与两遍稳定性（18 条）
1. **单遍全量（60 条）**：对全部 60 条轨迹跑 `a` 遍完整冻结 M2 流程：
   - 题目级 `Q0`（`prompt_m2_Q0.txt`，验证输出 `conditions` 含 `"A"` 且结构合法，失败带 `presence_penalty=0.5` 重试一次）→ 题目级 `R0`（`prompt_v21_R0.txt`，应用修补 ② + 孤儿角色归并，失败重试一次）；
   - 轨迹级 `T → D → 选证据 → Q → V → 扩展 G → 账本与信号`（全按 `RULES_m2_frozen.md` 执行）。
2. **两遍稳定性子集（18 条 = 6 BCP + 6 SAGE + 6 DSW）**：
   - 从 60 条中按固定种子分层选出 **18 条**（每组 6 条，覆盖长/短与对/错，且**必须包含下文 10 条人工抽查轨迹**），共用题目级 `Q0 / R0`，独立再跑一遍 `b` 遍 `T / D / Q / V / G`，计算 `a/b` 两遍的**核心账本一致率**与**角色一致率（`C/K/R`）**。
3. **CPU 全量复放核验**：对盲测全部 78 条链（60 `a` 遍 + 18 `b` 遍）跑一次离线 CPU 复放，要求 **0 不一致**。
4. **恢复 `gpt-oss-120b`**：无论成功与否，结束前将原 4 个端口恢复为 `gpt-oss-120b` 并通过 **4/4 冒烟测试**，凭证保存至 `blind_run/RESTORE_SMOKE.json`。

### 2.3 导出 10 条完整人工抽查链（`manual_review_10/`，供 Claude 并排精读）

从 18 条两遍稳定性子集中挑选 **10 条代表性轨迹**（**4 条 BCP + 3 条 SAGE + 3 条 DSW**，且整体满足：**长轨迹 ≥10 步至少 5 条、答错/未交卷轨迹至少 5 条、DSW 3 条来自 3 道不同未见题**），导出至 `manual_review_10/`：
- `manual_review_10/INDEX.md`：10 条轨迹总表（编号、数据集、轨迹 ID、步数、对错与终止原因、`a/b` 角色/账本一致率、触发的主要机制概览、本地文件链接）。
- `manual_review_10/01_<GROUP>_<ID>.md` 至 `10_<GROUP>_<ID>.md`：每条轨迹一份独立可读 Markdown，**不得截断原始思考文本**，结构包含：
  1. 题目原文、`Q0` 拆出的条件清单、`R0` 角色映射（标明 `answer_role`、`linked_roles`、是否触发 `R0` 自动对齐）、标准答案与模型最终提交/判分结果；
  2. **逐步骤完整并排视图**（Step 1 .. Step N）：
     - 原始工具动作（`queries` / `opens`）与**完整原始思考正文（`before` / `after` / `submitted` 原文，不省略）**；
     - 本步新文档关键事实摘要（`D` 抽取的 `支持/否定/线索` 事实及 `G` 标签，标明是否送进 `Q`）；
     - M2-frozen 账本输出：`bet`、`candidates`、`rejected`、`conflicts_open`、`premises_active`、`V` 原始与核验判决（如有）、全部触发机制（含触发子规则如 `D-支持反驳 / c-圆过去 / d-重用已弃 / O1-未送Q命中答案`）及最终角色 `C / K / R`（若 `b` 遍有差异则单行附注）。

---

## 3. 必须报告的内容（`REPORT.md`）

1. **M2-frozen 50 条开发集最终封版表（阶段 A）**：
   - 对比 `v21.4 在线 V1`、阶段 A 纯 CPU 修补 ①、阶段 A 完整 M2-frozen（含 2 条 `R0` 修补在线补跑）的冻结线逐项指标与 `score_ruler.py` 完整原样输出；
   - 明确确认 `1046__rep1 s6` 与 `183 s3` 误报消除、`853 s1/s4` 照常命中、`DSW7 46f7` 与 `V31 495` 的 `R0` 自动对齐详情与新旧角色映射对比（`0` R0 未判）。
2. **盲测队列与防泄漏审计摘要（阶段 B）**：
   - 60 条轨迹按数据集 × 对错 × 长短（步数分布、总步数）的构成表；
   - 各项防泄漏断言结果（0 重叠于开发 50 题、BCP 166 测试、SAGE 测试 parquet、DSW 377 预留题）及对应排除文件 SHA-256。
3. **工程稳定性与 M3 训练调用量测算（重点 ①）**：
   - 分 kind（`Q0 / R0 / T / D / Q / V / G`）的逻辑请求、实际调用、截断、未判、重试、兜底数及**兜底率**（核对 `< 0.5%`）、总在线耗时、CPU 复放 0 不一致及 `gpt-oss-120b` 4/4 恢复记录；
   - 按数据集及短/长轨迹统计**单条轨迹平均 / P50 / P90 请求数（分 kind 与合计）及墙钟耗时**；
   - **M3 GRPO 训练阶段调用量与时间换算表**：显式按 `每条轨迹调用数 × GRPO 组大小 (G=8) × 题数 (N=100 / 200 / 500 / 664)` 给出总调用量与在当前 4× Qwen3.5-27B 吞吐下的估算耗时（区分题目级一次缓存的 `Q0+R0` 与轨迹级 `T+D+Q+V`（不含 `G`）及 `T+D+Q+V+G`（含 `G`）两档）。
4. **两遍稳定性报告（重点 ②，18 条 `a/b`）**：
   - 总体及分数据集（BCP6 / SAGE6 / DSW6）的核心账本一致率与角色一致率（`C/K/R`），并与 50 条开发集基线并排对比。
5. **各机制每百步触发率与开发集对比（重点 ③）**：
   - 全部 10 个机制 + `C / K / R` 角色占比的每百步触发率表：
     - **开发集 50 条基线 vs 盲测集 60 条总体**；
     - **分数据集对比**（开发 `BCP10+V31` vs 盲测 `BCP24`、开发 `SAGE7` vs 盲测 `SAGE18`、开发 `DSW7` vs 盲测 `DSW18`）；
     - **盲测集内部：答对轨迹 vs 答错轨迹**（检验冗余机制是否在答错轨迹上显著更高）；
   - **重点专项盯防：`无效排除` 与 `知错不改` 子规则拆解对比表**（分别列出开发集与盲测集每百步触发率及各子规则占比，若任一指标较开发集明显偏高（如 `> 1.5×`），单列疑似误报扩散的典型轨迹和步号）；
   - 附各组关键程序核验计数（`R0 answer_role 自动对齐数`、`D 省略号救回`、`choose_facts name_match`、`v_quote_mismatch`、`D-支持反驳`、`G-命中答案`、`未送 Q 命中答案`）及引用保留率。
6. **10 条人工抽查包索引与盲测异常观察日志（重点 ④）**：
   - 列出 `manual_review_10/` 10 条轨迹清单与文件链接；
   - 汇总盲测中观察到的任何边界问题、异常案例或疑似误报（**只记录不改规则**，供 M3 启动前评审）。
7. 推送到私有分支 **`review/chain-m2freeze-blind-20261127`** 并回报最终提交号。
