# M2.1 程序层精修封版 + V31 三档验收 + 全新 50 条无调参盲测复验

## 这轮做什么（先说人话）

上一轮 60 条盲测（`chain-m2freeze-blind-20261127`）已完成定位功能，**即日起原 60 条并入开发集**。针对审阅与 CPU 16 组消融确认的 5 处程序层缺陷（全部 0 提示词改动），本轮做成 **M2.1** 并按新口径完成严谨复验：

1. **前置封存核验（Gate 0 — V31 三档映射表已封存）**：
   - 本目录已完成盲归类并正式封存 [V31_THREE_TIER_MAP.json](V31_THREE_TIER_MAP.json)（基于 [V31_A_LABEL_INVENTORY.md](V31_A_LABEL_INVENTORY.md) 的 7 个功能标签与 19 个机制标签，含 6 条合成规则、2 个敏感性变体 `variant_1_m10_negative` / `variant_2_m6_boundary`、清单与源文件 SHA-256）；
   - 启动任何打分前须先通过 `SHA256SUMS` 校验 `V31_THREE_TIER_MAP.json` 及全部规格文件指纹，**严禁修改分类表**。
2. **阶段 1（M2.1 程序修补、单测 + 50 条旧开发集与 60 条新并入开发集的固定回执 CPU 复放）**：
   - 合入 `reference/RULES_m21_frozen.md` 定义的 5 处程序修补（1.1 扩充 `MISSING` 正则、1.2 非主押注 `D` 否定角色一致性门控 + 1.3 同步去重、2 `step_all` 重复核实 + `T-stall` 配套原地打转规则、3 带 `allows_citation` 守门的程序侧事实连接、4 宽版 `premise_events` 过滤更早返回原文与日期答案候选、5 `沿限定走` 仅豁免 `grounded=True` 候选）；
   - 新增单元测试（合计 ≥ 74 项全通过）；
   - 用固定回执在 CPU 上复放 **50 条旧开发集** 与 **60 条原盲测集（现并入开发集）**，严格用官方 `score_ruler.role()` 核对全部开发集验收线及 **V31 三档主口径 + 两个敏感性变体（按轨迹重抽 95% 区间）**，**全部达标后才允许切服跑新盲测**。
3. **阶段 2（全新 50 条无调参盲测复验 + 18 条两遍稳定性 + 三份人工抽查包）**：
   - 按固定种子 `20261128` 严格新抽 **50 条全新未见轨迹**（**BCP 20 新题 + SAGE 20 新题**，另加 **DSW 10 条**来自那 9 道训练题未用过的随机种子并单列标注「同题新轨迹」，不计入「未见题」结论）；
   - 强断言 0 重叠于旧开发 50 条、原 60 条开发集、BCP 166 测试题、SAGE 测试 parquet、DSW 377 预留题（**严禁触碰 `Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/`**）；
   - 在完全冻结的 7 份提示词与 M2.1 规则下跑完 50 条 `a` 遍 + 18 条 `b` 遍（6 BCP + 6 SAGE + 6 DSW），**盲测期间严禁改动任何规则或提示词**；
   - 导出三份人工核查包供 Claude 复核：**10 条完整人工精读包（`manual_review_10/`）**、**10 个 `T-stall` 触发步抽查包（`t_stall_samples_10.md`）**、**20 个宽版 Fix 4 被过滤前提抽查包（`filtered_premises_20.md`）**；
   - 结束后必恢复原 4 端口 `gpt-oss-120b`（4/4 冒烟）并推送至私有分支 **`review/chain-m21-reverify-20261127`**。

---

## 0. 约束与红线

- **只读参考目录**：`chain-v163-20261126/`、`chain-v201-v31fix-20261127/`、`chain-v21-20261127/`、`chain-v212-20261127/`、`chain-v213-20261127/`、`chain-v214-20261127/`、`chain-m2freeze-blind-20261127/` 一律只读。从 `chain-m2freeze-blind-20261127/code/` 复制代码到本目录 `code/` 下再按 `RULES_m21_frozen.md` 修改；输出写到 `dev_replay/`（阶段 1）、`blind50_run/`（阶段 2）、`manual_review_10/` 与 `filtered_premises_20.md`。
- **校验清单**：
  - 本目录先按 `SHA256SUMS` 校验 `INSTRUCTION.md`、`M21_FREEZE_ADDENDUM.md`、`V31_A_LABEL_INVENTORY.md`、`V31_A_LABEL_INVENTORY.json`、`V31_THREE_TIER_MAP.json`、`reference/RULES_m21_frozen.md`；
  - 7 份冻结提示词（从 `chain-m2freeze-blind-20261127/reference/` 复制或只读引用）须逐一校验 SHA-256 与 `M2_FREEZE_RECORD.md` 第 1.1 节完全一致，**一字不改**。
- **官方角色口径红线**：所有脚本、报告与统计中的步级角色 `C / K / R` **一律调用 `chain-v21-20261127/reference/score_ruler.py` 的官方 `role()`**，禁止任何自写简化版角色映射。
- **数据防泄漏红线（启动任何 GPU 调用前必须先跑代码 `assert` 并落盘 `blind50_run/BLIND50_COHORT_MANIFEST.json`）**：
  - 必须 0 重叠于以下 **5 个集合**：
    1. 旧开发集 50 条（`INPUTS_v163_v31fix.internal.json` 全部题目）；
    2. **原 60 条第一批盲测（现并入开发集）**：`chain-m2freeze-blind-20261127/blind_run/BLIND_COHORT_MANIFEST.json`（BCP 与 SAGE 须排除这 60 条涉及的全部题目 ID / 题面哈希；DSW 须排除这 18 条轨迹 ID）；
    3. **BC-Plus 166 道测试题**：`/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/chain-v11-20261124-89561ca1/split.json` 的 `test`；
    4. **SAGE 测试分片**：`/file_storage01/home/weiyu/lanyi/projects/新实验/data/long_pilot/sage/10turn_2to5_steps_gemini-2.5-flash_e5_top3_10turn_best_of_2_to_7_300_samples_each_test.parquet`；
    5. **DSW 377 道预留测试题**：`/file_storage01/home/weiyu/lanyi/datasets/long-horizon-benchmarks-20261111/deepsearch-world/test_v1.jsonl`（SHA-256 `fbbed24cb3a4b281a963eca542dda95e71379442900ef0d3a21f9d0b35db3c09`）。**严禁访问 `Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/`。**
- **服务与恢复红线**：在线使用 **Qwen3.5-27B（温度 0、固定 seed、`enable_thinking=false`、上下文 32K、4 副本 BF16 TP=1）**，启动过 5/5 冒烟；单 kind 或总兜底率 `> 0.5%` 即停机；**无论成功与否，结束前务必恢复原 4 端口 `gpt-oss-120b` 并通过 4/4 冒烟测试**（凭证保存至 `blind50_run/RESTORE_SMOKE.json`）。
- **Git 推送红线**：只推私有分支 **`review/chain-m21-reverify-20261127`**，推前确认仓库私有；不推 `main`，不开 PR，不强推，不动旧提交 `709a6b44`。不上传私钥、密钥或敏感日志。

---

## 1. 阶段 1：M2.1 程序修补、单元测试与开发集（50 + 60）CPU 复放

### 1.1 单元测试（合计 ≥ 74 项，全通过再跑复放）
在保留现有 64 项单测的基础上，至少新增以下 **10 项**单测覆盖 M2.1 全部改动：
1. **Fix 1.1 `MISSING_EXT`**：`"Search results don't explicitly mention social media"`、`"not stated in the text"` 被 `conflict_line()` 拦截不进 `conflicts_open`；真矛盾句（如 `"born in 1980, does not match 1990"`、`"not explicitly mentioned and contradicts 1990"`）仍正常放行。
2. **Fix 1.2 非主押注 `D` 否定角色门控**：(a) 非主押注实体在 `T.targets` 标为 `song_creators` 而 `D` 否定标为 `hbo_series`（如 `529 s3`）→ 拦截不挂 `hypothesis_bet`；(b) 非主押注实体在 `state["linked"]` 标为 `short_story_co_author` 而 `D` 否定标为 `game_illustrator`（如 `406 s8`）→ 拦截；(c) 角色一致的真关联否定（如 `205 s7 Springs`）仍正常挂 `hypothesis_bet`。
3. **Fix 1.3 同步去重**：同一步同对象同子规则多次触发只保留 1 条信号。
4. **Fix 2.1 `step_all` 重复核实**：查询同时含已确认 `c1–c3` 和未确认 `c5` → `recheck_confirmed = False`；查询所含全部目标条件均已确认 → `recheck_confirmed = True`。
5. **Fix 2.2 `T-stall` 具名分支**：同一 `(obj, unconfirmed_c)` 第 1、2 次查不触发 `T-stall`；近 3 步内已有 `≥ 2` 步查过（第 3 次及以上）且本步零新 `D 支持` / 零新确认 / 零新有据候选 → 判 `原地打转 (T-stall)`；若本步返回新 `D 支持` 或新确认则不触发。
6. **Fix 2.2 `T-stall` 空返回未知分支**：本步有查询、无具名未确认目标、且新文档 `facts` 为空，且 `(role, c)` 与近 2 步未知目标有交集 → 判 `原地打转 (T-stall)`；若 `facts` 非空则不触发。
7. **Fix 3 带 `allows_citation` 守门的事实连接**：`Q` 采纳对象且 `evidence_ids=[]`、`basis="记忆或猜测"`，思考正文提到本步 `D 支持` 事实内容（`allows_citation=True`，模拟 `68 s1 b`）→ 自动确认 `P2` 并放行 `P1`；若思考未提该事实内容（`allows_citation=False`，模拟 `18 s2/s17`）→ 不自动确认。
8. **Fix 4 宽版前提过滤**：(a) 国家/年份等 `SCOPE_KIND` 词若在更早步原始返回文档中出现（如 `68 s2 Zimbabwe`）→ 过滤并计入 `premise_prior_doc_filtered`；(b) 仅出现在本步（`step == n`）返回文档中的词不提前过滤；(c) 条件 `A` 问具体日期时，`October 22, 1962` 视作候选被过滤。
9. **Fix 5 `沿限定走` `grounded` 门控**：查询点了 `grounded=True` 候选（如 `1021 WataMote`）→ 豁免不判 `沿限定走`；查询仅点了 `grounded=False` 无据记忆候选（如 `342 Jean-Luc Thérier`）→ 仍正常判 `沿限定走`。
10. **新稳定性口径**：验证「本步新增确认一致率」计算函数在 Step 1 差 1 条确认、Step 2–10 均无新增确认时输出 `9/10`（而非累计口径的 `0/10`）。

### 1.2 开发集固定回执 CPU 复放与验收（0 GPU）
1. **旧开发集 50 条**（复用 `chain-m2freeze-blind-20261127/freeze_run/V1/results` 原始调用回执）：
   - 运行冻结尺 `score_ruler.py`；
   - 按已封存的 `V31_THREE_TIER_MAP.json` 跑 **V31 三档主口径 + 两个敏感性变体（`variant_1_m10_negative`：M10 改负面；`variant_2_m6_boundary`：M6 改边界）**：
     - 严格按 `aggregation_rules` 分出 **可省（绕过 23 步）/ 循环型 / 必需型 / 混合单列 / 边界单列 / 交卷步单列**，先核对各档步数与轨迹数；
     - 对 **可省 / 循环型 / 必需型** 三档均给出 `M2-frozen` vs `M2.1` 的判 `R` 比例（分子/分母）及**按轨迹重抽 2,000 次（固定种子 `20261128`）的 95% 置信区间**；
   - **硬性阶段 1 过关线（任一不通过即停机回报，不得继续切服跑阶段 2！）**：
     - 理想 10 条角色 **`≥ 85/106`**；
     - 留出 4 条角色 **`≥ 29/35`**；
     - `C↔R` 判反 **`= 0`**；
     - 两遍角色一致 **`≥ 103/106 (97%)`**；
     - V31 绕过（可省）判 `R` **`≥ 13/23`**；
     - V31 全部重做判 `R` **`≤ 16/45`**，且按 `V31_THREE_TIER_MAP.json` 主口径（同时检查两个敏感性变体结论方向不翻转）：**必需型重做判 `R` 不高于 `M2-frozen`、循环型重做判 `R` 不低于 `M2-frozen`**；
     - V31 R 差 95% 区间下界 **`≥ 2`**，C 差 95% 区间下界 **`≥ 25`**。
2. **原 60 条第一批盲测（现并入开发集）**（复用 `chain-m2freeze-blind-20261127/blind_run/V1/results` 原始调用回执）：
   - 全部角色统计严格使用官方 `score_ruler.role()`；
   - 输出修补前后对照表（`知错不改`、`重复核实`、`自加限定`、`沿限定走`、`原地打转`、`无效排除`、`C/K/R` 及答对/答错 R 差、18 条官方角色一致率与「本步新增确认一致率」+ 旧累计核心一致率对照）；
   - 逐项输出指定步修补前后对照：**`1018__rep8 s6–17`、`529__rep4 s3–13`、`406__rep8 s5–13`、`68__rep6 s1–10 (a/b)`、`sage_train_1_10694__rep3 s8–10`、`1021__rep5 s4–13`**（确认 `68 s5–10` 均落回 `R` 且 `a/b` 一致）。

---

## 2. 阶段 2：全新 50 条无调参盲测复验（固定种子 `20261128`）

### 2.1 严格抽样与防泄漏（总计 50 条）

| 数据组 | 条数 | 训练池来源（HPC） | 必须执行的代码防泄漏断言 | 分层要求（固定种子 `20261128`） |
|---|---:|---|---|---|
| **BCP（未见新题）** | **20 条**（20 道新题） | `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/BrowseCompPlus/trajectories/` | `qid ∈ split["train"]`（664），且 `∉ split["test"]`（166）、`∉ 旧开发 BCP10∪V31`、`∉ 原 60 条 BCP 24 题` | 4 层 × 5 条：对/短中、对/长（≥10步）、错/短中、错/长；每题 1 条 |
| **SAGE（未见新题）** | **20 条**（20 道新题） | `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124/natural_sage_sci/SAGE/trajectories/`（不足可从同属 `*_train.parquet` 的 `TRAJECTORY_POOL/SAGE/SAGE_NEW1000_BATCH03` 补齐并注明） | 题面归一哈希与源身份 `∉ SAGE test.parquet`、`∉ SAGE7`、`∉ 原 60 条 SAGE 18 题` | 均衡覆盖对/错（各约 10 条）与短中/长轨（长轨 ≥8 步不少于 8 条）；每题 1 条 |
| **DSW（同题新轨迹，单列！）** | **10 条** | `/file_storage01/home/weiyu/lanyi/projects/deepsearch-world-pilot/pilot-184534/trajectories/` | **严禁触碰 `Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/`**；`∉ test_v1.jsonl`（377）；`qid ∉ DSW7`；`trajectory_id ∉ 原 60 条 DSW 18 条` | 从那 9 道训练题尚未用过的其余随机种子中抽 10 条（跳过 `EMPTY_MODEL_STOP` / 0 步轨），均衡覆盖对/错与短/长轨；**报告中单列标“同题新轨迹”，不混入“未见题”主结论** |

### 2.2 在线运行、两遍稳定（18 条）与人工抽查导出
1. **单遍 50 条 + 两遍稳定性 18 条（6 BCP + 6 SAGE + 6 DSW）**：
   - 使用完全冻结的 7 份提示词 + M2.1 规则运行 `Q0 → R0 → T → D → Q → V → G`；
   - 对 18 条分层子集（必须包含下文 10 条人工精读轨）独立跑 `b` 遍；
   - 全量 68 条链做离线 CPU 复放，要求 **0 不一致**；
   - 结束前务必恢复原 4 端口 `gpt-oss-120b` 并通过 **4/4 冒烟测试**。
2. **导出 10 个 `T-stall` 触发步人工核对包（`t_stall_samples_10.md`）**：
   - 从新 50 条盲测 `a` 遍中由 `T-stall` 触发的步骤里按固定种子分层抽 **10 步**（尽量覆盖答对轨与答错轨、具名目标分支与空返回未知分支、以及 BCP/SAGE/DSW；若总触发不足 10 步则全量导出），每步提供：轨迹 ID、对错结果、步号、触发分支（具名 / 空返回未知）与 `earlier_step`、近 3 步与本步查询原文、`T.targets`、本步新文档 `facts` 与 `D 支持` 数量、原始思考正文（不截断）及最终账本角色，供 Claude 人工核对 `T-stall` 在答对和答错轨上的准确度。
3. **导出 20 条宽版 Fix 4 被过滤前提人工核对包（`filtered_premises_20.md`）**：
   - 从新 50 条盲测 `a` 遍中被宽版 Fix 4 过滤掉的前提（包括因更早步返回原文命中 `premise_prior_doc_filtered` 与日期候选 `premise_answer_type_filtered`）中按固定种子随机抽 20 条（覆盖 BCP / SAGE / DSW 及 `SCOPE_KIND` 与普通前提），每条写明：轨迹 ID、步号、被过滤前提原文与原 `kind/source`、过滤原因、以及命中的更早步原始返回文档句子上下文（或问题条件 `A`），供 Claude 人工核对有无大量真自加限定被误放。
4. **导出 10 条人工精读包（`manual_review_10/`）**：
   - 从 18 条双遍子集中选 **4 BCP + 3 SAGE + 3 DSW**（长轨 ≥5 条、错轨/未交卷 ≥5 条），格式同上一轮（含完整无截断原始思考、逐步骤账本、官方 `score_ruler.role()` 角色与 `b` 遍差异）。

---

## 3. 必须报告的内容（`REPORT.md`）

1. **阶段 1 开发集（50 条旧开发 + 60 条新并入开发）完整验收**：
   - 50 条开发集冻结尺完整原样输出（`M2-frozen` vs `M2.1` 对比表）与阶段 1 硬性过关线逐项判定；
   - **V31 三档表与敏感性分析**（基于已封存的 `V31_THREE_TIER_MAP.json`，注明映射表 SHA-256）：分别报告**主口径、变体 1（M10 改负面）、变体 2（M6 改边界）**在 **可省（绕过）/ 循环型 / 必需型 / 混合单列 / 边界单列 / 交卷步单列** 上的 `M2-frozen` vs `M2.1` 判 `R` 比例与**按轨迹重抽 95% 区间**（确认方向一致）；
   - 原 60 条开发集修补前后机制分布、官方 `score_ruler.role()` 角色分布、对/错轨 R 差、18 条两遍稳定率（官方角色一致率 + 本步新增确认一致率 + 旧累计核心一致率），以及 6 条重点轨迹的指定步前后对照。
2. **阶段 2 全新 50 条盲测验收（全部严格用官方 `score_ruler.role()`）**：
   - 防泄漏断言证书与 50 条队列构成（**单独列示「未见新题 40 条（BCP20+SAGE20）」、「同题新轨迹 10 条（DSW10）」和「总计 50 条」**）；
   - 工程验收：分 kind 调用/截断/未判/重试/兜底率（门禁 `< 0.5%`）、CPU 复放 0 不一致、`gpt-oss-120b` 4/4 恢复凭证；
   - **新盲测四项核心验收线逐项判定**：
     1. 工程零错；
     2. 官方口径 `R` 差为正（答错/未交卷 R% > 答对 R%，分别报未见 40 条与全 50 条）；
     3. `知错不改` 不再倒挂（错轨每百步 `≥` 对轨）；
     4. 18 条两遍官方角色一致 **`≥ 93%`**（并报「本步新增确认一致率」与旧累计核心一致率对照）。
   - 全部 10 机制每百步触发率（含 `无效排除` 与 `知错不改` 子规则拆解、宽版 Fix 4 过滤计数与 `T-stall` 分支触发计数）与开发集对比。
3. **三份人工核查交付链接与盲测异常日志**：
   - 链接至 `manual_review_10/INDEX.md`、`t_stall_samples_10.md` 与 `filtered_premises_20.md`；
   - 盲测期间不改任何规则，发现的任何新边界现象仅记入异常日志。
4. 推送至私有分支 **`review/chain-m21-reverify-20261127`** 并回报提交号。
