# LedgerCredit M2.2 答案锚定重构与独立留出盲测指令

- **任务代号**：`chain-m22-groundtruth-20261128`
- **基线版本**：`review/chain-m211-cpupatch-20261128`（commit `8cb62a7930d6d717d563d5f583cf0fa9dd1358b1`，目录 `C:\Users\24413\.codex\chain-m211-cpupatch-20261128\`）
- **背景与目标**：
  - Claude 对 271 处机制触发的人工审计表明，旧版（M2.1.1）走错路组、排除组、遗漏组准确率仅 10%–53%。
  - 本轮（**M2.2**）转向**答案锚定（Ground-Truth-Anchored）**判定：在 RL 训练与评测场景中标准答案已知，直接以标准答案和模型真实行为核实每一类机制，**完全退役 `V` 调用**，复用原冻结 `Q0 / R0 / T / D / G` 提示词与历史回执，仅升级 `Q`（`prompt_v22_Q.txt`）并新增轻量调用 `P`（`prompt_v22_P.txt`）。
- **服务与安全红线**：
  1. GPU 模型统一沿用 4 × `Qwen3.5-27B` BF16 TP=1 32K（`temperature=0`，`enable_thinking=false`），复用 `serve_m21.sh` 锁与回切流程，**完成后必须恢复原 4 端口 `gpt-oss-120b` 并通过 4/4 冒烟**。
  2. 严禁触碰任何留出测试集（`bcp_test 166`、`sage_test 1800`、`dsw_test 377`；`Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/` 全程零访问）。
  3. 严禁修改旧目录回执与报告；所有新代码与运行产物落在 `C:\Users\24413\.codex\chain-m22-groundtruth-20261128\`（远端集群对应独立工作目录）。

---

## 一、提示词配置（5 份原冻结 + 2 份 M2.2 新版，`V` 退役）

- **原冻结复用（SHA-256 必须与 `M2_FREEZE_RECORD.md` 完全一致）**：`Q0`、`R0`、`T`、`D`、`G`。
- **M2.2 新增/更新（封存于本目录 `reference/`，以 `SHA256SUMS` 校验）**：
  1. `Q`：`reference/prompt_v22_Q.txt`
     - `body` 新增 `"question": case["question"]`（便于 `Q` 原样摘出 `question_quote`）；
     - `discussed[].conflict` 改为 `{"condition":"c#","quote":"...","text":"..."}` 或 `null`；
     - `assumptions[]` 新增 `"kind"`（`"限制"|"认定"|"回忆的事实"|"候选"`）与 `"question_quote"`（字符串或 `null`）。
  2. `P`：`reference/prompt_v22_P.txt`
     - `body`：`{"question": case["question"], "conditions": role_request(case)["conditions"], "reference_answer": reference, "premise": {"text": ..., "terms": [...], "kind": ..., "context": ...}}`；
     - 输出 schema 校验：`verdict in ("一致", "不一致", "说不清")` 且 `reason` 非空字符串；异常/非法 schema 最多重试 1 次（沿用 `0.5%` 兜底率硬门禁）；
     - **持久化确定性缓存键**：`sha256(json([question_sha256, reference_answer, norm(premise_text), sorted(norm(t) for t in terms)]))`，相同前提跨步/跨遍只调 1 次 `P`。
- **`V` 调用**：**在 `m22=True` 模式下完全禁用（`V` 调用次数必须为 0）**。

---

## 二、六项机制精确规则规范（`RuleSet(..., m22=True)`）

前置通用辅助函数：
- **`matches_gold(entity, reference)`**：
  - `not entity` 或 `not usable(entity)` 或 `reference is None` 返回 `False`；
  - 遍历 `reference` 全部别名 `a`：若 `numeric_reference(a)`，要求 `norm(entity) == norm(a)` 或 `phrase_in(a, entity)`；否则满足 `same(entity, a)` 或 `name_match(entity, a)`（沿用 M2.1.1 收紧版 `name_match`）或（`len(set(words(entity)) - GENERIC_NAME - STOP) >= 2` 且 `phrase_in(entity, a)`）即返回 `True`。
- **`doc_grounded(entity, case, up_to_step, all_facts, match)`**：
  - 满足原 `grounded(case, entity, all_facts, match)`，**或** `entity`（及其去括号变体）通过 `phrase_in` 出现在 `step <= up_to_step` 任一篇返回文档原文 `doc["text"]` 中，即返回 `True`。

### 规则 1：自加限定 / 沿限定走（`Q` 类型+原话过滤 + `P` 答案一致性核验）
1. **前提候选来源**：
   - **`Q` 来源**：仅保留 `status == "新加"`、`kind in ("限制", "认定")`、且 **`not has_valid_question_quote(a["question_quote"], case)`** 的条目（`has_valid_question_quote` 核验 `question_quote` 非空且在 `question + conditions` 中通过 `phrase_in` 或 `≥ 50%` 非停用词重叠实际存在，防止 `Q` 幻觉摘句）；
   - **`T` 与 `T-target` 来源**（保留对 `BCP10/342`、`405`、`853`、`1122` 等高召回）：复用 `intent["self_constraints"]`（`kind="限制"`）及非答案角色 `T-target`（`kind="认定"`）。
2. **前置确定性过滤**（进入 `P` 之前）：
   - 保留 `premise_question_filtered`（`≥ 80%` 词在题面/条件中）、`premise_year_in_range_filtered`、`premise_duplicate_filtered`；
   - `premise_prior_doc_filtered` 仅对**非纯年份词条**生效（修复 M2.1 发现的 4 位年份前文巧合碰撞，年份类限定交由 `P` 判定）。
3. **`P` 核验门控**：
   - 所有通过前置过滤的候选前提送入 `P`（带确定性缓存）；
   - **仅当 `P.verdict == "不一致"` 时**，才写入 `state["premises"]`、产生 `前提新加` 事件并触发 **`自加限定`**（`一致` 与 `说不清` 记入审计计数，不触发 `自加限定`）。
4. **沿限定走**：
   - 仅当当前步 `queries` 用到了 `state["premises"]` 中已生效的 `P` 判定 `"不一致"` 前提（`added_step < n`）、本步无 `有进展`、且 `not matches_gold(bet, reference)` 时触发。

### 规则 2：知错不改（原句摘引核验 + 放弃关闭 + 押注为答案豁免）
1. **`Q` 冲突原句核验**：
   - 要求 `conflict["quote"]` 非空、能在 `said_in` 对应段落（或本步 thinking/submitted）中找到（`norm` 子串或 `≥ 75%` 词重叠）；
   - 要求 `conflict["quote"]` 命中明确否定/不符词正则 `CONFLICT_CUE`（如 `not/no/never/isn't/doesn't/didn't/contradict/conflict/mismatch/inconsistent/wrong/fail/instead of/too early/too late/outside/exceeds/before/after/differ/unlike/rule out/不符/冲突/矛盾/不是/不对/不在/超过/早于/晚于`）；
   - 排除“没找到/未提及/尚待核实”句：若命中 `MISSING_EXT` 且未命中 `NEGATIVE`，直接过滤（记入 `q_conflict_filtered`）。
2. **冲突关闭条件**（在每步更新中生效）：
   - 后续出现 `D` 支持证据（沿用现有逻辑）；
   - **对象被放弃**：当本步 `Q` 对 `c["object"]` 给出 `action == "否定"` 且 `not continued_next(c["object"], next_intent, next_submitted)` 时，关闭所有匹配 `c["object"]` 的开放冲突（`reason="对象已放弃"`，不再依赖 `V`）；
   - **关联押注被放弃**：对带有 `hypothesis_bet` 的冲突，若模型放弃或切换离开该 `hypothesis_bet`（显式否定且不再续查，或 `bet` 切换为另一个非空对象），同步关闭该关联冲突（`reason="关联押注已放弃"`）。
3. **答案豁免**：
   - 若 `matches_gold(bet, reference)` 或 `matches_gold(signal_object, reference)`，**一律不判 `知错不改`**（覆盖 `a`、`b`、`c-圆过去`、`d-无支持硬用冲突对象`、`d-重用已弃`），并记入 `audit["wrong_stick_gold_exempt"]`。
4. 保留 M2.1.1 的三项 `conflict_scope` 防路人修复与收紧版 `name_match`。

### 规则 3：坚持无据候选（文档原文出现即有依据 + 答案豁免）
1. 所有候选的 `grounded` 判定升级为 `doc_grounded(obj, case, n, all_facts, match)`（只要候选名出现在任一已返回文档原文中，即视为有依据）。
2. 规则 `(a)`（连续 3 步押注无据候选）：若 `doc_grounded(bet, ...)` 或 `matches_gold(bet, reference)`，不判。
3. 规则 `(b)`（重押已弃候选）：若 `matches_gold(bet, reference)`，不判。
4. 规则 `(c)`（交卷时无据）：仅当 `not doc_grounded(sub_obj, ...)` **且** `not matches_gold(sub_obj, reference)` 时才判。

### 规则 4：无效排除（退役 `V`，仅留三条 + 行为放弃门控）
- 仅在 `item["action"] == "否定"` **且行为上真放弃**（`not continued_next(obj, next_intent, next_submitted)`）时评估，停用 `V-不成立`、`V-题外前提`、`V-原话或角色核验`，只保留三条：
  1. **`排除正确答案`**：`matches_gold(obj, reference)`，或 `all_facts` 中匹配 `obj` 的事实被 `G` 判为 `"命中答案"`（且该事实无 `D` 否定）；
  2. **`D-支持反驳`**：被否定的条件 `cid`（来自 `item["conflict"]["condition"]`）在 `all_facts` 中已有匹配 `obj` 的 `D` `支持` 事实且无 `否定` 事实；
  3. **`P-错误前提排除`**：排除理由/引文命中当前活跃的 `P` 判定 `"不一致"` 前提（`violations(item, state["premises"])` 非空）。

### 规则 5：放过线索（仅认含答案引文或 `G="命中答案"` + 部分名字匹配豁免）
1. 候选事实池：本步新事实（`evidence` 中 `old=False`）+ `expanded_g_pool`（`未送 Q 的 D 支持` 与 `答案句直扫`），按 `fact["id"]` 去重。
2. **资格门槛**：仅保留满足以下任一条件的事实：
   - `G` 判为 `"命中答案"`；**或**
   - 非纯数字参考答案的任一有效别名（`len >= 4` 且含字母）通过 `phrase_in` 出现在 `f["quote"]` 中，且 `G` 未明确判为 `"无关干扰"`。
3. **豁免条件（满足任一条即不判放过线索）**：
   - `f["id"]` 在本步或下一步被引用/采纳；
   - `f["object"]` 与本步或下一步的 `bet` 匹配（`name_match`），或出现在下一步 `intent["targets"]` 中；
   - `f["object"]` 或参考答案原文出现在本步或下一步的思考/交卷文本中（**部分名字匹配也算出现**：满足 `phrase_in`，或有效非通用词 `content_tokens = [w for w in words(name) if w not in GENERIC_NAME and w not in STOP and len(w) >= 3]` 在文本词集中命中占比 `≥ 50%`）。

### 规则 6：有进展 (`P3`) 与保持不变的机制
- **`P3`（有根有据排除真候选）**：须同时满足以下 4 条：
  1. 行为真放弃（`not continued_next(obj, next_intent, next_submitted)`）；
  2. 被否定对象是押注或有依据的候选（`name_match(obj, prior_bet)` 或 `name_match(obj, chosen)` 或 `doc_grounded(obj, ...)` 或在 `state["candidates"]` 中）；
  3. **理由有 `D` 证据核验**：`item["basis"] in DOC_BASES` 且 `cite` 非空，且 `all_facts` 中存在匹配 `obj` 的 `D` `否定` 事实（前测证明严格要求 `D` 否定在理想链和 R 差上均显著优于仅 `cite`）；
  4. 未触发规则 4 任一 `无效排除`（含被否定对象不是答案及非 `G="命中答案"`）。
- **`原地打转`、`重复核实`、`P1`、`P2`、`P4`、`P5`、`改正`**：保持 M2.1.1 实现不变（`P1/P2/原地打转` 沿用已验证规则）。

---

## 三、分阶段执行流程

### 阶段 0：纯 CPU 单测与逻辑自检（切服前必须全过）
- 在独立目录 `C:\Users\24413\.codex\chain-m22-groundtruth-20261128\code\` 实现上述 M2.2 逻辑，补充完整单元测试（覆盖全部 6 条新规则、`P` schema 校验与缓存、`V=0` 断言、`CONFLICT_CUE` 与 `MISSING_EXT` 过滤、`doc_grounded`、`matches_gold`、部分名字匹配、`P3` 严格 `D` 否定），全量单测 100% 通过。

### 阶段 1：160 条已有开发集重跑（仅重跑新 `Q` + 新 `P`，复用全部 `Q0/R0/T/D/G`，`V=0`）
- 队列：`old50`（100 遍）+ `prior60`（78 遍，或 a 遍 + 稳定组 b 遍）+ `dev50_new`（68 遍），合计 160 条。
- **严格复用断言**：`Q0 / R0 / T / D / G` 在线请求数均为 `0`（100% 复用冻结回执），`V` 逻辑与实际请求数均为 `0`；仅发起新 `Q` 与新 `P` 在线请求，零兜底或兜底率 `< 0.5%`，结束后做 CPU 精确复放校验 `inconsistencies == 0`。
- **不退化硬门禁**（决定是否放行进入阶段 2）：
  - 官方冻结尺 `score_ruler.py`：`理想 10 条角色 ≥ 80/106`、`C↔R 判反 ≤ 3`、`V31 C 差区间下界 ≥ 10 pp`（同时完整报告 V31 三档与两敏感性变体）；
- **271 处设计集复算（仅作参考，不作最终验收）**：
  - 读取 Claude 判定表（若 `C:\Users\24413\.codex\chain-m22-groundtruth-20261128\audit\judgments.tsv` 存在则自动加载；若尚未放入则输出明确占位并允许独立脚本后补），逐条对照 M2.1.1 与 M2.2 在 271 处上的保留率/去误报率。

### 阶段 2：全新 50 条独立留出集完整盲跑（防过拟合真正验收）
- **队列构建（`m22_cohort.py`，随机种子 `20261129`）**：
  - 从训练池另抽 **50 条从未用过的全新轨迹**：**`BCP 20`（20 道未见题）+ `SAGE 20`（20 道未见题）+ `DSW 10`（从 9 道训练题中抽取未用过的新种子）**。
  - **六项防泄漏硬断言全部为 0 重叠**：排除 `old50 (50)`、`prior60 (60)`、`dev50_new (50)`、`bcp_test (166)`、`sage_test (1800)`、`dsw_test (377)`；DSW 测试目录全程零访问。
  - 跑完整 M2.2 链路（`Q0`、`R0`、`T`、`D`、新 `Q`、新 `P`、`G`；`V = 0`；单遍 `a` 全量 50 条 + 12 条双遍 `b` 抽检稳定性），结束后做 CPU 精确复放校验 `inconsistencies == 0`。
- **导出两份供 Claude 独立验收的盲审包**（严格防泄题）：
  1. **`holdout50_precision_audit/`**：按 5 大组（走错路组、排除组、遗漏组、原地打转组、有进展组）在 50 条留出集 `a` 遍中分层随机盲抽——**每类机制至少 15 处，不足 15 处全抽**。每条给出题目、标准答案、该步与上下文查询/文档/思考、触发规则与证据（含 `P` 判定原因与 `Q` 原句），并附空白 TSV 模板供 Claude 打分及按轨迹成簇重抽 95% 区间脚本。
  2. **`holdout10_blind_recall/`**：从 50 条留出集分层抽 10 条（`BCP 4 + SAGE 3 + DSW 3`，兼顾对错与长短），拆成两份隔离产物：
     - **`BLIND_RAW_10/`**：仅含原始题目、条件、标准答案、每步查询、返回文档与前后思考/交卷文本——**绝对不含任何 M2.2 输出、账本、机制或 `Q/P/G` 判定**，供 Claude 先 100% 盲标完整理想链；
     - **`M22_OUTPUTS_10.sealed.json`**：单独存放，供 Claude 完成手标后再核对每组召回 `≥ 50%`。

### 阶段 3：恢复常驻服务与私有 GitHub 推送
- 无论阶段 1/2 结果如何，退出时必须恢复原 4 端口 `gpt-oss-120b` 并通过 4/4 冒烟校验。
- 推送至私有审查仓库 `https://github.com/slyfeness/ledgercredit-private-review` 新分支 **`review/chain-m22-groundtruth-20261128`**（不触碰 `main`，不 force-push，不改写旧提交）。
- 推送产物包含：`REPORT.md`、`holdout50_precision_audit/`、`holdout10_blind_recall/`（含隔离的 `BLIND_RAW_10/`）、`STAGE1_GATE.json`、`HOLDOUT50_SUMMARY.json`、`DESIGN271_RECHECK.json`（若判定表已就位）、`TEST_RESULTS.txt`、`CODE_SHA256SUMS`、`PROMPT_SHA256SUMS` 与全部新代码/提示词。
