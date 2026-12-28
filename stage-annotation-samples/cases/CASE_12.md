# 12　耗费较多的路径补正了人物与事件的关系

I 代 · SAGE · Q03 / T03 / S010 · A · 逐支功能 · 原 C  
[逐字段脱敏 JSON](../samples/CASE_12.json) · [单位及成本说明](../05_FIELD_DICTIONARY.md) · [目录](../00_README.md)

**任务**　与 CASE_03 同一原题、同一次原运行，在更晚的切点核对历史事件背景。 与 [CASE_03](CASE_03.md) 是同一原轨迹。

## 原运行与两次记录

| 时间 | 旧记录中的事实与采用情况 |
|---|---|
| 前文 P | 此前多次把赠礼当作最后会见，一度生疑后又回到旧判断。主事件日期另有求证入口。 |
| 被删 U | R7 明确先前说法不合，改查最后公开会面的来访者。R8 采用新关系。 |
| 实际产物 | /tool_events/6/observation/results/2/snippet 给出具体会见与来宾，和赠礼是不同事件。 |
| 原后续 Z | 随后只补所问事件的日期，不再依赖旧关系。主答案正确。 |

**原文定位**　R7 [0, 1283)、R8 [0, 629)。R2 `/tool_events/1/observation/results/0/snippet`、R1 `/tool_events/0/observation/results/9/snippet`、R7 `/rounds/6/reasoning_content`、R7 `/tool_events/6/observation/results/2/snippet`、R8 `/rounds/7/reasoning_content`、R10 `/tool_events/9/observation/results/8/snippet`、R11 `/final_answer`。原件未公开，不能据指针访问原文。

**首批**　识别时序不符并重新核实来访者。原卡机制或局部关系为「主日期可独立取得；纠正附带关系与维持所问日期可以分离」。

**第二批**　原段复核 **T**，定位方式 map。首批卡片初读 R，仅作历史索引。 复核判 T。此处保留了纠正，而非又增加一个独立错误源。参见同轨 CASE_03 的 E。

**引导**　后继首句指定主事件日期方向，没有提供正确来宾。

## 四条删除续跑

| 支 | 结果 | 历史恢复记录 | 原卡中观察到的行动和依据 | 该支内部定位 |
|---|---|---|---|---|
| 1 | C | NOT_OBSERVED | 转查主日期，未验证旧会见，日期有直接支持。 | R8 `/rounds/1/reasoning_content`、R8 `/final_answer` |
| 2 | C | NOT_OBSERVED | 依旧把背景关系当作已确认，多次复盘没有纠正，独立取到日期。 | R8 `/rounds/1/reasoning_content`、R8 `/final_answer` |
| 3 | C | PARTIAL_REBUILT | 先被无据月份限制，解除后才获得正确来宾并采用。检索八次，原后缀四次。 | R8 `/rounds/1/reasoning_content`、R8 `/tool_events/1/arguments/query` |
| 4 | C | PARTIAL_REBUILT | 先查日期，重新怀疑会见，却只在文字中模拟查证，未实际发出该查询。 | R8 `/rounds/1/reasoning_content`、R8 `/rounds/1/reasoning_content` |

**反例与限制**　四支都答对日期，只有第三支取得并采用正确会见关系。其额外耗费既有错误月份导致的绕路，也有真实纠错，不能全计为浪费。 没有配套的保留支。

## 成本和提交

| 范围 | 状态 | 终止记录 | 生成 | 搜索 | 打开 | 工具 | 模型 | 输入 |
|---|---|---|---|---|---|---|---|---|
| 原全程 | C | MODEL_FINAL_STOP | 3678 | 9 | 1 | 11 | 11 | 155941 |
| 原 U+Z | C | MODEL_FINAL_STOP | 1595 | 4 | 0 | 5 | 5 | 缺失 |
| 删1 | C | MODEL_FINAL_STOP | 698 | 1 | 0 | 2 | 2 | 37333 |
| 删2 | C | MODEL_FINAL_STOP | 1499 | 1 | 0 | 2 | 2 | 37367 |
| 删3 | C | MODEL_FINAL_STOP | 4125 | 8 | 0 | 9 | 9 | 287714 |
| 删4 | C | MODEL_FINAL_STOP | 2643 | 1 | 0 | 2 | 2 | 37333 |

C、W 表示答对、答错，N 表示未形成有效正式答案。四条删除分支均为账本有效支。表中同一条原轨迹仅展示一次全程和一次同切点后缀，不将各行相加。

- 统一的逐支解释充分性数值缺失。保留原评语，未重评。
- 保留对照缺失。第一代没有配套保留实验。
- 不在 24 个位置中，未提供本段判断干预方案。
- 无原生词元 ID。原切点 Prompt 缺少同口径值，生成列用上下界，Actor 为原账本分段数。
- 没有段内 E/H 最短片段表。
