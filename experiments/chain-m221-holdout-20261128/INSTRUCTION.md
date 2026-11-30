# LedgerCredit M2.2.1 三项通用修复与独立留出集 50 条盲审指令

- **任务代号**：`chain-m221-holdout-20261128`
- **基线提交**：`review/chain-m22-groundtruth-20261128`（远端 commit `20cf9351710421d08f987e1ab9ec49498452f413`，本地目录 `C:\Users\24413\.codex\chain-m22-groundtruth-20261128\`）
- **背景与决策**：
  - M2.2 阶段 1 在 160 条设计集上的泛化指标大幅提升（`V31` 必需型误罚减半至 `2/20 = 10%`、`C 差` 未取整 95% 下界升至 `30.2579 pp`、`C↔R 判反 = 0`、`dev50_new` `R 差` 升至 `+20.93 pp` 且「知错不改」错减对首次翻正），但诊断发现 2 个影响全 160 条的通用代码 Bug 与 1 处冲突关闭边界漏洞。
  - 用户与 Claude 共同拍板：**只修以下 3 项共性通用规则（严禁针对理想链 10 条打特例补丁），不追旧理想链 `80/106` 门禁，纯 CPU 复放确认 160 条无退化后，直接进入阶段 2 跑 50 条全新独立留出集并导出三份盲审包（机制精度、20 条 `P` 判定精度、10 条盲标召回并单列三类走错路召回）。**
- **服务与安全红线**：
  1. 阶段 0 与阶段 1 全程 **纯 CPU、0 GPU、0 在线模型请求**（阶段 1 直接复用 M2.2 已冻结的 160 条 `Q`、`P` 与 `Q0/R0/T/D/G` 回执）。
  2. 阶段 2 使用 4 × `Qwen3.5-27B` BF16 TP=1 32K（`temperature=0`，`enable_thinking=false`），完全停用 `V`（`V` 调用严格为 0）。退出时**无论成败必须无条件恢复原 4 端口 `gpt-oss-120b` 并通过 4/4 冒烟校验**（同时修好上次 M2.2 交接回执脚本的语法问题，避免退回人工补救作业）。
  3. 严禁触碰任何留出测试集（`bcp_test 166`、`sage_test 1800`、`dsw_test 377`；`Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/DeepSearchWorld/` 全程零访问）。
  4. 严禁修改旧目录回执与报告；所有新产物写入 `C:\Users\24413\.codex\chain-m221-holdout-20261128\`（远端集群对应独立工作目录 `chain-m221-holdout-20261128`）。

---

## 一、冻结提示词与核心参考文件（全部原样复用，零改动）

本目录 `reference/` 中的全部 7 份提示词与 `score_ruler.py` 均与 M2.2 字节完全一致（以 `SHA256SUMS` 校验）：
- `Q0`、`R0`、`T`、`D`、`G`（原 M2 冻结提示词）
- `Q`（`prompt_v22_Q.txt`）、`P`（`prompt_v22_P.txt`）
- **`V` 彻底停用（逻辑与在线请求数均为 0）**

---

## 二、三项通用程序修复规范（仅改 `rules_m22.py` 与 `ledger_v21.py`）

### 修复 1：`无效排除` 恢复通用“已排除对象去重”（消除 39.5% 重复报错）
- 在 `ledger_v21.py` 的 `if m22:` 否定处理分支最前（检查 `continued_next` 之前）恢复通用去重逻辑：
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
- 若 `old_record` 存在但本次携带了**新证据**（`cited_ids - past_ids` 非空），完成常规判定后合并更新 `old_record["evidence_ids"] = sorted(past_ids | cited_ids)`，不重复追加 `state["rejected"]` 或重复新建 `rejected_history` 记录。

### 修复 2：`valid_conflict` 改为整段思考匹配并补齐 `neither / nor`
- 在 `rules_m22.py`：
  1. `CONFLICT_CUE` 补齐标准否定词 `neither|nor`（位于 `not|no|never|neither|nor|...`）。
  2. `valid_conflict(quote, segments, *, full_text=None)` 升级：
     - 保留 `CONFLICT_CUE` 校验与 `MISSING_EXT and not NEGATIVE` 过滤；
     - 文本归属校验满足以下任一即通过：
       1. `full_text` 非空且 `phrase in base.norm(full_text) or base.phrase_in(quote, full_text)`（精确覆盖跨多句原样摘引，且不放行跨段落散词拼凑）；
       2. 在单句 `segments` 或相邻两句窗口 `[f"{a} {b}" for a, b in zip(segments, segments[1:])]` 中满足 `phrase in base.norm(s) or base.phrase_in(quote, s) or token_overlap(quote, s, 0.75)`。
- 在 `ledger_v21.py` 的 `check_q` 调用处传入完整思考/交卷拼接文本：`full_text=" ".join(locations.values())`。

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
- 语义：当关联对象 `c["object"]` 被放弃，但它所挂靠的 `hypothesis_bet`（`parent`）仍在被押（`match(parent, bet)`）或正在本步被拿去交卷（`parent_submitted`）时，该冲突**不关闭**；只有当 `parent` 本身被放弃或押注切换离开 `parent`（且未交卷 `parent`）时，才关闭为 `"关联押注已放弃"`。
- 保持 `conflict_scope` 里的路人否定保护不变（不破坏 `prior60/68__rep6` 等已验证边界）。

---

## 三、分阶段执行流程

### 阶段 0：纯 CPU 代码更新与单元测试（占卡前必须全绿）
- 基于 M2.2 代码（`20cf9351710421d08f987e1ab9ec49498452f413`）落盘上述 3 项通用修复，并按阶段 2 要求扩展 `m22_audit.py`（新增 20 条 `P` 盲审导出与 10 条盲标召回核分脚本 `score_recall.py`）。
- 新增单元测试覆盖：
  1. 重复否定同一已排除对象（无新证据不重复报 `无效排除`；有新证据合并 `evidence_ids`）；
  2. `valid_conflict` 跨两句摘引通过、`neither/nor` 否定词通过、散词拼凑不通过、`MISSING_EXT` 仍被拦截；
  3. 关联对象被放弃但挂靠 `hypothesis_bet` 仍在押注或交卷时冲突保持开放，切换离开或放弃 `hypothesis_bet` 后关闭；
  4. 20 条 `P` 盲审导出与 `score_p_audit.py` 验算、10 条盲标 `BLIND_RAW_10` 零泄露校验与 `score_recall.py` 单列 `知错不改 / 坚持无据候选 / 沿限定走` 召回校验。
- 全量单元测试 100% 通过后才进入阶段 1。

### 阶段 1：160 条设计集纯 CPU 复放核验（0 GPU / 0 模型请求）
- 直接复用 M2.2 已冻结的 160 条（246 遍、2,564 步）`Q0/R0/T/D/G` 以及 M2.2 阶段 1 的 `Q`（2,428 次）与 `P`（392 次）回执，在纯 CPU 上用 M2.2.1 规则完整重算并做两轮逐字段复放校验（`inconsistencies == 0`，在线模型请求数严格为 `0`，`V == 0`）。
  - 注意：因修复 1–3 可能改变步间 `conflicts_open` / `rejected`，阶段 1 复放直接静态复用 M2.2 已落盘的每步 `calls["Q"]`（与 M2.1.1 CPU 补丁复用方式一致）及确定性缓存 `P` 回执，不在设计集上重花 GPU；阶段 2 全新 50 条留出集则 100% 在线实时运行完整 M2.2.1。
- **阶段 1 放行门禁（已按决策调整：不追理想链 80/106）**：
  - `C↔R 判反 ≤ 3`；
  - `V31` 官方冻结尺未取整 `C 差` 95% 下界 `≥ 10 pp`（并完整输出三档及两敏感性变体）；
  - 160 条纯 CPU 两轮复放 `inconsistencies == 0`、`model_requests == 0`、`V == 0`；
  - 透明报告理想链 10 条总角色分、内部留出分、双遍一致率，以及全部 10 项机制（特别是 `知错不改 / 坚持无据候选 / 沿限定走` 与 `无效排除`）的命中/漏检/多报对比，以及 `dev50_new` 错对 `R 差` 与各机制频率差、`prior60` 双遍一致性（含 `68__rep6` 第 5–10 步）。
  - 若 `audit/judgments.tsv` 已放置于指令目录 `audit/` 下，同步跑 271 处参考复算（标注仅供参考）。
- 以上门禁通过即**直接放行进入阶段 2**。

### 阶段 2：全新 50 条独立留出集完整盲跑与三份盲审包导出
- **队列构建（`m22_cohort.py`，`seed = 20261129`）**：
  - 从训练池抽取 **50 条从未用过的全新轨迹**：**`BCP 20`（20 道未见题）+ `SAGE 20`（20 道未见题）+ `DSW 10`（从 9 道训练题中抽未用过的新种子）**；
  - **六项防泄漏硬断言全部为 0 重叠**：排除 `old50 (50)`、`prior60 (60)`、`dev50_new (50)`、`bcp_test (166)`、`sage_test (1800)`、`dsw_test (377)`；DSW 测试目录全程零访问；
  - 4 × `Qwen3.5-27B` BF16 TP=1 32K（`temperature=0`，`enable_thinking=false`）完整在线跑完 50 条 `a` 遍 + 12 条 `b` 遍（共 62 遍，含 `Q0/R0/T/D/Q/P/G`，**`V = 0`**），各环节兜底率 `< 0.5%`，结束后做纯 CPU 精确复放 `inconsistencies == 0`。
- **导出三份独立盲审包供 Claude 人工验收**：
  1. **`holdout50_precision_audit/`（机制准确率盲审）**：
     - 在 50 条 `a` 遍上按机制分层盲抽——**每个机制抽 15 处，不足 15 处全取**；
     - 含 `EXAMPLES.json`、`SAMPLE_COUNTS.json`、空白 `judgments.tsv`、按轨迹成簇重抽 2,000 次 95% 区间的 `bootstrap.py`、`README.md`；
     - 验收门槛：走错路组 / 排除组 / 遗漏组 `≥ 70%`，原地打转组 `≥ 85%`，有进展组 `≥ 75%`。
  2. **`holdout50_p_audit/`（新增：`P` 判定准确率 20 条盲审）**：
     - 从 50 条留出集产生的所有唯一 `P` 调用中分层随机抽取 **20 条**（`seed = 20261129`，按 `verdict` ∈ `{一致, 不一致, 说不清}` 与数据集 `BCP / SAGE / DSW` 尽量均衡抽样，总数不足 20 条则全取）；
     - 导出 `P_EXAMPLES.json`（每条含 `p_id`、`dataset`、`trajectory_id`、`step`、`question`、`conditions`、`reference_answer`、`premise` 完整字段、`p_verdict`、`p_reason`）、空白 `p_judgments.tsv`（列：`p_id`、`correct`（`1/0`）、`expected_verdict`、`reason`）、`score_p_audit.py`（自动汇总总准确率、按 `verdict` 分层准确率及 Wilson 95% 区间）与 `README.md`；
     - 在 `HOLDOUT50_SUMMARY.json` 中同时汇报 50 条留出集全部 `P` 调用的总数、唯一键数与 `一致 / 不一致 / 说不清` 分布。
  3. **`holdout10_blind_recall/`（10 条盲标召回验收，单列三类走错路召回）**：
     - 从 50 条分层抽 10 条（`BCP 4 + SAGE 3 + DSW 3`，兼顾对错与长短），物理拆分为：
       - `BLIND_RAW_10/`：仅含原始题目、条件、标准答案与每步原始查询/文档/思考/交卷文本——**绝对不含任何 M2.2.1 输出、账本、机制或 `Q/P/G` 字段**（须以自动化断言校验零泄露）；
       - `M221_OUTPUTS_10.sealed.json`：单独封存 M2.2.1 输出并在 `README.md` 写入 SHA-256；
       - **`score_recall.py`**（新增核分脚本）：读入 Claude 盲标结果与 `M221_OUTPUTS_10.sealed.json`，自动输出：
         - 五大组召回率（每组门槛 `≥ 50%`）；
         - **明确单列「`知错不改`」、「`坚持无据候选`」、「`沿限定走`」三项的独立召回率（命中 / 盲标总数 / 召回率 / 按轨迹成簇 95% 区间，逐项核查是否 `≥ 50%`）**；
         - 其余全部机制的明细召回与精确率。

### 阶段 3：恢复常驻服务与私有分支推送
- 退出时**无条件恢复原 4 端口 `gpt-oss-120b` 并通过 4/4 实测冒烟**，确认独立常驻作业持续运行（修复 M2.2 交接脚本语法错误，确保单次恢复干净完成）。
- 推送至私有审查仓库 `https://github.com/slyfeness/ledgercredit-private-review` 新分支 **`review/chain-m221-holdout-20261128`**（严禁推 `main` 或改写旧分支）。
- 推送清单包含：`REPORT.md`、`STAGE1_GATE.json`、`HOLDOUT50_SUMMARY.json`、`holdout50_precision_audit/`、`holdout50_p_audit/`、`holdout10_blind_recall/`（含严格隔离的 `BLIND_RAW_10/` 与 `score_recall.py`）、`TEST_RESULTS.txt`、`CODE_SHA256SUMS`、`PROMPT_SHA256SUMS`、`DELIVERY_SHA256SUMS` 及全部新代码/脚本。
