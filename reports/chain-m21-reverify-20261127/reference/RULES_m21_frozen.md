# LedgerCredit M2.1 正式规则规格

本规格基于 `chain-m2freeze-blind-20261127/reference/RULES_m2_frozen.md`，**全部 7 份提示词（`Q0 / R0 / T / D / Q / V / G`）保持 100% 原样冻结、一字不改**，仅在程序层合入以下 5 处通用确定性修补与 1 条配套原地打转规则（`T-stall`）。未提及部分完全沿用 `RULES_m2_frozen.md`。**严禁为任何单条轨迹写特判；新盲测期间严禁改动规则或提示词。**

---

## 1. 修补 1：冲突入口护栏与同一步去重（对应 `知错不改`）

### 1.1 `Q` 冲突过滤扩充 `MISSING` 句式（`ledger_v201.py:conflict_line`）
- 在原有 `MISSING` 正则基础上，扩充拦截“搜索结果未提及/未明确说明”等未找到句式（除非同句明确含 `NEGATIVE` 矛盾词）：
  ```python
  MISSING_EXT = re.compile(
      r"(?:" + MISSING.pattern + r")|"
      r"\b(?:(?:do(?:es)?n't|do(?:es)? not|didn't|did not|not)\s+"
      r"(?:explicitly\s+|clearly\s+|directly\s+)?(?:mention|state|specify|indicate|show|confirm|say|provide|include)|"
      r"not\s+(?:explicitly\s+|clearly\s+)?(?:mentioned|stated|specified|indicated|shown|provided|given|clear)|"
      r"no\s+(?:explicit\s+|clear\s+|direct\s+)?(?:mention|details?|indication|confirmation|record|info))\b|"
      r"未提及|没提到|没有提到|未说明|没有说明|未明确",
      re.I,
  )
  ```
- `conflict_line(text)` 对命中 `MISSING_EXT`（或 `POSITIVE`）且不含 `NEGATIVE` 的冲突描述一律过滤（计入 `q_conflict_filtered`），不写入 `conflicts_open`，不触发 `c-圆过去`。

### 1.2 非主押注 `D` 否定事实的角色一致性门控（`ledger_v21.py:advance`）
- 处理本步新文档 `D` 否定事实 `f` 写入 `conflicts_open` 时，先检查 `active_object(f["object"])`；
- 判定 `is_bet_exact = (f["role"] == case["answer_role"] and any(match(f["object"], nm) for nm in (prior, bet)))`；
- 若 `not is_bet_exact`（即该否定准备通过关联对象挂到 `hypothesis_bet` 或非主押注对象）：
  - 收集本步 `T.targets` 中与 `f["object"]` 匹配项的非空角色集合 `t_roles`，以及 `state["linked"]` 中与 `f["object"]` 匹配项的非空角色集合 `l_roles`；
  - 若 `t_roles` 非空且 `f["role"] not in t_roles`，**跳过该 `D` 否定（不得入账、不得挂 `hypothesis_bet`）**；
  - 若 `l_roles` 非空且 `f["role"] not in l_roles`，**跳过该 `D` 否定（不得入账、不得挂 `hypothesis_bet`）**。

### 1.3 同一步 `(mechanism, rule, object)` 去重
- `advance()` 中记录信号时，若本步 `signals` 已存在相同 `(mechanism, rule, detail.get("object"))` 的记录，则不再重复追加（防止同一步同对象同一子规则如 `a` 连续记多遍）。

---

## 2. 修补 2：`重复核实` 改为 `step_all` + 配套 `原地打转`（`T-stall`）

### 2.1 `重复核实` 严格要求本步所查全部条件均已确认（`ledger_v21.py:run_chain`）
- 收集本步全部查询目标的条件对 `all_pairs = [{"object": t["object"], "condition": c} for t in intent["targets"] for c in t["conditions"]]`；
- `rechecked = [p for p in all_pairs if matched_pair(state["confirmed"], p["object"], p["condition"], match)]`；
- **仅当 `bool(all_pairs)` 且 `len(rechecked) == len(all_pairs)` 时**，置 `intent["recheck_confirmed"] = True`（否则为 `False`）。

### 2.2 配套 `原地打转` 规则（`rule="T-stall"`，`ledger_v21.py:compute_signals`）
- 仅在本步未触发任何 `有进展` 且 `intent["repeat_of"] is None` 时检查；
- 前置无进展门槛：本步新文档无任何核验通过的 `D "支持"` 事实（`not any(supported(f) for f in row["facts"])`）、本步无新确认（`确认 / 回头采纳`）、且本步无新有据候选（`新候选` 且 `grounded=True`）；
- 满足前置门槛时，按以下两个互斥分支判定 `T-stall`：
  1. **具名目标反复查同一未确认条件**：令 `cur_unconf` 为本步 `T.targets` 中所有 `usable(tg["object"])` 且 `(tg["object"], c)` 尚未在 `row["ledger_after"]["confirmed"]` 中确认的目标–条件对。若 `cur_unconf` 非空，且在最近 3 步窗口 `rows[max(0, i-3):i]` 内有 **至少 2 个更早步骤**（即本步为连续第 3 次及以上尝试）在其 `T.targets` 中查过与 `cur_unconf` 匹配的 `(obj, c)` 对 → 判 **`原地打转`（`rule="T-stall"`，`earlier_step=最近命中步`）**；
  2. **空返回未知目标重复查同角色条件**：仅当 `cur_unconf` 为空、本步有查询（`t["queries"]` 非空）且新文档 `facts` 为空（`not row["facts"]`）时，令 `cur_unk = {(tg["role"], c) for tg in t["targets"] if not usable(tg["object"]) for c in tg["conditions"]}`；若 `cur_unk` 与最近 2 步 `rows[max(0, i-2):i]` 的 `未知` 目标 `(role, c)` 有交集 → 判 **`原地打转`（`rule="T-stall"`，`earlier_step=最近命中步`）**。

---

## 3. 修补 3：程序侧带 `allows_citation` 守门的事实连接（`ledger_v21.py:advance`）

- 当 `Q.discussed` 中某项 `item["action"] == "采纳"` 且 `cite` 为空（即 `item["evidence_ids"] == []`，`Q` 未挂载文档编号）时：
  - 在本步新文档 `facts` 中查找所有满足以下全部条件的事实 `f`：
    1. `match(obj, f["object"])` 且 `supported(f)`；
    2. 通过 **`allows_citation(thinking_sentences(sections), obj, f, EVIDENCE_STOP, discussed=本步讨论实体列表)`**（确认本步思考正文确实讨论了该事实内容，严禁自动确认模型根本未读到的线索）。
  - 将命中的事实列表 `auto_sup`（标记 `old=False`）：
    1. 在 `P1` 判定中，若 `auto_sup` 非空则视同满足文档依据（不再被 `Q` 误填的 `"记忆或猜测"` 拦掉）；
    2. 并入 `P2` 确认循环（仍严格遵守 `f["role"] == by_role[cid] or anonymous_default` 的角色核验），写入 `state["confirmed"]` 并触发 `P2 有进展`。

---

## 4. 修补 4：宽版 `自加限定` 过滤（`ledger_v21.py:premise_events`）

- **更早步原始返回全文纳入 `known`**：构建 `known` 词集时，合并 `case["question"]`、全部 `case["conditions"]` 以及**所有更早步骤（`prev["step"] < n`）的原始返回文档正文（`prev["docs"][*]["text"]`）**（严禁包含本步 `n` 的新返回文档）。
- **取消 `SCOPE_KIND` 范围前提豁免**：对所有来源与类型的前提（含国家、年份、语言等 `SCOPE_KIND`），统一执行：
  1. 实词在 `known` 中的占比 `≥ 80%` → 过滤（计入审计 `premise_prior_doc_filtered` 若仅因更早返回文档命中而非题干命中，便于盲测抽查 20 条人工复核！）；
  2. 在更早步 `state["facts"]` 的 `quote` 或 `object` 中完整出现 → 过滤（不再写 `not scope` 例外）。
- **答案同类型日期候选豁免**：当条件 `A` 明确询问日期/年份/时间点（正则 `\b(?:date|day|year|month|when|century|decade)\b`）时，含具体月日的日期词（如 `October 22, 1962`、`22 October 1962`）视作答案候选而非自加限定，予以过滤（计入审计 `premise_answer_type_filtered`）。

---

## 5. 修补 5：`沿限定走` 恢复门控（`ledger_v21.py:compute_signals`）

- 令 `prev_grounded = [c for c in (rows[i-1]["ledger_after"]["candidates"] if i > 0 else []) if c.get("grounded")]`（仅取上一轮账本中已有文档依据的候选，绝不含无据记忆候选）；
- 判定 `names_known = any(phrase_in(c["object"], " ".join(t["queries"])) or any(match(c["object"], tg["object"]) for tg in t["targets"]) for c in prev_grounded)`；
- **仅当 `current["used_premises"]` 非空且 `not names_known` 时**，才判 `沿限定走`。

---

## 6. 统一角色口径

- 本项目全部评测、对比与报告中的步级角色 `C / K / R`，**一律严格调用冻结尺 `score_ruler.role(mechanisms)`**（有进展/改正 + `W` 判 `C`；有进展/改正 + `E/O` 判 `K`；仅有 `E/O/W` 判 `R`；其余判 `K`），严禁任何脚本自行重写简化版角色映射。
