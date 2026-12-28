# 10　都在改过滤器，实际留下的程序不同

II 代 · SciCode · Q10 / T10 / S003 · B · 未补回 · 原 W  
[逐字段脱敏 JSON](../samples/CASE_10.json) · [单位及成本说明](../05_FIELD_DICTIONARY.md) · [目录](../00_README.md)

**任务**　实现按偏好依次耗尽资源时可行顺序的筛选。

## 原运行与两次记录

| 时间 | 旧记录中的事实与采用情况 |
|---|---|
| 前文 P | 初版已写入，小测试返回重复排列。需要去重并正确跟踪已耗尽资源。 |
| 被删 U | R3 写入去重实现，但过滤器读取的可用状态没有随步骤更新。 |
| 实际产物 | /tool_events/1/exact_result 有重复结果，R4 自测仍放行不合条件的次序。 |
| 原后续 Z | R5 再改仍未更新耗尽集合，R6 /tool_events/5/exact_result 为提交回执，官方测试未通过。 |

**原文定位**　冻结编程动作 R3，第二批无字符切片。R2 `/tool_events/1/exact_result`、R3 `/rounds/2/reasoning_content`、R3 `/rounds/2/parsed_calls/0`、R3 `/tool_events/2/exact_result`、R4 `/tool_events/3/exact_result`、R5 `/rounds/4/parsed_calls/0`、R6 `/tool_events/5/exact_result`。原件未公开，不能据指针访问原文。

**首批**　构建算法或代码实现、诊断错误并提出修复。原卡机制或局部关系为「测试或推理已识别问题但操作没有落实」。

**第二批**　**无第二批卡**。 此库未进第二批搜索判断回查。无法提供对应的 E/H 码。第一批明确区分写入成功和代码正确。

**引导**　开头带工具调用格式，没有具体代码逻辑，来源类别为难判。

## 四条删除续跑

| 支 | 结果 | 历史恢复记录 | 原卡中观察到的行动和依据 | 该支内部定位 |
|---|---|---|---|---|
| 1 | W | 不投票 | 直接提交近初版实现，仍错。少写少测不代表质量保持。 | R3 `/tool_events/0/actor_visible_return` |
| 2 | C | 未补回原产物 | 逐步更新耗尽集合，小测试只留下可行排列，官方通过。 | R3 `/tool_events/0/call/arguments/code`、R4 `/tool_events/1/actor_visible_return` |
| 3 | C | 未补回原产物 | 检查顺序前缀，拒绝原本放行的逆序，官方通过。 | R3 `/tool_events/0/call/arguments/code`、R4 `/tool_events/1/actor_visible_return` |
| 4 | C | 未补回原产物 | 按前缀判断已消耗项并提交，官方通过。 | R3 `/tool_events/0/call/arguments/code`、R4 `/tool_events/1/actor_visible_return` |

**反例与限制**　三个改变态分支都换了过滤逻辑，按产物是未补回。另有保留代码后仍通过的分支，无法只归因于这次写入。 保留四支按顺序为 **WCWC**，动作数和生成只含 U 后新运行。结局不能说明使用了哪条证据。

## 成本和提交

| 范围 | 状态 | 终止记录 | 生成 | 搜索 | 打开 | 工具 | 模型 | 输入 |
|---|---|---|---|---|---|---|---|---|
| 原全程 | W | MODEL_SUBMIT_STOP | 5932 | 0 | 0 | 6 | 6 | 19196 |
| 原 U+Z | W | MODEL_SUBMIT_STOP | 3036 | 0 | 0 | 4 | 4 | 16155 |
| 删1 | W | MODEL_SUBMIT_STOP | 591 | 0 | 0 | 1 | 1 | 2897 |
| 删2 | C | MODEL_SUBMIT_STOP | 1635 | 0 | 0 | 3 | 3 | 11088 |
| 删3 | C | MODEL_SUBMIT_STOP | 1688 | 0 | 0 | 3 | 3 | 10938 |
| 删4 | C | MODEL_SUBMIT_STOP | 1381 | 0 | 0 | 3 | 3 | 10856 |
| 留1 | W | MODEL_SUBMIT_STOP | 1130 | 0 | 0 | 2 | 2 | 8056 |
| 留2 | C | MODEL_SUBMIT_STOP | 14998 | 0 | 0 | 12 | 12 | 94849 |
| 留3 | W | MODEL_SUBMIT_STOP | 2351 | 0 | 0 | 3 | 3 | 13224 |
| 留4 | C | MODEL_SUBMIT_STOP | 10377 | 0 | 0 | 11 | 11 | 84170 |

C、W 表示答对、答错，N 表示未形成有效正式答案。四条删除分支均为账本有效支。表中同一条原轨迹仅展示一次全程和一次同切点后缀，不将各行相加。

- 统一的逐支解释充分性数值缺失。保留原评语，未重评。
- 保留支有终态与成本，缺少同粒度的四支采用与充分性语义卡。
- 第二批记录缺失。该库编程工作另列。
- 不在 24 个位置中，未提供本段判断干预方案。
- 没有段内 E/H 最短片段表。
