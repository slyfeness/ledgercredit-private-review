# r4.3 泛化验证

链的质量由 Claude 通读后判断。以下只列程序核对结果。

## 样本和范围

20 条、每遍 211 步。数据集 {'BCP': 10, 'SAGE': 10}。结局 {'C': 8, 'N': 8, 'W': 4}。7 条至少 15 步。答案类型 {'date': 1, 'name': 13, 'numeric': 5, 'short': 1}。21 项排重交集均为 0。
DSW 有训练来源证明的题目 16 道，和历史重叠 16 道，可用未见题 0 道。

| 样本 | 原始轨迹 ID | 数据集 | 步数 | 结局 | 答案类型 | 全空 |
| --- | --- | --- | --- | --- | --- | --- |
| new20_01 | 499__rep6 | BCP | 19 | N | name | False |
| new20_02 | 512__rep8 | BCP | 12 | W | name | False |
| new20_03 | 706__rep7 | BCP | 10 | N | name | False |
| new20_04 | sage_train_2_09237__rep5 | SAGE | 13 | N | name | False |
| new20_05 | sage_train_3_05636__rep7 | SAGE | 8 | C | numeric | False |
| new20_06 | 525__rep5 | BCP | 19 | N | name | False |
| new20_07 | 979__rep5 | BCP | 19 | N | name | False |
| new20_08 | sage_train_1_00726__rep1 | SAGE | 3 | C | name | False |
| new20_09 | 716__rep5 | BCP | 15 | W | name | False |
| new20_10 | sage_train_2_16854__rep4 | SAGE | 4 | C | numeric | False |
| new20_11 | sage_train_2_01966__rep8 | SAGE | 7 | C | numeric | False |
| new20_12 | sage_train_3_11493__rep4 | SAGE | 3 | C | date | False |
| new20_13 | sage_train_2_16242__rep5 | SAGE | 10 | W | short | False |
| new20_14 | 25__rep7 | BCP | 16 | N | name | False |
| new20_15 | 286__rep5 | BCP | 18 | N | name | False |
| new20_16 | 331__rep8 | BCP | 1 | C | numeric | False |
| new20_17 | 30__rep1 | BCP | 19 | N | name | False |
| new20_18 | sage_train_1_06663__rep5 | SAGE | 6 | W | numeric | False |
| new20_19 | sage_train_3_03689__rep8 | SAGE | 4 | C | name | False |
| new20_20 | sage_train_2_11314__rep3 | SAGE | 5 | C | name | False |

## 逐遍程序核对

| 指标 | 第一遍 | 第二遍 |
| --- | --- | --- |
| JSON 首次有效 | 15/20 (75.0%) | 20/20 (100.0%) |
| JSON 最终有效 | 20/20 (100.0%) | 20/20 (100.0%) |
| 截断回执 / 含重试的截断 | 0 / 1 | 0 / 0 |
| 重试次数 | 5 | 0 |
| P1 宽松 | 202/211 (95.7%) | 194/211 (91.9%) |
| P1 严格 | 174/211 (82.5%) | 156/211 (73.9%) |
| P1 ≥40 字未加「」 | 0 | 9 |
| P5′ 核对条数 | 35 | 34 |
| P5′ 引用不存在 | 8 | 6 |
| P5′ 专名或数字不在文档 | 2 | 5 |
| P5′ 没写文档号 | 0 | 1 |
| P2 名字类轨迹 | 13 | 13 |
| P2 文档有差异的轨迹 | 5 | 6 |
| P2 步号有差异的轨迹 | 4 | 5 |
| P2 程序独有 / 模型独有步数 | 1 / 5 | 1 / 4 |
| P3 got 待核条目 | 66 | 81 |
| P4 步格式与覆盖均通过 | 20/20 (100.0%) | 20/20 (100.0%) |
| P4 整份结构通过（含 key_turns） | 17/20 (85.0%) | 16/20 (80.0%) |
| P4 漏步 | 0 | 0 |
| P6 凭记忆，文档未证 | 6 | 2 |
| P7 自加限定 | 0 | 0 |
| 输入 token（含重试） | 514205 | 411708 |
| 输出 token（含重试） | 178262 | 131128 |
| 思考 token（含重试） | 135034 | 96879 |
| 单条时延中位数（秒） | 216.938 | 207.258 |

P2 只比较新文档正文的字面命中。P5′ 通过引号和英文大写词组提取待核专名，再与引用文档的标题及正文逐字对照。P2、P5′ 的差异与 P3、P7 的命中均留给人工核对。

## 两遍交卷判断

明确一遍判对、另一遍判错 0 条。
至少一遍未读出明确结论 4 条。new20_07, new20_09, new20_13, new20_18
两遍原文并排见 TWO_PASS_COMPARISON.md。

## 训练轨迹的空返回

并行调用按原始轮次合并。主表计 search/open，同一轮全部无文档才算空。无检索日志的轨迹只进入轨迹分母。

| 数据集 | 至少 1 步空 | 全部检索步空 | 空步比例 | 无检索轮次 |
| --- | --- | --- | --- | --- |
| BCP | 5/1600 (0.3%) | 0/1600 (0.0%) | 5/17405 (0.0%) | 125 |
| DSW | 5/256 (2.0%) | 0/256 (0.0%) | 5/3101 (0.2%) | 22 |
| SAGE | 118/569 (20.7%) | 1/569 (0.2%) | 319/3735 (8.5%) | 0 |

| 数据集（只算 search） | 至少 1 步空 | 全部搜索步空 | 空步比例 |
| --- | --- | --- | --- |
| BCP | 5/1600 (0.3%) | 0/1600 (0.0%) | 5/17405 (0.0%) |
| DSW | 0/256 (0.0%) | 0/256 (0.0%) | 0/2571 (0.0%) |
| SAGE | 116/569 (20.4%) | 1/569 (0.2%) | 319/3281 (9.7%) |

| 数据集 | 轨迹 ID | 检索步 | 原始轮次 |
| --- | --- | --- | --- |
| BCP | 261__rep8 | 14 | 14 |
| DSW | 8679245c04f8117fd05821a965f391e78ad38ecb4033cf83ecbffc43cb797b71__rep3 | 18 | 18 |
| SAGE | sage_train_1_00186__rep5 | 8 | 8 |
| BCP | 544__rep8 | 5 | 5 |
| DSW | 8679245c04f8117fd05821a965f391e78ad38ecb4033cf83ecbffc43cb797b71__rep7 | 20 | 20 |

扫描范围为带有可核实训练来源和可读返回日志的现存归档。历史目录没有有效归档或无法证明训练来源的记录未进入分母。初始归档和续跑版本的核对计数在 JSON 中同时保留。

- BCP / `projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124/natural_search/BrowseCompPlus/trajectories` · {'infrastructure_terminal': 101, 'retained': 1600}
- BCP 续跑去重 · {'replaced_incomplete_snapshot': 101}
- DSW / `projects/deepsearch-world-pilot/pilot-184141/trajectories` · {'infrastructure_terminal': 3, 'retained': 110}
- DSW / `projects/deepsearch-world-pilot/pilot-184534/trajectories` · {'byte_identical_duplicate': 107, 'retained': 21}
- DSW / `projects/deepsearch-world-pilot/pilot-4b-190085/trajectories` · {'retained': 128}
- DSW 续跑去重 · {'去除旧快照': 3}
- SAGE / `projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124/natural_sage_sci/SAGE/trajectories` · {'retained': 569}
- SAGE 续跑去重 · {'already_in_canonical_archive': 14}

## 运行与回执

40 条回执。服务启动、推理和清理总用时 1126.0 秒。预分词和生成用时 917.2 秒，157.0 条/小时。解码期间合计输出 337.6 token/秒。MTP 接受率 195233.0/228298.0 (85.5%)。

两副本请求自检 2/2。实验结束后四卡显存均为 0 MiB，常驻分配保留。

详见同名 JSON 及 P1–P7 核对明细。
