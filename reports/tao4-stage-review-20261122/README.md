# 四个数据集各五题的 Stage 删除只读试审

每库 5 道不同题，每题 1 个 Stage、4 次封存续跑。共 20 个 Stage、20 道题和 80 次续跑。按 20261122 已冻结的随机清单顺序取每库前五道不同主问题。此前全量账本仅用于选样与复核成本。没有启动任何新推理、检索、代码试验或评分模型。官方评分与本次对现有文本的复核分列。B 和 S 可以重叠。前两个原生 Token 的引导仅作为已执行干预的一部分。

## 每库试审

| 数据集 | A | B | S | B 与 S 重叠 | 主要解题步骤和本次所见 |
|---|---:|---:|---:|---:|---|
| BrowseComp-Plus | 0 | 0 | 5 | 0 | 拆解多条线索、扩大/收紧检索、绑定事件或实体、确定可提交答案。随机或说不清的 5 步均在找候选或核验阶段；部分提前停耗费更少，仍未解决问题。 |
| DeepSearchWorld | 0 | 3 | 3 | 1 | 提出候选、Search 找材料、Open 核对关系、答题。5 步都在检索和核验阶段。B 类中有 C→N、N→已提交答案，也有 W→N，后三个 N 不能当答对。 |
| SAGE | 3 | 0 | 2 | 0 | 跨实体串关系、检索和开文档、提交短答案。重做集中在起手收集身份的 2 步。其余 3 步的核心证据与旁支核验路径出现不同分叉。 |
| SciCode | 1 | 1 | 4 | 1 | 对每道子题选算法、write_code、自测、submit_code，再进入下一子题。4 步重做集中于实现或真正的提交，1 步为自测循环。以目标子题最终提交和官方测试为准。 |

本次没有抽到恰好变化两次的 Stage，也没有给出可省、被替代、必要、有害或铺路的确定 Stage 级结论。14 步是随机或说不清，6 步重做。未决来自分支不一致、关键变化发生在后面的工作、或评分只验证了目标输出。SAGE 0289 的四支确实重新找了第一次提供的机构关系。这支撑重做行动的归因，四支最终都答 2017。没有据它推断正确率下降。 对齐到原 U 之后的 Z，SciCode 77、50、35 各有 4/4 条先恢复缺失的工具产物，73 为 3/4 条。这四组与 SAGE 0289 共 5 个 Stage 达到工作分歧的删除归因阈值。目标答案或终态变化没有 Stage 达到 3/4 的直接归因标准。逐题卡保留工作恢复与恢复后的后续决策两类依据。

## 可复核的推理模式

下表规模以逐题文件中明确的阳性实例计，例子数是本次样本下限。成本为同切点原后缀减新后缀。原 U、紧接 U 之后的 Z 与四次新后续 R 均单列。用户给定计算 U＋mean(R)−Z 同时保存，并分别提供 /3146。该公式的正负和实际是否省了 token 可能不同。

| 模式 | 前置信息、行为与后果 | 支持规模 | 当时可识别性／已有信号 |
|---|---|---|---|
| 低信息反馈后的同目标循环 | 对候选或实现仍有明确缺口。相同对象、约束和假设通过同一种查法继续执行。P 已经有无关或拒绝反馈，下一轮仅变更词序或测试形式，预算增加却未改善已知状态。 | 6 Stage、6 题，至少 12 条明确续跑，跨四库。BrowseComp-Plus 429/R1–3、694/R3；DSW 186/R4、134/R3；SAGE 0793/R1–2；SciCode 80/R1–4。按同一连续机制记，不能把每次重试当成新机制。 | a。完全相同的查询最易在前文定位。换词或代码工具拒绝需要语义和真实 Return 证据。本批 C_new/严格重复账本未验证可连接，命中率未知。 |
| 工具状态缺失后，模型重建实现或正式提交 | 公式、约束或草稿可以在 P 中，但写入/提交的实际状态只有 U 建立。新路径重新写或提交后才继续。节省若存在，常来自是否又验证、或后面到达何种子题。 | SciCode 4 Stage、4 题，15/16 条有实际恢复的操作（77/S012、50/S004、35/S005 各 4，73/S004 3）。 | 切点就能查看已有文件和协议状态；搜索重复标记与这一类不适用。SciCode 73/R4 的长代码草稿未转化为真实写入，是反例。 |
| 已有证据足以交卷，未解旁支仍决定何时提交 | 模型已拿到回答所需的目标值，但仍把法语措辞、另一日期链或建筑身份当成要继续确认的条件；有的支路读回 P 就交卷，有的又发工具。 | SAGE 0376/S010 与 0793/S007、DSW 242/S008，3 Stage、3 题、12 条可对照续跑。只观察到 0376 的 R1/R3/R4 直接以 P 的信息提交，避免原 open；R2 是同题反例。 | b 或 d 是可见线索，须先确认该证据已经回答题目。DSW 242 的别名与建筑信息仍有错，不应把正确主答案当成所有辅助事实已核对。 |
| 返回候选的价值取决于后续是否采用 | 返回里有具体候选，但模型有时继续泛搜，有时核证或用约束排除它。DSW 186 原路把 montanus 用进 open；新 R1–R3 收到种名却没有打开。BCP 1098 的 R3 收到具体乐队仍延用泛搜，R4 实际提取且按首专年份排除。 | 2 Stage、2 题，5 条构成这两个近邻对照。证明行为差异，两个结果的变化机制仍有未决处。 | b 仅在返回确含所需事实、未被模型用上时成立。对 1098，返回候选也可能正确地被排除。C_new 不能据此假定可检测。 |

高效反例中，SAGE 0376/R1 从 P 已提供的 1805 论据直接提交，与原路比生成少 97 token、少 1 次 open、少 1 次 Actor。R3/R4 同样少一个工具却分别多生成 7/13 token。另一个反例是 SciCode 77/R4 局部省测试仍在下一子题重复修订，整体没完成。核验的价值在于它是否会改变与正式答案有关的判断，见 DSW 242 的直接赛事证据和错误场馆别名对照。

## BrowseComp-Plus 的两个交叉表

语义重复类型从原轨迹逐案判定。429 的连续同目标改写和 1032 的隔段恢复为“换了说法”。930 缩到献辞、694 缩到具体访谈、1098 移掉原流派限制，属于本试审“不重复”。这不是现有算法的严格重复字段。

| 结论 | 完全相同 | 换了说法 | 不重复 |
|---|---:|---:|---:|
| 随机或说不清 | 0 | 2 | 3 |
| 其他结论合计 | 0 | 0 | 0 |

| 结论 | a | b | c | d | e | 不适用 |
|---|---:|---:|---:|---:|---:|---:|
| 随机或说不清 | 0 | 0 | 0 | 0 | 0 | 5 |
| 可省或有害 | 0 | 0 | 0 | 0 | 0 | 0 |

第 4 条只适用于确定为“可省/有害”的 Stage。本样本此交叉表有效分母为 0。已搜到的历史账本对应其他 Stage 版本，本次五条的 C_new、严格重复标记及优势 A 全部留空，不能拿语义判定代填。

## 可打开的逐题记录

| 数据集 | 原轨迹 | U | 原及四支结果（冻结账本） | 前态 | 四支审阅 |
|---|---|---|---|---|---|
| BrowseCompPlus | 930__rep1 | S002 | N→NNNU | [P/U](BrowseCompPlus/930__rep1_S002_PRESTATE.md) | [续跑](BrowseCompPlus/930__rep1_S002.md) |
| BrowseCompPlus | 429__rep1 | S007 | N→NNNN | [P/U](BrowseCompPlus/429__rep1_S007_PRESTATE.md) | [续跑](BrowseCompPlus/429__rep1_S007.md) |
| BrowseCompPlus | 694__rep1 | S015 | N→NNNN | [P/U](BrowseCompPlus/694__rep1_S015_PRESTATE.md) | [续跑](BrowseCompPlus/694__rep1_S015.md) |
| BrowseCompPlus | 1032__rep1 | S019 | N→NNNN | [P/U](BrowseCompPlus/1032__rep1_S019_PRESTATE.md) | [续跑](BrowseCompPlus/1032__rep1_S019.md) |
| BrowseCompPlus | 1098__rep1 | S017 | N→NNNN | [P/U](BrowseCompPlus/1098__rep1_S017_PRESTATE.md) | [续跑](BrowseCompPlus/1098__rep1_S017.md) |
| DeepSearchWorld | dsw_test_265__rep1 | S015 | N→NNNN | [P/U](DeepSearchWorld/dsw_test_265__rep1_S015_PRESTATE.md) | [续跑](DeepSearchWorld/dsw_test_265__rep1_S015_CASE_REVIEW.md) |
| DeepSearchWorld | dsw_test_186__rep1 | S010 | C→NNNN | [P/U](DeepSearchWorld/dsw_test_186_S010_PRESTATE.md) | [续跑](DeepSearchWorld/DSW_186_CASE_REVIEW.md) |
| DeepSearchWorld | dsw_test_105__rep1 | S014 | N→NNNN | [P/U](DeepSearchWorld/dsw_test_105__rep1_S014_PRESTATE.md) | [续跑](DeepSearchWorld/dsw_test_105__rep1_S014_CASE_REVIEW.md) |
| DeepSearchWorld | dsw_test_242__rep1 | S008 | N→UUUU | [P/U](DeepSearchWorld/dsw_test_242__rep1_S008_PRESTATE.md) | [续跑](DeepSearchWorld/dsw_test_242__rep1_S008_CASE_REVIEW.md) |
| DeepSearchWorld | dsw_test_134__rep1 | S012 | W→NNNU | [P/U](DeepSearchWorld/dsw_test_134__rep1_S012_PRESTATE.md) | [续跑](DeepSearchWorld/dsw_test_134__rep1_S012_CASE_REVIEW.md) |
| SAGE | SAGE_NEW1000_BATCH03__SAGEN_0908 | S010 | N→NNNC | [P/U](SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908_S010_PRESTATE.md) | [续跑](SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908_S010_CASE_REVIEW.md) |
| SAGE | SAGE_NEW1000_BATCH03__SAGEN_0793 | S007 | C→CCCC | [P/U](SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793_S007_PRESTATE.md) | [续跑](SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793_S007_CASE_REVIEW.md) |
| SAGE | SAGE_NEW1000_BATCH03__SAGEN_0289 | S001 | C→CCCC | [P/U](SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289_S001_PRESTATE.md) | [续跑](SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289_S001_CASE_REVIEW.md) |
| SAGE | SAGE_NEW1000_BATCH03__SAGEN_0376 | S010 | C→CCCC | [P/U](SAGE/SAGE_PRESTATE.md) | [续跑](SAGE/SAGE_CASE_REVIEW.md) |
| SAGE | SAGE_EXISTING_BATCH02__SAGEE_0835 | S001 | N→NNNU | [P/U](SAGE/SAGE_EXISTING_BATCH02__SAGEE_0835_S001_PRESTATE.md) | [续跑](SAGE/SAGE_EXISTING_BATCH02__SAGEE_0835_S001_CASE_REVIEW.md) |
| SciCode | 77__step6 | S012 | N→NNNN | [P/U](SciCode/77__step6_S012_PRESTATE.md) | [续跑](SciCode/77__step6_S012.md) |
| SciCode | 50__step4 | S004 | N→WWWW | [P/U](SciCode/50__step4_S004_PRESTATE.md) | [续跑](SciCode/50__step4_S004.md) |
| SciCode | 80__step7 | S003 | N→NNNN | [P/U](SciCode/80__step7_S003_PRESTATE.md) | [续跑](SciCode/80__step7_S003.md) |
| SciCode | 35__step2 | S005 | C→CCCW | [P/U](SciCode/35__step2_S005_PRESTATE.md) | [续跑](SciCode/35__step2_S005.md) |
| SciCode | 73__step4 | S004 | W→WWNW | [P/U](SciCode/73__step4_S004_PRESTATE.md) | [续跑](SciCode/73__step4_S004.md) |

每支源路径、SHA-256、工具和生成计数保存在 EVIDENCE_AND_COST_INDEX.jsonl。成本数字来自只读 CPU 复算 196587、196591、196593。20 题以外未纳入行为机制统计。
