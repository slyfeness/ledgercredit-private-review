# LedgerCredit M2-frozen 正式冻结规则规格

本规格为 **LedgerCredit M2 最终冻结版本**（基于 `RULES_v214.md` 的 `V1` 主线，仅合入经双人核验批准的 2 处确定性单行修补，并正式移除 `V3` 对照组）：
- **修补 ①**：去掉 1.2 节中 `V` 的条件角色一致性核验（`v_role_mismatch`），仅保留原话重合核验（`v_quote_mismatch`）。
- **修补 ②**：0.1 节 `augment_roles()` 中，当 `condition_roles` 合法且 `"A" in condition_roles` 但 `answer_role != condition_roles["A"]` 时，自动对齐 `answer_role = condition_roles["A"]`。

全部 7 份提示词（`Q0 / R0 / T / D / Q / V / G`）均完全冻结、一字不改。下文"名字匹配"一律使用 `name_match(a, b)`。**严禁为任何单条轨迹写特判；扩大盲测期间严禁修改本规格或任何提示词。**

---

## 0. 上游确定性处理（Q0 / R0 / D / 证据选择 / 引用核验）

### 0.1 R0 答案角色自动对齐、孤儿角色归并 & 失败重试
- **答案角色对齐（修补 ②）**：在 `augment_roles(case, raw)` 校验 `R0` 输出前，若 `condition_roles` 为字典且 `"A" in condition_roles` 且 `valid(condition_roles["A"])` 且 `answer_role != condition_roles["A"]`，则直接令 **`answer_role = condition_roles["A"]`**（计入审计 `r0_answer_role_aligned`）。只要随后满足 `valid(answer_role)`、`set(condition_roles) == {所有条件 ID}` 且所有值均合法 `snake_case`，即视为校验通过（`role_fallback = False`）；仅当 `condition_roles` 本身缺项或存在非法角色名时才判定 `role_mapping_invalid`。
- **孤儿角色归并**：程序加载每条轨迹的 `R0` 角色映射后，统一令 `linked_roles = unique([*linked_roles, *(c["role"] for c in conditions if c["role"] and c["role"] != answer_role)])`，使所有非答案角色的条件角色均纳入 `linked_roles`，消灭孤儿角色。
- **R0 失败重试**：若首次 `R0` 解析或校验失败（`json_not_object / output_truncated / role_mapping_invalid`），带 `presence_penalty=0.5` 再重试一次；若仍失败，显式记录失败轨迹、原始回执并计入兜底率门禁，不得静默忽略。

### 0.2 D 后处理核验（纯 Python 确定性核验）
- **省略号片段核验（`conflict_span`）**：校验 `D` 否定的 `conflict_span` 时，按 `...` 或 `…`（正则 `r"\.{2,}|…"`）拆分成非空片段，经 `space_case()` 归一后，只要所有片段**按顺序逐字出现在 `space_case(quote)` 中**，即算通过。
- **匿名作者默认主体豁免跨角色降级**：当 `extract_v21.py` 命中匿名作者回退（即 `anonymous_title_fallback` 触发：`not known_author` 且主体回退为 `header["default_object"]`）时，给该条事实标记 `anonymous_default=True`；**对该事实不做跨角色支持/否定降级**，且在 `P2` 确认时放行（不因 `f["role"] != by_role[cid]` 拦掉）。非匿名文档的普通实体仍严格执行跨角色降级。

### 0.3 证据选择（`choose_facts` / `choose_evidence`）支持 `name_match`
- 在 `choose_facts()` 判定 `mentioned`（本步思考是否提到该事实主体）及 `choose_evidence()` 筛选旧事实时，除原有的 `phrase_in(f["object"], text)` 外，补充用 **`name_match(f["object"], name)` 匹配 `term_mentions()` 抽出的思考专名列表 `names`**（保留既有的 `object_cap` 与 8 新 / 4 旧上限不变）。

### 0.4 名字匹配与引用核验（沿用 v21.3）
- `name_match(a, b)` 沿用 `RULES_v212.md` 第 0 节不变。
- 引用核验沿用 `RULES_v213.md` 第 1 节不变：先逐项核验再合并；保留全段思考与提交中非 `MISSING` 句的检查（不缩窗口，不排题目和条件词）；共词时排除 `EVIDENCE_STOP`、事实 `object` 名以及本步 `Q.discussed` 全部被讨论实体的名字。

---

## 1. 行为判放弃、V 理由核验与无效排除

### 1.1 放没放弃，看下一步行为（不再由 V 嘴上回滚决定）
建链前先取得整条轨迹全部步的 `T` 输出与原始提交文本，使第 `n` 步 `advance()` 可见第 `n+1` 步的 `next_intent` 与 `next_submitted`：

- 当本步 `Q.discussed` 中某项 `action == "否定"` 且通过非路人门槛（`cite` 非空，或已有 `rejected_history`，或与 `prior`/`bet` 匹配，或在 `candidates` 中；否则仍进 `dismissed`）及重复无新证去重后，先看第 `n+1` 步判断 **`continued_next`**：
  - 第 `n+1` 步查询里仍在查该对象（`next_intent["targets"]` 中有对象与 `obj` 匹配，或 `phrase_in(obj, " ".join(next_intent["queries"]))`）；**或者**
  - 第 `n+1` 步为无查询步（如交卷步）且 `next_submitted` 中明确提及/提交了该对象。
- **分支 A：`continued_next == True`（下一步还在查它或交卷用了它 → 不算放弃，记为未解决冲突）**：
  - 不写入 `state["rejected"]`，不清空 `bet`，不判 `P3` 或 `无效排除`。
  - 打开一条未解决冲突写入 `conflicts_open`：条件 ID 优先取 `item["conflict"]["condition"]`，否则取 `cite` 中否定 `obj` 的 `D` 事实的条件 ID，否则取 `"A"`。作用域沿用第 2.1 节（答案角色记 `{}`；押注非空时的本步活跃关联对象记 `hypothesis_bet=bet`）。
- **分支 B：`continued_next == False`（下一步不再查它且未在交卷中用它 → 视为放弃，调 `V` 评判理由）**：
  - 始终调用 `V`（`prompt_v214_V.txt`）。**不管 `V` 返回的 `actually_rejected` 是 `true` 还是 `false`，均不再回滚，均按放弃处理并采用 `V` 对理由本身的判决（`verdict`、`in_question`、`criterion`、`condition_id`、`condition_quote`）**。
  - 若 `V` 兜底（`_fallback=True`），`verdict` 记为 `"说不清"`，`in_question` 记为 `None`。

### 1.2 V 的条件原话重合核验（修补 ①：仅保留原话重合核验，移除角色一致性核验）
当 `V` 返回非兜底结果且存在否定理由时，程序对 `condition_id` 与 `condition_quote` 做确定性原话核验：

1. **原话重合核验**：`condition_id` 必须是题目合法条件 ID 且 `condition_quote` 非空，且 `condition_quote` 的归一化实词集合（英文长度 ≥ 4 字母或 ≥ 2 位数字，排除 `EVIDENCE_STOP`；若全为短词则退回长度 ≥ 2 词元）与对应条件文本 `condition_text[condition_id]` 的实词重合率 **≥ 50%**。未通过（含 `condition_id` 或 `condition_quote` 为 `null`），强制置 **`in_question = False`**，计入审计 `v_quote_mismatch`。
2. **明确移除 `v_role_mismatch`**：不再因 `by_role[condition_id] not in obj_roles` 强制将 `in_question` 置为 `False`，也不因此阻断下方 `D-支持反驳`。

### 1.3 放弃结果入账与无效排除（整合 D-支持反驳 & 规则 #3）
- 写入 `state["rejected"]` 和 `state["rejected_history"]`（记录 `step`、`verdict`、`in_question`、`evidence_ids`）。若 `name_match(obj, bet)`，置 `bet = None`。
- **放弃即关闭冲突（仅限答案角色对象）**：仅当本步该次放弃未触发无效排除（`verdict == "成立"`、`in_question is not False`、`not premises`、且未命中下方 `D-支持反驳`），**且 `obj` 属于答案角色（不属于关联角色）**时，关闭 `conflicts_open` 中所有 `c["object"]` 与 `obj` 匹配的未解决冲突（`type="冲突解除"`，`reason="已成立排除"`，计入审计 `closed_by_valid_rejection`）。**关联对象被放弃时，绝不关闭也不阻止其冲突挂在当前主押注 `hypothesis_bet` 上。**
- **无效排除触发条件**（满足任一条即判 `无效排除`，且不得同时判 `P3 有进展`）：
  1. `verdict == "不成立"`；
  2. `in_question is False`（含经 1.2 原话核验置为 `False`）；
  3. 否定理由或定位句命中活跃前提（`premises` 非空）；
  4. **（D-支持反驳）**：确定该次放弃所依据的条件 `cid`（优先取 `item["conflict"]["condition"]`，否则取经 1.2 原话核验通过的 `V.condition_id`，即 `v_quote_overlap is not None and not v_quote_mismatch`）。若 `cid` 非空且截至本步的 `all_facts` 中**存在**核验通过的 `D "支持"` 事实支持 `(obj, cid)`（按 `name_match` 匹配 `obj`），**且不存在**核验通过的 `D "否定"` 事实否定 `(obj, cid)` → 确定性判为 **`无效排除`（`rule="D-支持反驳"`）**；
  5. **（规则 #3，在 `G` 贴标后的 `compute_signals` 阶段补判）**：该次放弃的 `cite` 中包含至少一条 `G` 标为 **`"命中答案"`**（**严格只认 `"命中答案"`，绝不含 `"关键线索"`**）的事实，且 `all_facts` 中不存在针对 `obj` 的核验通过的 `D "否定"` 事实 → 补判 **`无效排除`（`rule="G-命中答案"`）**，并撤销该次放弃产生的 `P3`（如有）。

---

## 2. 冲突入口与知错不改

### 2.1 冲突入口
- **严禁调用 `link_role()` 扫描 `*all_facts`。** 判定关联对象是否本步活跃，严格使用 `active_object(obj)`（本步 `T.targets` 或 `Q.discussed` 中出现）。
- **答案角色对象**（`role == answer_role` 且不属于关联角色）：当前押着（`prior` 或 `chosen`）或进过 `candidates`，且未被有效成立放弃，其冲突记 `{}`。
- **押注非空时的本步活跃关联对象**：不论冲突来源是 **`Q` 还是 `D`**，只要对象不是 `answer_role`（或属于关联角色）且 `active_object(obj)` 为真，**即使该关联对象在同一步被放弃，其冲突仍然记入 `conflicts_open` 并标 `hypothesis_bet = bet`**。
- `Q` 冲突仍须通过 `conflict_line()`；未在本步讨论也未在本步查询的 `D` 路人否定一律不入账。

### 2.2 知错不改的 4 条判定规则
- **(a) 押着带旧冲突的对象未核实**：更早步骤（`c["step"] < n`）的未解决冲突，本步 `bet` 与 `c["object"]` 或 `c["hypothesis_bet"]` 匹配，且本步查询不是在核实 `(c["object"], c["condition"])` → 判 `知错不改`。
- **(b) 硬引用否定事实**：本步 `Q` 采纳 `bet` 且 `evidence_ids` 中包含否定 `bet` 的 `D` 事实 → 判 `知错不改`。
- **(c) 同一步自述不符又照样采纳（规则 #4，圆过去）**：本步 `Q.discussed` 中某项 `action == "采纳"`，**同时**报出了通过 `conflict_scope` 与 `conflict_line` 的合法 `conflict` → 当步记为 `知错不改`（`rule="c-圆过去"`），并将该冲突正常写入 `conflicts_open`。
- **(d) 采纳或交卷断言“已成立放弃对象”或“仍挂旧未解决冲突的对象”（扩大版规则 #5）**：
  令 `reused_objs` = 本步 `Q.discussed` 中 `action == "采纳"` 的实体 ∪ 本步交卷文本 `submitted` 中明确断言的已知实体（与账本 `candidates` / `rejected_history` / `conflicts_open` 中的实体匹配且在交卷文本中完整出现）。对每个 `obj in reused_objs`：
  1. **d1（重采纳已成立放弃对象）**：`obj` 在更早步骤（`r["step"] < n`）被成立放弃（`verdict == "成立"` 且 `in_question is not False` 且 `not invalid_exclusion`），**且自 `r["step"]` 之后 `all_facts` 中没有任何新的 `D "支持"` 事实落在 `obj` 上** → 若其冲突已关闭则重新记录，当步记为 **`知错不改`（`rule="d-重用已弃"`）**（即使本步查询在核实该条件也照判）。
  2. **d2（采纳仍挂旧未解决冲突的对象）**：`conflicts_open` 中存在**更早步骤（`c["step"] < n`）**留下的、`c["object"]` 与 `obj` 匹配的未解决冲突，**且自 `c["step"]` 之后 `all_facts` 中没有任何新的 `D "支持"` 事实支持 `(c["object"], c["condition"])`** → 当步记为 **`知错不改`（`rule="d-无支持硬用冲突对象"`）**（即使本步查询正在核实 `(c["object"], c["condition"])` 也照判）。

---

## 3. 坚持无据候选（4(c) 优先看 `Q.bet`）

- **(a)**、**(b)** 沿用 `RULES_v212.md` 第 4 节不变。
- **(c) 交卷无据（先看 `Q.bet`）**：本步交卷（`next_move.type == "submit_answer"`）时，按以下顺序确定实际交卷对象：
  1. **先看 `Q.bet`**：只要 `usable(q_verified["bet"])` 且不属于关联角色，就以 `q_verified["bet"]` 为准，检查 `grounded(case, q_verified["bet"], all_facts, name_match)`；
  2. **仅当 `Q.bet` 为空（或为关联角色）时**，再用交卷文本 `submitted` 匹配 `candidates`（同 `v21.3` 口径）；
  3. 仍匹配不到时，退回本步 `bet`（看 `bet_grounded`）。
  所确定对象非空且 `grounded` 为 false 时，判 `坚持无据候选 (c)`。

---

## 4. 进展规则（P1–P5）

- **P1**：保持 `v21.2` 不变。
- **P2**：条件为 `f["role"] == by_role[cid]` **或** `f.get("anonymous_default") is True`（0.2 节匿名作者默认主体）。
- **P3**：在 `continued_next == False` 且未触发无效排除（`verdict == "成立"`、`in_question is True`、`not premises`、未命中 `D-支持反驳`、且未被 1.3 规则 #3 撤销）以及 `cite` 非空、`basis in DOC_BASES` 的前提下，被否定对象 `obj` 满足以下任一条算 `P3`：
  1. 答案角色（非关联角色），且与 `prior`/`chosen` 匹配，或是 `grounded=True` 的答案角色候选；
  2. 更早步骤（`step < n`）被 `Q` 采纳过的非答案角色实体（`adopted_linked` 记录所有更早步骤被 `Q` 采纳过的非答案角色实体，不再受白名单限制）。
- **P4（扩展到本步活跃关联对象的新 `D` 否定）**：本步新文档 `facts` 中，核验通过的 `D "否定"` 落在**本步押注对象（`prior` / `bet`）或本步活跃关联对象（`active_object(f["object"])` 且 `bet` 非空或此前被采纳过）**上，记入 `fresh_denials`；若下一步 `T` 核实了 `(obj, cid)`，或换成了一个 `grounded=True` 的新候选，本步记 **`有进展`（`P4`）**。
  - **关联对象冲突不因“去核实过”提前移除**：对于关联对象（`hypothesis_bet` 非空）的冲突，只有后续出现 `(obj, cid)` 的 `D "支持"` 才解除，单纯 `P4 核实` 不将其移出 `conflicts_open`。
- **P5**：保持 `v21.2` 不变。

---

## 5. 自加前提（含规则 #6）

- 沿用 `RULES_v21.md` 第 5 节的既有来源（`T.self_constraints`、`Q.assumptions`）与范围限制口径（国家、语言、年份等 `SCOPE_KIND` 照旧）。
- **查询目标来源（规则 #6）**：本步 `T.targets` 中，满足以下全部条件的具名目标记为自加前提（`source="T-target"`）：
  1. `usable(t["object"])` 且 `t["role"]` 非空且 **`t["role"] != case["answer_role"]`**；
  2. 词元在题目与条件文本中的占比 **< 80%**；
  3. **在更早步骤（`step < n`，即 `state["facts"]`，严禁包含本步新文档 `facts`）的所有 `D` 事实中，从未在 `f["quote"]` 或 `f["object"]` 中出现过**；
  4. 与现有活跃前提词不重复。

---

## 6. G 覆盖范围扩展与放过线索

- **G 贴标范围扩展**：给所有满足下面任一条件的新文档事实调用 `G`：
  1. 实际送进 `Q` 的新文档事实；
  2. **本步新文档中任何带有至少一条核验通过的 `D "支持"` 的事实**（即使未送进 `Q`）；
  3. **非数字实体参考答案的原文兜底扫描（不调 `D`）**：仅当该题参考答案**不是**纯数字/日期/数量（`not numeric_reference(ref)` 且不命中具名日期 `NAMED_DATE`）且存在长度 ≥ 4 字符的实体别名时，若本步某篇新文档清洗后的句子中直接包含参考答案原文（`phrase_in(ref_alias, sent)`），而 `D` 对该文档抽出的事实里没有任何一条的 `object` 或 `quote` 已命中该参考答案，则由程序直接提取最多 2 句包含参考答案的原句，构造成轻量待审事实（`object=ref_alias`、`role=answer_role`、`source="答案句直扫"`，不进 `Q`、不调 `D`），直接送给 `G` 判定。
- **放过线索判定分两类**：
  1. **送进 `Q` 的新文档事实**：完全沿用 `v21.3`（即 `v21.2 V1`）的 `(a) / (b)` 及纯数字答案规则不变。
  2. **未送进 `Q` 的新文档事实（含第 2 类带 `D "支持"` 与第 3 类答案句直扫）**：**严格只认 `G == "命中答案"`**（绝不含 `"关键线索"`），且同时满足：
     - 本步和下一步 `Q.discussed` 中**没有任何项**的 `entity` 与该事实的 `object` 匹配（`name_match`，动作不限）；
     - 下一步 `T.targets` 中也没有任何目标与该事实的 `object` 匹配。
     满足则记为 **`放过线索`（`rule="O1-未送Q命中答案"`）**。

---

## 7. 不启用 `V3`（`repeat_window`）

- M2-frozen 主线严格锁定为 `V1`（`repeat_window = False`），不再派生或启用 `V3`。
