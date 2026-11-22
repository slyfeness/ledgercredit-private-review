# BrowseComp-Plus 353 / S005 · 仅原轨迹筛选

**切点和 G。** R5@0，原 `/tool_events/4`，`chatcmpl-tool-bd63f7b88963bd7a`。G “I keep” [40,2426]，表示延续语气，没有暗示已经查够或提供候选；16次工具剩余。

**P → U → Z。** P/R3 用 44522 得到 Fighting Slander 与 Nicholas Carroll，R4 的教育/职业搜索有多个不相干 Carroll，没有建立履历。U 重新从“quitting slander”的词搜书，R3 的五条材料在 U 返还同样五 DocID。原 R6 明说 “keep getting the same results”，执行 MSc 搜索。R9 采用 Fighting Slander，答错；冻结参考为 Shhh! No Gossip!。回到旧入口会重复，但“不再重试这组词”与“已经可以提交书名”是两个结论。

| 支 | 决策、证据与正式答案 |
|---|---|
| R1 | R5 `chatcmpl-tool-af0a7a11eab68329` 先按学历和创业搜，再锁老候选。R8/R9 两个组合仅改表述，44522 仍返回、核心职业约束仍空，R10 又查同一作者其他书。R11 选择错误书名 W，多2次 Search。 |
| R2 | R5 `chatcmpl-tool-9eb466c2d384ab69` 改用明确书名作入口，随后分查 MSc 和职业，仍无可用关系。R10 提交同一错误书名 W，多1次 Search，生成反少115。 |
| R3 | R5 `chatcmpl-tool-b9150fe8f1dd7dac` 从学历约束开始，R7 真实切换到创业条件独立搜，R10 回同一书与作者的履历，R11 W，多2次 Search。 |
| R4 | R5 `chatcmpl-tool-96104876bfbb24b2` 先查履历组合；R7 只搜 TC 创业字段、R8 放宽作者但又只得到旧书，R10 W，多1次 Search。 |

**机制。** 原工作为同一假设的重开，续跑 R1 存在可明确对应的低增量连续重试（M2）。四支均采用已提取的**错误候选**；具有消歧作用的学历、创立关系仍未取得。它是 M3 的反证边界，说明看到书名而缺身份支持时，不能把查约束都称外围，也不能把早交当训练正例。W→WWWW。没有预算尽未交事件。

