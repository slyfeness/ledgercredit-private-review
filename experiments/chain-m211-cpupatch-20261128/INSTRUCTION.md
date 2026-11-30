# LedgerCredit M2.1.1 纯 CPU 封版补丁与 160 条全量复放指令

- **任务代号**：`chain-m211-cpupatch-20261128`
- **基线版本**：`review/chain-m21-reverify-20261127`（commit `6f4c525e7efacf92ec976fb0dd2495bd3407e398`，目录 `C:\Users\24413\.codex\chain-m21-reverify-20261127\`）
- **运行约束（硬性红线）**：
  1. **纯 CPU 执行，零 GPU 请求**：严禁启动或切换 `vLLM` / `Qwen3.5-27B`，严禁触碰当前常驻 4 端口 `gpt-oss-120b` 服务，严禁调用任何在线模型接口（`model_requests == 0`）。
  2. **7 份冻结提示词零改动**：复用并校验 `FROZEN_PROMPT_SHA256SUMS` 与原 7 份提示词 SHA-256 完全一致。
  3. **官方冻结尺与 V31 盲封分类表零改动**：复用 `reference/score_ruler.py`、`V31_THREE_TIER_MAP.json`（SHA-256 `ef1f76f551fed75e3c8cfa8e9dceb4eeaf0b13f16d084cd48c48e243b0c05f4c`）及对应 `V31_A_LABEL_INVENTORY.{md,json}`，原样校验 SHA-256。
  4. **数据口径正式声明**：原 50 条盲测集（`blind50_run`）已用于本轮定位与修复 4 项 bug，**即日起正式并入开发集（命名为 `dev50_new`，与 `old50`、`prior60` 合计 160 条开发轨迹），报告与代码中严禁再称其为盲测**。`Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/` 及所有测试集划分全程严禁访问。

---

## 一、四项纯 CPU 程序层修复（精确规范，均已全量 160 条 CPU 压测验证零退化）

所有改动仅涉及 `ledger_v21.py`、`rules_v212.py` 及调用 `finish_pipeline` 的复放入口脚本，不引入新配置开关或新 Judge 调用。

### 修复 1：阻止不相干路人实体挂到当前押注名下（`ledger_v21.py` · `advance()`）

包含三处紧密相关的程序层防泄漏修复（修复 `BCP/790__rep3`、`SAGE/sage_train_2_00286__rep4` [06 s8/s10]、`SAGE/sage_train_2_03866__rep4`、`DSW/2062...__rep6`）：

1. **已正式排除实体优先退出 `conflict_scope`**：
   - 将 `if m21 and formal_rejection(obj): return None` 提前到 `conflict_scope(obj, role, *, q_action=None)` 的 `if revised:` 开头（进入 `behavioral` 的 `hypothesis_bet` 分支之前），避免已正式排除的干扰实体（如 `03866` 的 `David Bruce`、`2062` 的 `The Corrs`）被挂到当前 `bet`。
2. **`Q` 明确否定且非当前押注的实体不挂 `hypothesis_bet`**：
   - `conflict_scope` 增加关键字参数 `q_action=None`；`Q` 冲突遍历调用时传入 `q_action=item["action"]`（`pending_conflicts` 保持默认 `None`，确保“口头否定但下一步继续查”仍照常建冲突）。
   - 仅在 `hypothesis_bet` 分支准备返回 `{"hypothesis_bet": bet}` 之前检查：`if m21 and q_action == "否定" and not match(obj, bet): return None`。
   - **重要边界**：不得在进入 `answer_role` 自身冲突分支（`return {}`）前拦截 `q_action == "否定"`，以保持 `BCP10/301 s7/s9`（`bet=None` 时 `Meghan Markle` 自身冲突）零退化。
3. **同步已有支持或已确认的条件不新开 `D` 冲突**：
   - 在 `for f in facts:` 遍历 `l["effect"] == "否定"` 新开 `D` 冲突前，检查：
     ```python
     same_step_sup = (m21 and (
         matched_pair(state["confirmed"], f["object"], l["id"], match) or
         any(match(f["object"], f2["object"]) and
             any(l2["id"] == l["id"] and l2["effect"] == "支持" for l2 in f2["conditions"])
             for f2 in facts)))
     ```
   - 若 `same_step_sup` 为真，跳过 `conflict(..., "D", ...)`（仍保留 `fresh_denials` 逻辑不动）。修复 `00286 s7`（`06 s8/s10`）：同步 `7.1.1` 否认同名美式橄榄球手 `Hector Gray` 而 `7.5.1` 已支持并确认战俘 `Hector Bertram Gray` 的 `c4`。

### 修复 2：收紧 `name_match` 长标题非连续子集误判（`rules_v212.py` · `name_match()`）

```python
def name_match(a, b):
    if base.same(a, b):
        return True
    left = set(base.words(a)) - GENERIC_NAME
    right = set(base.words(b)) - GENERIC_NAME
    if not (left and right and (left <= right or right <= left)):
        return False
    if base.phrase_in(a, b) or base.phrase_in(b, a):
        return True
    small, big = (left, right) if len(left) <= len(right) else (right, left)
    return len(small) * 2 >= len(big)
```

- **设计说明**：保留所有连续短语包含（`phrase_in`，防止破坏诸如 `"creatine"` 命中长标题导致 `rejected_history` 去重失效而新增未缓存 V 请求）；对非连续词集子集匹配要求短侧有效词数至少占长侧一半（`len(small) * 2 >= len(big)`），精准拦截 `Practical Ethics`（2 词）误撞 `A Practical Approach to Journalism Ethics`（6 词）（修复 `07718__rep7 s8`）。

### 修复 3：正确答案原文出现在本步或下一步思考或交卷文本时，免判「放过线索」（`rules_v212.py` & `ledger_v21.py`）

1. **新增 `answer_seen` 判定函数**：
   - 将 `references`（`scope -> reference_value(...)`）传入 `finish_pipeline(..., references=None)` 与 `compute_signals(..., ref=None)`。
   - 当 `ref` 非空且 `not numeric_reference(ref)` 时，提取有效文本别名：`aliases = [a.strip() for a in (ref if isinstance(ref, list) else [ref]) if isinstance(a, str) and len(a.strip()) >= 4 and any(ch.isalpha() for ch in a)]`。
   - 拼接本步与下一步的 `row["_v21"]["thought"]` 与 `row["_v21"]["submitted"]` 文本，若任一别名满足 `phrase_in(a, joined)`，则 `answer_seen = True`。
2. **新增 `missing_cue(..., include_answer_cond=True)` 参数**（`rules_v212.py`）：
   - 当 `include_answer_cond=False` 时，`support` 仅取 `c["effect"] == "支持" and c["id"] != "A"`（不把 `"A"` 题面问法文本混入 `terms`）。
3. **`O1` 与 `O1-未送Q命中答案` 豁免逻辑**（`ledger_v21.py`）：
   - `O1-未送Q命中答案`（`unoffered`）：若 `m21 and answer_seen`，直接跳过。
   - `O1`（`missed_facts`）：
     - 若 `m21 and answer_seen`：跳过未采纳/未检索分支（`elif`）；对已采纳对象的未引用事实，仅当**本步自有思考** `row["_v21"]["thought"]` 触发 `missing_cue(f, row["_v21"]["thought"], condition_text, EVIDENCE_STOP, include_answer_cond=False)` 时才判漏。
     - 若 `not answer_seen`：保持 M2.1 原逻辑不变。
   - **已验证效果**：`08 s1`（`DSW/4722...__rep6 s1` a/b 两遍）均从 `R:['放过线索']` 修复为 `K:[]`；同时完整保留 `BCP10/18 s2`（本步自有思考显式漏读 `radio/financial` 引文），维持理想链 `85/106` 零退化，并使 V31 `C 差` 未取整下界由 `24.9694 pp` 升至 `26.0870 pp`。

### 修复 4：`P5` 收紧（`ledger_v21.py` · `compute_signals()`）

在 `m21` 开启时，将原 `P5` 判断替换为如下严格条件（修复 `01 s16` 即 `BCP/436__rep5 s16` 空搜步误判 `C`，并消除 `DSW/4722__rep6 s10` 两遍不一致）：

1. 仍需满足基础前提：`a["action"] == "采纳"`、`a["basis"] == "以前结果"`、`not match(a["entity"], current["prior_bet"])`。
2. 仅检查本步与下一步中**确实有交卷文本**的步骤 `sr`（`bool(sr["_v21"]["submitted"])`），且满足 `submitted_entity(a["entity"], [sr], match)`。
3. 对该交卷步 `sr` 进一步校验：
   - **当 `sr["bet"] is None`（押注为空）**：交卷文本 `sub_text = " ".join(s["text"] for s in sr["_v21"]["submitted"])` 必须能匹配到 `sr["ledger_after"]["candidates"]` 中至少一个 `c["grounded"] is True` 的候选 `c`（`phrase_in(c["object"], sub_text) or match(c["object"], sub_text)`），且存在这样的 `c` 满足 `match(a["entity"], c["object"])` 及 `not match(c["object"], current["prior_bet"])`。
   - **当 `sr["bet"] is not None`（押注非空）**：取 `sub_obj, sub_backed = sr["_v21"].get("submitted_grounding", (sr["bet"], sr["bet_grounded"]))`，要求 `bool(sub_obj and sub_backed)`、`not match(sub_obj, current["prior_bet"])` 且 `match(a["entity"], sub_obj)`。

---

## 二、执行步骤与单测要求

1. **工作目录**：在 `C:\Users\24413\.codex\chain-m211-cpupatch-20261128\` 下建立独立代码副本（从 `chain-m21-reverify-20261127/code/` 复制，严禁原地篡改旧目录回执与报告）。
2. **新增专项单测**（在 `test_m21.py` 或新增 `test_m211.py` 中，连同原有 76 项全部运行通过）：
   - 修复 1a：已正式排除实体（`formal_rejection=True`）不挂 `hypothesis_bet`；
   - 修复 1b：`Q` 明确否定（`action="否定"`）的非押注路人实体不挂 `hypothesis_bet`，而 `bet=None` 时的答案角色自身冲突及 `pending_conflicts`（继续查）保持原行为；
   - 修复 1c：同步已有 `支持` / `confirmed` 条件时不新开 `D` 冲突；
   - 修复 2：`name_match("Practical Ethics", "A Practical Approach to Journalism Ethics") is False`，同时 `name_match("creatine", "Creatine supplementation: A potential adjunct therapy...") is True`；
   - 修复 3：`answer_seen=True` 时免除未采纳分支及跨步 `"A"` 触发的 `missing_cue`（模拟 `08 s1`），但保留本步引文直接 `missing_cue`（模拟 `BCP10/18 s2`），且纯数字参考答案不触发 `answer_seen`；
   - 修复 4：`P5` 在无交卷、交卷对象无依据、与 `prior_bet` 相同、或 `bet=None` 且交卷文本未命中 `grounded` 候选（模拟 `01 s16`）时均不触发，在满足全部条件时正确触发。
3. **三批固定回执全量 CPU 复放（每批跑两遍并断言 0 复放差异、0 模型请求）**：
   - `old50`：100 遍 / 1,126 步（源 `chain-m2freeze-blind-20261127/freeze_run`）
   - `prior60`：78 遍 / 759 步（源 `chain-m2freeze-blind-20261127/blind_run`）
   - `dev50_new`（原 `blind50`）：68 遍 / 679 步（源 `chain-m21-reverify-20261127/blind50_run`）

---

## 三、验收标准与报告格式

### A. 硬性验收门禁（开发 110 条零退化，全部 ≥ M2.1）

| 验收项 | 门槛 |
|---|---|
| 单测 | 原有 76 项 + 新增 M2.1.1 单测全部通过 |
| 复放一致性 | `old50` / `prior60` / `dev50_new` 共 246 遍 `model_requests == 0`、`inconsistencies == 0` |
| 冻结尺 · 理想 10 条 | `≥ 85/106`（留出 `≥ 29/35`，`C↔R = 0`，双遍 `≥ 103/106`） |
| 冻结尺 · V31 | `绕过判 R ≥ 14/23`、`重做判 R ≤ 16/45`、`R 差下界 ≥ 3 pp`、`C 差下界 ≥ 25 pp`（同时打印未取整下界，核验 `C 差 > 25.0 pp`） |
| V31 盲封三档 | `main`、`variant_1_m10_negative`、`variant_2_m6_boundary` 相对 M2.1 零退化 |
| 原 60 条重点检查 | `68__rep6` a/b 两遍 `s5–s10` 全部维持 `R`；官方角色一致率 `≥ 169/178` |

### B. `dev50_new`（原 50 条）如实报告（不设通过门槛）

全部按官方 `score_ruler.role()` 口径统计，并分别列出 **全部 50 条**、**原未见 40 条（BCP 20 + SAGE 20）**、**DSW 同题 10 条** 与 **M2.1 对比**：
1. 答对 vs 答错/未交卷 R 占比及官方 R 差（pp）；
2. 「知错不改」对错轨每百步频率及错减对差值；
3. 18 条双遍角色一致率、本步新增确认一致率、累计核心一致率，及翻转类型明细（`C↔K`、`K↔R`、`C↔R`）；
4. 8 个定点修复验证步的 M2.1 → M2.1.1 角色与机制对照表：`BCP/790__rep3 s3`、`SAGE/sage_train_2_00286__rep4 s8/s10`、`SAGE/sage_train_2_03866__rep4 s3`、`DSW/2062...__rep6 s8`、`SAGE/sage_train_2_07718__rep7 s8`、`DSW/4722...__rep6 s1 (a/b)`、`BCP/436__rep5 s16`。
5. **显著位置写入数据口径声明**：明确说明 `dev50_new`（50 条）已用于发现和修复本轮 4 项问题，即日起正式归入开发集（合计 160 条），不再称为盲测；下一次独立检验交由 M3 小规模 RL 及后续另抽新轨迹完成。
6. **并入已知局限清单**：将同目录下的 `M211_FREEZE_AND_M3_LIMITATIONS.md` 全文摘要或链接附入最终 `REPORT.md`，作为 M3 启动基线文档。

---

## 四、Git 交付规范

- 推送到私有审查仓库 `https://github.com/slyfeness/ledgercredit-private-review` 的新建分支 **`review/chain-m211-cpupatch-20261128`**。
- 严禁修改 `main`，严禁 force-push，严禁改写历史提交。
- 推送内容包含：`REPORT.md`、`M211_FREEZE_AND_M3_LIMITATIONS.md`、`STAGE1_GATE.json`、`DEV50_NEW_COMPARISON.json`、`TEST_RESULTS.txt`、`CODE_SHA256SUMS`、`FROZEN_PROMPT_SHA256SUMS` 与更新后的 `code/`。
- 完成后返回私有分支名、远端完整 commit hash、`REPORT.md` 链接及验收汇总表。
