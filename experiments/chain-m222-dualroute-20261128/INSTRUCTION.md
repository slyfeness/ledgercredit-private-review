# LedgerCredit M2.2.2 共同修复、路线 A/B 双打分对照与留出集 50 条盲审指令

- **任务代号**：`chain-m222-dualroute-20261128`
- **基线提交**：`review/chain-m22-groundtruth-20261128`（远端 commit `20cf9351710421d08f987e1ab9ec49498452f413`，本地目录 `C:\Users\24413\.codex\chain-m22-groundtruth-20261128\`）
- **背景与目标**：
  - 在 M2.2 阶段 1 复核与 271 处纯 CPU 诊断的基础上，用户与 Claude 决定**路线 A（精简打分）与路线 B（完整打分）并行，共用同一次 M2.2.2 建链**，先完成：
    1. **共同部分 5 项通用修复**（3 项 M2.2.1 通用修复 + 「发现 1」前提类型/原话过滤修复 + 「有进展」修复）；
    2. **160 条设计集复放、271 处纯 CPU 诊断（仅作诊断不作验收）以及 160 条 & V31 上路线 A / B 双套 `v2.2` 步级信用对照**；
    3. **全新 50 条独立留出集完整建链**并导出三份物理隔离的盲审包（10 条盲标原始轨迹 + 按机制分好的精度卡片含「该交没交」 + 20 条 `P` 判定卡片），供 Claude 逐项验收（路线 B 每类机制单独报准确率，达 `≥ 70%` 才保留进 M3）。
  - 注：M3 训练与训练环境提示“剩余工具调用次数/上下文用量”的改动不在本轮执行，本轮只完成 M2.2.2 建链与验证。
- **服务与安全红线**：
  1. GPU 模型沿用 4 × `Qwen3.5-27B` BF16 TP=1 32K（`temperature=0`，`enable_thinking=false`），**`V` 彻底停用（逻辑与在线请求数严格为 0）**。单次占卡顺序跑完阶段 1（仅补跑新解锁的约 477 条唯一 `P`，0 次 `Q0/R0/T/D/G/Q/V` 重跑）与阶段 2（全新 50 条留出集完整 M2.2.2）。
  2. 退出时**无论成败必须无条件恢复原 4 端口 `gpt-oss-120b` 并通过 4/4 实测冒烟**（同时修好 M2.2 交接回执脚本语法问题，确保单次恢复干净完成，不再依赖手动补救作业）。
  3. 严禁触碰任何留出测试集（`bcp_test 166`、`sage_test 1800`、`dsw_test 377`；`Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/` 全程零访问）。
  4. **保密红线**：`audit/` 卡片及阶段 2 盲审卡片包含真实题目、思考和文档片段，**只能进入私有审查仓库分支，严禁推入任何公开仓库**。
  5. 严禁修改旧目录回执与报告；所有新代码与产物写入 `C:\Users\24413\.codex\chain-m222-dualroute-20261128\`（集群对应独立目录 `chain-m222-dualroute-20261128`）。

---

## 一、冻结提示词与核心参考文件（全部原样复用，零改动）

本目录 `reference/` 中的 7 份提示词与 `score_ruler.py` 均与 M2.2 字节完全一致（以 `SHA256SUMS` 校验）：
- `Q0`、`R0`、`T`、`D`、`G`（原 M2 冻结提示词）
- `Q`（`prompt_v22_Q.txt`）、`P`（`prompt_v22_P.txt`）
- **`V` 彻底停用（0 次调用）**

---

## 二、共同部分：五项通用规则修复规范

### 修复 1：`无效排除` 恢复通用“已排除对象去重”
- 在 `ledger_v21.py` 的 `if m22:` 否定处理分支最前（检查 `continued_next` 之前）恢复去重：
  ```python
  old_record = entity_record(state["rejected_history"], obj, match)
  cited_ids = {f["id"] for f in cite}
  past_ids = set(old_record["evidence_ids"]) if old_record else set()
  if old_record and not cited_ids - past_ids:
      q["audit"]["repeat_rejection_no_new_evidence"] += 1
      if match(obj, bet):
          bet = None
      continue
  ```
- 若 `old_record` 存在但携带新证据（`cited_ids - past_ids` 非空），合并更新 `old_record["evidence_ids"] = sorted(past_ids | cited_ids)`，不重复追加 `state["rejected"]` 或新建历史记录。

### 修复 2：`valid_conflict` 改为整段思考匹配并补齐 `neither / nor`
- 在 `rules_m22.py`：
  1. `CONFLICT_CUE` 补齐 `neither|nor`（位于 `not|no|never|neither|nor|...`）。
  2. `valid_conflict(quote, segments, *, full_text=None)`：
     - 保留 `CONFLICT_CUE` 与 `MISSING_EXT and not NEGATIVE` 校验；
     - 文本归属校验满足任一即通过：
       1. `full_text` 非空且 `phrase in base.norm(full_text) or base.phrase_in(quote, full_text)`（精确覆盖跨多句原样摘引，不放行跨段落散词拼凑）；
       2. 单句 `segments` 或相邻双句窗口 `[f"{a} {b}" for a, b in zip(segments, segments[1:])]` 中满足 `phrase in base.norm(s) or base.phrase_in(quote, s) or token_overlap(quote, s, 0.75)`。
- 在 `ledger_v21.py` 的 `check_q` 调用处传入 `full_text=" ".join(locations.values())`。

### 修复 3：冲突关闭规则保护仍在押注或交卷中的 `hypothesis_bet`
- 在 `ledger_v21.py` 的 `if m22:` 冲突关闭区块：
  ```python
  answer_text = " ".join(x["text"] for x in step.get("answer") or [])
  for c in state["conflicts_open"][:]:
      parent = c.get("hypothesis_bet")
      parent_submitted = bool(parent and answer_text and phrase_in(parent, answer_text))
      parent_held = bool(parent and (match(parent, bet) or parent_submitted))
      if any(match(c["object"], a) for a in abandoned):
          if not parent_held:
              resolve(c, "对象已放弃")
          else:
              q["audit"]["conflict_kept_parent_held"] = q["audit"].get("conflict_kept_parent_held", 0) + 1
      elif parent and (any(match(parent, a) for a in abandoned) or
                       (bet and not match(parent, bet) and not parent_submitted)):
          resolve(c, "关联押注已放弃")
  ```
- 保持 `conflict_scope` 里的路人否定保护不变（不破坏 `prior60/68__rep6`）。

### 修复 4（"发现 1"）：前提经 `Q` 类型过滤 + `has_valid_question_quote` 关键词校验
1. **`premise_in_question(a, case)`（修复 `has_valid_question_quote` 误杀）**：
   - `has_valid_question_quote(a["question_quote"], case)` **仅当**前提关键词 `a["terms"]` 本身也出现在题面/条件中时才过滤：
     ```python
     def premise_in_question(assumption, case):
         if not has_valid_question_quote(assumption.get("question_quote"), case):
             return False
         q_text = case["question"] + " " + " ".join(c["text"] for c in case["conditions"])
         q_words = set(base.words(q_text))
         terms = assumption.get("terms") or []
         tokens = [w for w in base.words(" ".join(terms)) if w not in STOP and len(w) >= 2]
         return (not tokens) or (sum(w in q_words for w in tokens) / len(tokens) >= 0.8)
     ```
   - 效果：把模糊题面具体化成题外实体的（如 `coastal city → Santa Barbara`、`northern Indian state → Uttar Pradesh`、`island nation → Japan`、`mid-13th century → 1250 Spanish cities`），因 `terms` 不在题面中，**全部放行送入 `P`**；而纯复述题面词条的仍被过滤。
2. **`T / T-target` 来源的前提须经过 `Q` 的类型过滤再送 `P`**：
   - 先从本步 `Q` 的 `assumptions` 中筛出通过门控的合法前提集合 `q_valid = [a for a in assumptions if a["status"] == "新加" and a.get("kind") in ("限制", "认定") and not premise_in_question(a, case)]`；
   - `T.self_constraints` 与非答案角色 `T-target` **不再绕过 `Q` 直接送 `P`**：仅当某条 `T` 或 `T-target` 候选与 `q_valid` 中至少一条存在 `term_overlaps(t_terms, qa["terms"])` 时，才允许进入前置过滤并送 `P`（被 `Q` 标为 `回忆的事实 / 候选`、或 `Q` 未认定为 `限制 / 认定` 的 `T / T-target` 一律拦截，记入 `audit["premise_q_type_filtered"]`）。
   - 所有通过过滤的候选前提送入 `P`（沿用确定性缓存），仅接纳 `P.verdict == "不一致"`。

### 修复 5（"有进展"修复）
1. **`P3` 严控真候选与非答案**（消除 `Afrigo / Deep Purple / Tan Ya-ting` 类路人或答案被记成进展）：
   - `ledger_v21.py` 中 `P3` 的候选资格改回：
     `eligible = (match(obj, prior) or match(obj, chosen) or entity_record(state["candidates"], obj, match) is not None or grounded(case, obj, all_facts, match))`
     （严禁用宽泛的 `doc_grounded` 将文档中顺口提到的路人实体放进 `P3`！）；
   - 保持 `cite` 非空、`basis in DOC_BASES`、存在匹配 `obj` 的 `D` `否定` 事实、`not invalid`、`not matches_gold(obj, reference)`、且 `G != "命中答案"`。
2. **用旧事实不算新进展**：
   - `P2` 确认条件时，若 `f["old"] == True`，**只记 `改正`（`P2-旧事实`），不再同时发射 `有进展`（`P2`）**；仅 `not f["old"]` 发射 `有进展`（`P2`）。
3. **确认题面本身就成立的条件不算新进展 + 自报冲突的采纳不算 `P1`**：
   - 对 `P2` 确认的非答案角色事实（`f["role"] != case["answer_role"]`）：若其 `f["quote"]` 去掉停用词与实体名后的核心实词有 `≥ 80%` 已出现在 `case["question"] + condition_text` 中（仅复述题面本身就成立的定义/背景，未引入新事实，且非 `bet`），记入 `audit["p2_question_restated_filtered"]` 且不发射 `有进展`（**必须通过单测确认不误杀 SAGE 多跳新事实确认，如基于题面已知实体查出新属性/新关系**）；
   - `P1` 采纳新候选时，若该 `Q` 讨论项携带有效 `item["conflict"]`（模型自己指出该候选与条件矛盾），不发射 `P1`。
4. **坚持无据候选口径不变**：
   - 维持 `doc_grounded`（候选名出现在任一篇返回文档原文里即算有依据）与答案豁免；召回偏低的情况在报告中如实记录。

---

## 三、双路线打分规范（共用同一次 M2.2.2 建链，纯 CPU 计算）

### 1. 拒答（"没找到"式交卷）统一判定
- 辅助函数 `is_refusal_answer(answer_text)`：
  - 若 `answer_text` 为空，视为未交卷；
  - 若非空，检查前 350 字符导语段 `lead = answer_text.strip()[:350]`：命中 `LEAD_REFUSAL`（`i (was|am)? (unable|not able) to / (cannot|can't|could not|couldn't|failed to) (find|identify|determine|locate|confirm|verify|provide)`、`no (matching|definitive|clear|specific) (answer|result|person|entity|match)`、`insufficient information`、`not enough information`、`cannot be determined`、`没找到|无法确定|无法找到|未能找到|找不到符合`）**且未命中** `HAS_EXPLICIT_ANSWER`（`exact answer:`、`final answer:`、`the answer (to this question )?is`、`the ... name is`、`i have identified ... as`、`i believe the answer is`）时，判定为**拒答式伪交卷，按未交卷处理**。
  - 注：该规则已在全 160 条开发集预验，精确命中全部 9 条拒答且 0 误杀。

### 2. 路线 B（完整打分）
- 全部 10 项机制按上述 M2.2.2 共同规则参与 `score_ruler.role()`（`C / K / R`）与 `credit_v22` 步级信用计算（答对轨迹交卷步免扣分，拒答式伪交卷按未交卷 `outcome="N"` 处理）。

### 3. 路线 A（精简打分，纯 CPU 投影层 `route_a.py`）
基于同一次 M2.2.2 建链输出，仅启用以下信号：
1. **`原地打转`**（`W`）、**`重复核实`**（`W`）；
2. **`有进展`**（`P`，含 `改正`）；
3. **`排除候选`（仅用答案判）**：放下的不是正确答案记为中性（不记 `P3` 也不记 `E`）；放下的是正确答案（`排除正确答案` 或 `G-命中答案`）记为退步（`E`）；
4. **`交卷`**：真实交卷且答对的末步免扣分（角色 `F`）；说“没找到”之类的拒答式交卷按**未交卷**处理；
5. **新增「`该交没交`」**（`E / R` 责任步）：
   - 仅在**未交卷轨迹**（无交卷或 `is_refusal_answer == True`）上触发；
   - 当**剩余工具调用轮数 `≤ 3`**（`H - step <= 3`，当前 rollout 轮数预算 `H = 20`，即 `step >= 17`；若轨迹元数据提供真实 `max_turns` 则以其为准）**或上下文用量接近上限**（累计估算 token `cum_chars // 4 >= int(0.85 * actor_max_ctx)`，默认 `actor_max_ctx = 40960`）；
   - 且**手里已有押注**（`prior_bet` 或本步 `bet` 非空）、且**本步仍在搜索**（`intent["queries"]` 非空且本步未交卷）；
   - 触发 **`该交没交`**，无 `有进展` 时角色记为 **`R`**（有 `有进展` 时记 `K`）。
- 路线 A 的角色映射：`P`（`有进展 / 改正`）且无 `E`（`排除正确答案 / 该交没交`）→ `C`；有 `P` 且有 `E` → `K`；无 `P` 且有 `E` 或 `W`（`原地打转 / 重复核实`）→ `R`；其余 → `K`。

---

## 四、分阶段执行流程

### 阶段 0：纯 CPU 代码更新与单元测试（占卡前必须全绿）
- 在 `code/` 中实现全部 5 项共同修复、`route_a.py`、`m222_credit_ab.py`（160 条 + V31 双路线 `v2.2` 步级信用对照）、支持 `audit/judgments.tsv + .md 卡片` 解析的 `m222_design271.py`，以及扩展版 `m22_audit.py`（导出三份留出盲审包：含 `该交没交` 与 `20` 条 `P` 盲审及 `score_recall.py`）。
- 补齐覆盖所有新规则与边界的单元测试，100% 通过后方可占卡。

### 阶段 1：160 条设计集补跑 `P`、271 处纯 CPU 诊断与 A/B 双路线 `v2.2` 步级信用对照
1. **设计集建链补跑**：
   - 100% 静态复用 M2.2 已冻结的 `Q0/R0/T/D/G` 以及 M2.2 阶段 1 落盘的 160 条 `calls["Q"]`（`Q0/R0/T/D/G/Q/V` 在线请求数均为 `0`），复用既有 `392` 条 `P` 缓存，仅在线补跑修复 4 新解锁的唯一 `P` 请求（预计约 `~477` 次，约 2–3 分钟，兜底 `< 0.5%`）；
   - 完成后纯 CPU 两轮精确复放 `inconsistencies == 0`、`model_requests == 0`。
2. **271 处纯 CPU 诊断（仅作诊断，不作验收）**：
   - 读取本目录 `audit/judgments.tsv`（校验 `audit/SHA256SUMS` 12/12）与同目录 10 份 `.md` 卡片头部（`## 机制-编号 | batch/group/traj s步号`，仅对照 `a` 遍）；
   - 按全部 10 项机制与五大组输出：`DESIGN271_DIAGNOSTIC.json` 及报告表——① 原标「错」的 M2.2.2 还触发了几处（去误报率）；② 原标「对」的 M2.2.2 还保留了几处（保留率）；③「存疑」情况；④ 剩余误报与未保留真阳明细。
3. **160 条开发集 + V31 上按路线 A、B 两套各算一遍 `v2.2` 步级信用（`AB_CREDIT_COMPARE.json`）**：
   - 在 V31（68 步，主方案及两敏感性变体）上，分别报告路线 A 与路线 B 的 **可省 / 循环型 / 必需型（+ 单列组）判 R 率、判 C 率与未取整 `C 差 / R 差` 95% 区间**；
   - 使用标准 `credit_v22`（单遍、标明无效排除低权重 `eps_x=0.25`、走错路共享衰减预算、答对交卷步 `F` 免扣分、拒答按 `outcome="N"` 处理），分别报告路线 A 与路线 B 在全 160 条上的：
     - **答对轨迹 vs 答错/未交卷轨迹的平均步优势**；
     - **V31 必需型 vs 可省 / 循环型的平均步优势**；
     - **同一题组内 R 步 vs C 步的平均优势差**。
4. **阶段 1 放行门禁**（不追理想链 80/106，同时完整报告理想链得分与 10 项机制）：
   - `C↔R 判反 ≤ 3`、路线 B 的 `V31` 未取整 `C 差` 95% 下界 `≥ 10 pp`、复放 `0` 差异、`V == 0`、兜底率 `< 0.5%`；通过即在**同一次 GPU 作业中直接进入阶段 2**。

### 阶段 2：全新 50 条独立留出集完整建链与三份盲审包导出
- **队列构建（`seed = 20261129`）**：
  - 从训练池抽取 **50 条从未用过的全新轨迹**：**`BCP 20 + SAGE 20 + DSW 10`**（`a` 遍 50 条 + `b` 遍 12 条稳定抽检 = 62 遍）；
  - **六项防泄漏硬断言全部为 0 重叠**（排除 `old50`、`prior60`、`dev50_new`、`bcp_test`、`sage_test`、`dsw_test`；DSW 测试目录零访问）；
  - 完整在线跑一次 M2.2.2（`Q0/R0/T/D/Q/P/G`，`V = 0`，兜底 `< 0.5%`），结束后 CPU 精确复放 `inconsistencies == 0`。
- **导出三份物理隔离的盲审包供 Claude 验收**：
  1. **`holdout10_blind_recall/`**（**第一步先交 Claude 盲标**）：
     - 从 50 条分层抽 10 条（`BCP 4 + SAGE 3 + DSW 3`），物理隔离：
       - `BLIND_RAW_10/`：仅含原始题目、条件、标准答案与每步原始查询/文档/思考/交卷文本——**绝对不含任何 M2.2.2 输出、账本、机制或 `Q/P/G` 字段**（自动化零泄露断言）；
       - `M222_OUTPUTS_10.sealed.json`（含路线 A 与路线 B 输出及 SHA-256）；
       - `score_recall.py`：读入 Claude 盲标后自动输出五组召回（门槛 `≥ 50%`）并**单列汇报 `知错不改 / 坚持无据候选 / 沿限定走` 三项独立召回率**。
  2. **`holdout50_precision_audit/`**（**盲标锁定后交全部卡片**）：
     - 在 50 条 `a` 遍上按机制分好卡片，覆盖**路线 B 全部 10 项机制 + 路线 A 新增「`该交没交`」共 11 类**——**每类分层抽 ≥ 15 处，不足 15 处全给**；
     - 附 `EXAMPLES.json`、按机制分目录/分文件的可读 `.md` 卡片、空白 `judgments.tsv` 与 `bootstrap.py`（**单独报每类机制的准确率及按轨迹成簇 95% 区间**；路线 B 仅保留准确率 `≥ 70%` 的机制）。
  3. **`holdout50_p_audit/`**：
     - 从 50 条留出集的唯一 `P` 调用中分层抽 **20 条** `P` 判定卡片（尽量覆盖 `一致 / 不一致 / 说不清` 与三数据集，`seed = 20261129`），附 `P_EXAMPLES.json`、可读 `P_CARDS.md`、空白 `p_judgments.tsv` 与 `score_p_audit.py`；并在 `HOLDOUT50_SUMMARY.json` 中汇报全部 `P` 的 verdict 分布。

### 阶段 3：无条件恢复常驻服务与私有分支推送
- 无论阶段 1/2 结果如何，退出时**必须一次干净恢复原 4 端口常驻 `gpt-oss-120b` 并通过 4/4 实测冒烟**（确保修复交接回执脚本语法错误）。
- 推送至**私有审查仓库** `https://github.com/slyfeness/ledgercredit-private-review` 新分支 **`review/chain-m222-dualroute-20261128`**（**严禁推 `main`，严禁向任何公开仓库推送含真实题目/文档的卡片**）。
- 推送产物包含：`REPORT.md`、`STAGE1_GATE.json`、`DESIGN271_DIAGNOSTIC.json`、`AB_CREDIT_COMPARE.json`、`HOLDOUT50_SUMMARY.json`、`holdout10_blind_recall/`（含零泄露 `BLIND_RAW_10/`）、`holdout50_precision_audit/`（含 `该交没交`）、`holdout50_p_audit/`、`TEST_RESULTS.txt`、`CODE_SHA256SUMS`、`PROMPT_SHA256SUMS`、`DELIVERY_SHA256SUMS` 及全部新代码。
