# LedgerCredit M2.2.3 纯 CPU P3 修复与现有 150 条数据留出验收指令

- **任务代号**：`chain-m223-holdout-cpu-20261128`
- **基线提交**：`review/chain-m222-dualroute-20261128`（远端 commit `1b9593c4eaf7b3be606b7e7096224461ea32310d`，本地目录 `C:\Users\24413\.codex\chain-m222-dualroute-20261128\`）
- **决策与目标**：
  - 不再抽取新轨迹、**不触碰任何测试分片、不占 GPU、不发起任何在线模型请求**，直接基于已有 160 条全量冻结回执做纯 CPU 收口与留出验收。
  - 开跑前**只合入 1 项规则修复（`P3` 资格收紧）**，路线 A、B 口径完全不变，路线 B 不分层。
  - 从现有 `prior60 + dev50_new + old50 非理想 40 条`（共 150 条，严格排除 `audit/judgments.tsv` 既有 271 处及全部 `manual_review_10` 轨迹）中导出三份留出验收包：**按机制分好的留出精度卡片（每类 ≥15 处，含路线 A「该交没交」）+ 20 条 `P` 判定卡片 + 10 条物理隔离盲标召回轨迹**。
- **安全、服务与封冻红线**：
  1. **全程纯 CPU**：GPU 占用 = `0`，在线模型请求 = `0`，`V` 调用 = `0`；严禁切服或干扰 `gpt-oss-120b` 常驻作业（`204095`）。
  2. **零测试集接触**：严禁打开或触碰 `bcp_test`、`sage_test`（无需打开 `SAGE_TEST` parquet）、`dsw_test` 及 `DeepSearchWorld` 测试目录。
  3. **保密红线**：所有卡片与盲标轨迹含真实题目、思考和文档片段，**只能进入私有审查仓库分支，严禁推入任何公开仓库**。
  4. **验收后封冻红线**：本批留出卡片与 10 条盲标核查完成后，**不得再依据这批数据调整规则**；路线 B 按每类独立准确率验收（每类 `≥ 70%` 保留，`原地打转 ≥ 85%`，`有进展 ≥ 75%`，召回 `≥ 50%`）。
  5. 严禁修改旧目录回执与报告；所有新产物落盘至 `C:\Users\24413\.codex\chain-m223-holdout-cpu-20261128\`（集群对应独立目录 `chain-m223-holdout-cpu-20261128`）。

---

## 一、冻结提示词与参考文件（全部原样复用，零改动）

本目录 `reference/` 中全部 7 份提示词（`Q0/R0/T/D/G/prompt_v22_Q.txt/prompt_v22_P.txt`）与 `score_ruler.py`、`V31_THREE_TIER_MAP.json` 均与 M2.2.2 字节一致（以 `SHA256SUMS` 校验），`audit/` 中 12 份原 271 处文件以 `audit/SHA256SUMS` 校验。

---

## 二、唯一规则修复：`P3` 资格收紧（其余规则与 A/B 口径不变）

- 在 `ledger_v21.py` 的 `if m22:` 否定分支中，将 `P3` 候选资格从：
  ```python
  eligible = (match(obj, prior) or match(obj, chosen) or entity_record(state["candidates"], obj, match)
              or (grounded(case, obj, all_facts, match) if m222 else is_grounded(obj, all_facts)))
  ```
  收紧为：
  ```python
  eligible = bool(match(obj, prior) or match(obj, chosen) or entity_record(state["candidates"], obj, match))
  ```
- 说明：
  1. 只认否定 `prior`、`chosen` 或 `state["candidates"]` 中的对象，不再将同一步检索返回但从未成为押注/候选的路人实体（如 `598__rep1 s1` 的 `Deep Purple / Duman`、`02657__rep7 s5` 的 `Tan Ya-ting / Kim Woo-jin`）记为 `P3`；
  2. 保持其余 `P3` 条件不变：行为真放弃、`cite` 非空、`basis in DOC_BASES`、存在匹配 `obj` 的 `D` `否定` 事实、`not invalid`、且被否定的不是正确答案（`not matches_gold(obj, reference)` 及 `G != "命中答案"`）；
  3. 路线 A、B 全部其余规则与投影口径保持 M2.2.2 原样不变，路线 B 不分层。

---

## 三、分阶段执行流程（全程纯 CPU，预计 5–10 分钟）

### 阶段 0：更新 `P3` 代码、新增验收导出器与全量单元测试
- 基于 `1b9593c4eaf7b3be606b7e7096224461ea32310d` 切新分支 **`review/chain-m223-holdout-cpu-20261128`**，落盘 `P3` 修复与留出验收导出脚本 `m223_holdout_export.py`。
- 新增单元测试覆盖：
  1. `P3` 修复：同一步既有支持又有否定的路人实体不获 `P3`；`prior / chosen / state["candidates"]` 中的非答案真候选仍获 `P3`；答案实体永不获 `P3`；
  2. 抽样排重硬断言：150 条池排除 `BCP10`（理想 10 条）、排除两处 `manual_review_10` 全部 20 条轨迹的所有步骤、精确排除 `audit/judgments.tsv` 既有 271 处触发（0 重叠）；
  3. 10 条盲标包 `BLIND_RAW_10/` 零 M2 字段泄露断言、卡片必填字段断言、`score_p_audit.py` 与 `score_recall.py` 验算单测。
- 全量单元测试 100% 通过。

### 阶段 1：160 条全量纯 CPU 复放与设计集指标刷新（0 GPU / 0 模型请求）
- 静态复用 `chain-m222-dualroute-20261128` 集群目录中已冻结的全部 160 条（246 遍、2,564 步）`Q0/R0/T/D/G/Q` 与 `design_p_cache`（含 M2.2 392 条 + M2.2.2 新增 190 条 `P` 缓存），做**两轮逐字段纯 CPU 精确复放**，断言 `inconsistencies == 0`、`model_requests == 0`、`V == 0`。
- 刷新并输出：
  - `STAGE1_GATE.json` & `SCORE_RULER.txt`（核验 `C↔R 判反 ≤ 3`、路线 B V31 未取整 `C 差` 95% 下界 `≥ 10 pp`、理想链分数与机制明细）；
  - `DESIGN271_DIAGNOSTIC.json`（确认 `有进展` 原错 `598__rep1 s1`、`02657__rep7 s5` 已消除且真阳无退化，标注仅供参考）；
  - `AB_CREDIT_COMPARE.json`（刷新路线 A / B 在 160 条与 V31 上的 `v2.2` 步级信用对照）。

### 阶段 2：基于现有 150 条轨迹导出三份留出验收包（`seed = 20261129`）

#### 统一抽样池与硬排除规则（必须写进自动化断言并记录在 `HOLDOUT_MANIFEST.json`）
1. **基础 150 条池（仅取 `a` 遍）**：
   - `prior60`（60 条）+ `dev50_new`（50 条）+ `old50` 中除 `BCP10`（理想 10 条）以外的 **40 条**（`V31` 26 条 + `SAGE7` 7 条 + `DSW7` 7 条）。
2. **必须全部排除的集合（0 重叠断言）**：
   - `old50/BCP10`（理想 10 条，不在 150 条池内）；
   - **两处 `manual_review_10` 的全部 20 条轨迹的所有步骤**：
     - `prior60` 的 10 条（`BLIND_COHORT_MANIFEST.json` 中 `manual == true`：`712__rep4`, `58__rep5`, `1021__rep5`, `68__rep6`, `sage_train_1_17743__rep3`, `sage_train_1_08273__rep5`, `sage_train_1_10694__rep3`, `2062...__rep1`, `a67f...__rep8`, `4c57...__rep6`）；
     - `dev50_new` 的 10 条（`BLIND50_COHORT_MANIFEST.json` 中 `manual == true`：`436__rep5`, `544__rep6`, `916__rep8`, `865__rep3`, `sage_train_4_02105__rep1`, `sage_train_2_00286__rep4`, `sage_train_1_05611__rep3`, `4722...__rep6`, `3b18...__rep3`, `4c57...__rep5`）；
   - `audit/judgments.tsv` 已有的 **271 处**触发（按 `(batch, group, traj, step, mechanism)` 精确排除，断言 `overlap_with_271 == 0`）。
   - （排除 20 条 `manual_review_10` 后，洁净轨迹池为 **130 条**：`prior60 50 + dev50_new 40 + old50_non_bcp10 40`。）

#### 导出包 1：`holdout_precision_audit/`（按机制分好的留出精度卡片）
- **抽样规则**：随机种子 **`20261129`**，覆盖**路线 B 全部 10 类机制（不分层）+ 路线 A 新增「`该交没交`」共 11 类**；每类在 130 条洁净池（已排除 271 处）中抽样**至少 15 处，不足 15 处全给**（优先跨数据集、跨轨迹分散抽样）。
- **卡片格式严格对齐 `audit/sample.py` + 增强相关事实及 `G`**：按机制输出 11 份独立 `.md` 文件（`自加限定.md`、`沿限定走.md`、`知错不改.md`、`坚持无据候选.md`、`无效排除.md`、`放过线索.md`、`原地打转.md`、`重复核实.md`、`有进展.md`、`改正.md`、`该交没交.md`），每张卡片包含：
  - `## 机制-编号 | batch/group/traj s步号 | 答案=... | 交卷=...`
  - `题:`、`条件:`、`前几步查询:`、`本步查询:`、`思考:`、`规则:`、`账本:`
  - `相关事实及 G:`（输出规则引用的 `facts` 及同步涉及该对象的相关 `facts` 的 `id`、`object[role]`、`conditions`、`G` 标签与引文原文）。
- 同时输出 `EXAMPLES.json`、`SAMPLE_COUNTS.json`、空白 `judgments.tsv`（列：`mech`、`id`、`verdict`、`note`）、`bootstrap.py`（按轨迹成簇重抽 2,000 次，单独输出每类机制的准确率与 95% 区间；标明验收线：路线 B 每类 `≥ 70%` 保留、`原地打转 ≥ 85%`、`有进展 ≥ 75%`）与 `README.md`。

#### 导出包 2：`holdout_p_audit/`（20 条 `P` 判定卡片）
- 从 130 条洁净池中所有唯一 `P` 调用（按 `premise_key` 去重）里分层随机抽取 **20 条**（`seed = 20261129`，尽量覆盖 `一致 / 不一致 / 说不清` 三类 verdict 及 `BCP / SAGE / DSW`；不足 20 条全给）。
- 输出可读 `P_CARDS.md`（每张含 `## P-编号 | batch/group/traj s步号 | verdict=...`、完整题目、条件、标准答案、前提 `text / terms / kind / context`、`P` 判定及 `reason`）、`P_EXAMPLES.json`、空白 `p_judgments.tsv`（列：`p_id`、`correct`、`expected_verdict`、`reason`）、`score_p_audit.py` 与 `README.md`。

#### 导出包 3：`holdout10_blind_recall/`（10 条盲标召回包：先交原始轨迹，再交 M2 结果）
- **选样规则（`seed = 20261129`）**：从 130 条洁净池（已排除 `BCP10` 与全部 20 条 `manual_review_10`）中，统计每条轨迹在 271 处卡片中出现的次数 `overlap_271_count`，**按 `overlap_271_count` 升序优先选取重叠最少的 10 条轨迹**（0 重叠优先），尽量覆盖 `BCP / SAGE / DSW`（目标 `BCP 4 + SAGE 3 + DSW 3`）并兼顾答对/答错/未交卷与长短轨迹，记录每条轨迹的 `overlap_271_count` 至 `HOLDOUT_MANIFEST.json`。
- **物理隔离双份产物**：
  1. **`BLIND_RAW_10/`**（第一步先交 Claude 手标）：每条输出 `recall_01.json`–`recall_10.json` 及易读 `recall_01.md`–`recall_10.md`，仅含：**题目、条件、标准答案、每步查询、返回文档与思考/交卷文本**——**严禁包含任何 M2 输出、账本、机制、`Q/P/G` 判定或规则字段**（必须通过自动化零泄露断言）；
  2. **`M223_OUTPUTS_10.sealed.json`**（标完后再交 Claude 对照）：封存这 10 条的 M2.2.3 路线 A & B 完整输出，在 `README.md` 写入 SHA-256，并附 `score_recall.py`（汇报五组召回 ≥ 50%，并**单列汇报 `知错不改 / 坚持无据候选 / 沿限定走` 独立召回率**）。

### 阶段 3：落盘本地、核查常驻服务并推送私有审查分支
- 确认 `gpt-oss-120b` 常驻作业全程未受影响（无需重启，可只做只读状态确认）。
- 将全部报告与三份验收包同步落盘至 `C:\Users\24413\.codex\chain-m223-holdout-cpu-20261128\`，并推送至**私有审查仓库** `https://github.com/slyfeness/ledgercredit-private-review` 新分支 **`review/chain-m223-holdout-cpu-20261128`**（严禁推 `main`，严禁将含真实题目/文档的卡片推入任何公开仓库）。
- 推送清单包含：`REPORT.md`、`HOLDOUT_MANIFEST.json`、`STAGE1_GATE.json`、`DESIGN271_DIAGNOSTIC.json`、`AB_CREDIT_COMPARE.json`、`holdout_precision_audit/`、`holdout_p_audit/`、`holdout10_blind_recall/`、`TEST_RESULTS.txt`、`CODE_SHA256SUMS`、`PROMPT_SHA256SUMS`、`DELIVERY_SHA256SUMS`。
