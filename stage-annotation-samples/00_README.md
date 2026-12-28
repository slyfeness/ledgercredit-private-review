# 两批 Stage 标注的证据与字段手册

**1,959 条是已有 2,717 个阶段中抽出的原文回查记录。** 其中 1,904 条可以定位到原段，55 条只有扩大窗口。24 处判断改写来自新旧两个来源池，只有 14 处在这次回查内。判断干预尚无续跑结果。以下将历史事实、历史判读和可验证的关联分开列出，不重新标注，也没有发起模型、评分或统计实验。

## 查阅路线

1. [数据覆盖与来源](01_DATA_OVERVIEW.md)　不同题、原轨迹、时间切点和多支续跑应分别计数。
2. [第一批原规与标注任务](02_FIRST_ANNOTATION_RULES.md)　查看两代切分、引导、类别门槛、同产物规则。
3. [第二批原规与筛选](03_SECOND_ANNOTATION_RULES.md)　查看何时复核局部判断，何时只记探索、遗漏或存疑。
4. [重叠审计](04_ALIGNMENT_AUDIT.md)　区分卡键、同一工作、同一推理字段和同一判断原句。
5. [字段与缺失](05_FIELD_DICTIONARY.md)　查阅实际非空率、审阅差异、支级成本算法和脱敏方式。
6. [24 个位置与干预设计](06_COUNTERFACTUAL_DESIGN.md)　包括逐位置的旧实验结果、选样与排除流程。

## 十二个例子

这是有意覆盖差异的材料索引，共 12 个切点、11 道主问题、11 条原轨迹、48 条历史删除、12 条历史保留分支。11 组有两批卡。第 10 组展示第二批未覆盖的编程任务。第 03 与第 12 组来自同一次原运行，先后记载误读与纠正。所占比例不估计总体频率。

| 阅读入口 | 来源 | 首批 | 二批 | 原 | 删 | 留 | 结构 |
|---|---|---|---|---|---|---|---|
| [01　城市线索立即变成企业查询](cases/CASE_01.md) | II SAGE | A · 重做 | T | C | CCCC | 缺失 | [JSON](samples/CASE_01.json) |
| [02　别名查对了，原版角色仍未理清](cases/CASE_02.md) | I BrowseCompPlus | B · 逐支功能 | O | N | WWWW | 缺失 | [JSON](samples/CASE_02.json) |
| [03　同一段材料被赋予了更强的时间含义](cases/CASE_03.md) | I SAGE | A · 逐支功能 | E | C | CCCC | 缺失 | [JSON](samples/CASE_03.json) |
| [04　初算用错运算符，同轮已修正](cases/CASE_04.md) | II SAGE | A · 重做 | E | C | CCCC | 缺失 | [JSON](samples/CASE_04.json) |
| [05　把尚未查实的场景位置放进后续查询](cases/CASE_05.md) | II BrowseCompPlus | B · 未补回 | H | N | WWNW | WWNW | [JSON](samples/CASE_05.json) |
| [06　所问字段齐全后继续追问更细层级](cases/CASE_06.md) | II BrowseCompPlus | A · 绕过 | R | C | CCCC | 缺失 | [JSON](samples/CASE_06.json) |
| [07　同一候选摘要再次出现，原后续才打开正文](cases/CASE_07.md) | II DeepSearchWorld | B · 补回 | M | C | NNNN | NNNN | [JSON](samples/CASE_07.json) |
| [08　原来连续核验十三次，缩短后主答案正确](cases/CASE_08.md) | I BrowseCompPlus | B · 逐支功能 | R | N | CCCC | 缺失 | [JSON](samples/CASE_08.json) |
| [09　无匹配后更换识别公司的入口](cases/CASE_09.md) | II BrowseCompPlus | A · 重做 | Q | C | CCCC | 缺失 | [JSON](samples/CASE_09.json) |
| [10　都在改过滤器，实际留下的程序不同](cases/CASE_10.md) | II SciCode | B · 未补回 | 缺失 | W | WCCC | WCWC | [JSON](samples/CASE_10.json) |
| [11　已有直接演职关系，绕过独立影片页](cases/CASE_11.md) | II DeepSearchWorld | A · 绕过 | T | C | CCCC | 缺失 | [JSON](samples/CASE_11.json) |
| [12　耗费较多的路径补正了人物与事件的关系](cases/CASE_12.md) | I SAGE | A · 逐支功能 | T | C | CCCC | 缺失 | [JSON](samples/CASE_12.json) |

C 答对，W 答错，N 无有效正式答案。删和留按 R1–R4 顺序，跨臂不作同种子配对。表内“缺失”可以是没有这种设计。复核码见 [03](03_SECOND_ANNOTATION_RULES.md)。有 R 的例子不一定可删，有 E 的例子也可能当轮修正。

- 01 与 07 可对照「证据取回」和「证据改变下一步」。02 与 03 区分没有采用和形成错误判断。
- 03、04、05 和 12 区分持续沿用、迅速恢复、未经核实就作前提，以及后续真正纠错。没有任何样例能单独证明错误句导致了多少成本。
- 06 与 11 分别显示重复细查和独立补证。11 的第一支有原来直接支持，其他支虽未重建特定页面也有花费。08 和 09 对照未闭合条件继续驱动查询与改变入口。10 的代码做法相似，实测产物不同。
- 一个容易误读的交叉例见 [06 中 J02](06_COUNTERFACTUAL_DESIGN.md)。局部字段误读、同段的有效信息和晚些的查错对象可以同时存在。

## 公开范围

这是公开仓库的脱敏摘编。只给必要语义、原始结构、汇总和局部指针，不提供原题、标准答案、生成答案、引导原串、原始思考、可复制查询、文档正文、原生词元、可逆映射表或机器位置。规则引文中的通用教学例子与样例题无关。需要核对逐字内容时，须在有权访问的原档案中检查。原方法说明中的操作指令仅作历史记录。

### 档案来源索引

- 第一代三个正式归档为 BrowseCompPlus_904Stage_Final_Function_Mechanism_Atlas、SAGE100_V1.3.2_Stage删除四次续跑与AB340机制分析、SciCode_AB249_Stage共性与作用机制_完整分析。
- 第二代以 TAO4_REGEN_20261122 的 V31_TABLES_FULL 各库 FINAL_ANNOTATIONS、EVIDENCE、BRANCH_VALIDITY_V2 和原复核一致率为准。保留对照以 PILOT40、FULL 及最终净效应表为准。
- Stage_FourChecks_V2 的 stage_index、deep_logic_5972、delete_16884、control_2100 支持交叉核对。Rescreen2717 的两份清单与 Original1959 终稿互相定位。后批以 FINAL_SCREEN_1959、FINAL_SOURCES_249、SELECTED_24、CHECKS、REPORT 和原筛选任务书为准，未用草稿覆盖终审。
- [交付文件校验清单](SHA256SUMS.txt) 仅针对此目录，不含清单自身。
