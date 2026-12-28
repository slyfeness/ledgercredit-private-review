# 05　字段、缺失与文件对应

## 从样例 JSON 入手

每例为一个 JSON 对象。first 和 second 分别是原卡与补查记录的脱敏投影，保留源键、列表层次、顺序和空值。外层为便于对读添加的字段，不是原始标注。原始段号和局部位置保留，题和轨迹采用本包内一致的匿名号。含身份、答案、精确引文、文档号、输入 ID、私人路径、内部证据 ID 的值作了遮蔽或替换。中文说明是历史意见的缩写，不可作为源文本。原键中有转述的地方也不用于逐字检验。标有 [脱敏] 的值原来存在，不能当作缺失。fp- 和 call- 是重编码的短码，不能用于验证原件。

- 顶层 case / question_alias / trajectory_alias / generation / dataset / stage 为本包检索键。group 取历史类别。task_paraphrase、P、U、product、Z、prior_function、prior_mechanism、G_paraphrase、historical_limits 为按原卡摘述的阅读辅助。
- original 保存主结局、终止记录、whole 全程、U_plus_Z 原切点后缀、boundary 计数来源。deleted 和 keep 是两种历史分支。rep 只在对应臂中唯一。valid 为原流程有效位，state 为终态码，observed 和 recovery 来自原四支解释。separate_quality_score 缺失时没有另外打分。证据充分性见评语，不能从 C 反推。
- evidence_locations 和 locations 为原文件或对应分支内的指针。R 从 1 起，数组从 0 起。分支轮次可能沿用原显示编号，数组却从新分支的第一条消息计。字符区间和词元区间均左闭右开。调用编号与文档号不相同。只有指针不能复原外部原文。
- judgment_source 是可定位的 E/H 源表的公开投影。first_quote_contains_J 只指 04 中的字面检验。offline_arms 只出现于抽中案例，A/B/C 为干预条件，generated 为判断实验已有生成支数。missing 标明不可提供的字段及原因。null 表示源空值、未记录或不适用，结合上下文读取。空列表不推作负例。某源没有的列不补进其原结构。

## 第一代

| 记录 | 标识与审阅信息 | 语义与证据 |
|---|---|---|
| BrowseComp-Plus · DECISIONS | case_id 为原运行、切点、引导条件组合键。reviewer、batch_id、review_status、source_review_sufficiency 表示责任方、批、审读状态及复用依据 | function 工作，prestate 中 returned/extracted/adopted/action 区分可见、提取、采用及行动，stage_effect 产物与后果，four 四支的首次判断和调用分歧、判断、行动、恢复、成本与质量，guidance_review 审 G，local_chain 局部解释，mechanism_links 发生位置及各支支持、反例、存疑或排除，attribution_limit 与 unresolved 解释限制。evidence_ids 连 FACTUAL_RECORDS，extra_evidence 为补充 |
| SAGE · STAGE_REVIEWS | unit_id、trajectory_id、stage_id、sample_order、condition、source_files，question_and_gold 与 original_outcome 记录原题评分参照 | prestate 为前态与证据，original_U 含范围、目标、操作与产物，original_followup 记后用，function_features 为中性工作，guide_audit 记录首句来源与补偿。rollouts 有终止、答案、评价依据、时间线、首处分歧、功能逐项对照、恢复、成本和反证。四支对比、候选机制与限制有不同版本键，evidence 给出侧别、轮次、指针及引文 |
| SciCode · MODEL_REVIEWS 与 STATISTICS | 249 组逐组文档，STAGE_INDEX 的 case_id、main_problem_id、official_subproblem_id、trajectory_id、category、intervention 及 SOURCE_INDEX 的文件指纹 | primary_function、observed_links、目标关系、原新官方状态。BRANCH_RESULTS_AND_COSTS 有 branch_id、rep、boundary_mode、原新成本和 work_reconstruction、judgment_change、action_chain、cost_localization、unknowns 的原文列。逐组 Markdown 与索引不等于统一的 JSON 原卡 |

第一代 BrowseComp-Plus 的键出现次数（含空值）  
attribution_limit 904, batch_id 884, case_id 904, evidence_ids 904, extra_evidence 421, four 904, function 904, guidance_review 904, intervention_interpretation 6, local_chain 904, mechanism_links 884, prestate 904, review_status 884, reviewer 884, source_review_sufficiency 884, stage_effect 904, unresolved 884

第一代 SAGE 的键出现次数（含空值）  
condition 340, conditional_mechanism 12, conditional_mechanism_proposals 328, cost_fact_reference 110, counterevidence_and_limits 285, counterevidence_and_uncertainty 43, evidence 340, four_rollout_comparison 41, four_run_comparison 299, function_features 340, guide_audit 340, human_gold_claimed 27, mechanical_validation_scope 30, original_U 340, original_followup 340, original_outcome 340, prestate 340, question_and_gold 340, read_scope 118, review_status 340, reviewer 27, rollouts 340, sample_order 340, schema_version 340, source_files 340, stage_id 340, structured_observations 1, trajectory_id 340, unit_id 340

同义键示例为 four_run_comparison / four_rollout_comparison，不能把前者的 41 个缺键读作没有四支记录。第一代 SciCode 的 996 份分支结果是表行，不把缺失的第二批判断码填作正常判断。

## 第二代 FINAL_ANNOTATIONS

dataset、trajectory_id、stage_id 定位，question_id 用于主问题去重。original 指原结局，class 是 A/B，subtype 是多数支同产物判断。prestate、work、product、downstream、chain、original_evidence、functions、mechanisms 在 1,224 行均非空。多标签数组里 label 为名称，definition 为含义，部分库另带 id。branches 均四支。replicate、valid、state、votes、same_product、finding、evidence 表示序号、有效、状态、是否参加本组投票、产物是否相同、分歧描述和定位。same_product 为 null 时不能当成未恢复。批次、初标、二轮理由、地图、引用和模型终态可能分散在旁表。

**各字段在指定层级的非空记录数**。键不存在、null、空文本、空容器均不计。这里只核同名列；成本可能存于同切点向量或证据投影，指纹可能另名 sha256。层级不同不能相减推不可用数。

| 数据集 | 分母 | original_sha256 | original_stop | guide | cost_at_cut | original_cost | same_cut_cost |
|---|---|---|---|---|---|---|---|
| BrowseCompPlus | 268 | 268 | 67 | 182 | 134 | 83 | 0 |
| DeepSearchWorld | 244 | 244 | 0 | 0 | 0 | 0 | 0 |
| SAGE | 413 | 102 | 413 | 413 | 13 | 413 | 0 |
| SciCode | 299 | 0 | 28 | 299 | 0 | 0 | 299 |

| 数据集 | 分母 | finding | evidence | cost | stop | guide | source_sha256 |
|---|---|---|---|---|---|---|---|
| BrowseCompPlus | 1072 | 1072 | 1020 | 1072 | 1072 | 744 | 868 |
| DeepSearchWorld | 976 | 976 | 931 | 420 | 976 | 852 | 420 |
| SAGE | 1652 | 1652 | 1639 | 1652 | 1652 | 1412 | 296 |
| SciCode | 1196 | 1196 | 1196 | 0 | 312 | 0 | 312 |

按 20261123 固定抽查的既有一致率记录，不作本轮重新审阅。集合比较要求完全相同。低一致表示类别边界或标注执行有分歧，不能拿机械匹配充当研究验收。

| 库 | 功能集合相同 | 机制集合相同 | 子类相同 | 三项全同 |
|---|---:|---:|---:|---:|
| BrowseComp-Plus | 15/27 | 8/27 | 19/27 | 3/27 |
| DeepSearch-World | 5/25 | 10/25 | 22/25 | 2/25 |
| SAGE | 12/42 | 22/42 | 41/42 | 9/42 |
| SciCode | 9/30 | 18/30 | 26/30 | 3/30 |

## 第二批与干预候选

| 文件 / 键 | 应当怎样读 |
|---|---|
| FINAL_SCREEN_1959 · n / uid / question / key | 原联合清单序号、唯一阶段键、题键和轨迹别名。公开件把可反查身份的值换成局部匿名号或遮蔽 |
| tag / path / sha256 / ranges | 定位来源、原文件及其摘要。每片为 round、field、span、sha256。map 为冻结映射，audit 为原输入审计，both 为两端复位，window 为扩大窗口 |
| old_work / annotation_locator | 旧工作摘要及原单元、映射哈希、旧卡指针、原工作说明。只有 878 条 map_sha 非空，I 代 SAGE 另有 source_files.M |
| before / first_vote / final / note | 先前是否初筛候选、首读码和观察及 CARD_ONLY 状态，本次初票、终审码、说明。不要把不同环节当成独立复标 |
| review | 可为空。条目顺序为轮次、局部类型、判断原句、理由、依据。公开件保留顺序仅给语义转述 |
| reserve / archive | 249 行有 reserve 键，含空文本；291 行有 archive 键。其余上述顶层键 1,959 行都有。非空候补说明不能作合格标记 |
| FINAL_SOURCES_249 | n 与 uid 回链，dataset/gen/q/g 标识来源，r/pointer/span/J 指向最小判断，kind/why/ev/exact_earlier 表示类别、理由、证据和前文核查，tier、reserve、prior 为边界及候补身份；有原生输入时另记请求、词元区间、字节区间、检查、工具、前缀摘要、旧种子等 |
| SELECTED_24、OFFLINE_24 | 来源池、轮次及区间、历史结局、工具余量、隐藏历史、抽样排序、原生前缀与条件文本。公开件不提供可复跑词元 |

## 成本的可比性

生成、输入为词元数。搜索、打开是工具子集；SAGE 和 SciCode 的正式提交可计作一次工具，文本 Final 不另加。I 代 SAGE 样例用旧卡已有 Search、Open 与一次真实提交合成工具数。II 代全程用原轨迹逐轮 generation 与实际 sent 及工具事件，删除行用同切点账本。I 代 BrowseComp-Plus 抽出的原文副本缺整条词元用量，只有后缀成本。I 代 SAGE 没有原生 ID，字符切点成本给上下界。工具执行失败、预算用尽或无回答时，按既有终态记录，零调用与字段缺失分开。

比较整段删除用 U+Z 与删后新生成。G 预填不当作模型新生成。I 代旧表另有含 G 的成本列，Prompt 的重放历史不能再加一次。保留支新成本从 U 之后起，若对齐 U 之前要再包含 U。样例逐一核过 12 份保留分支原件与指纹，按 usage 及实际事件计，核对新生成加 u_L 等于保留账本 L。模型调用数用请求或记录轮次，不能直接拿汇总 N 列代替。不同干预世界的节省不可相加。
