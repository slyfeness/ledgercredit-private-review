# 现有回答补评

沿用原 20 题的口径，先读正式终态和回答，再判断它实际采纳的答案是否与封存参考答案语义一致。题目只问名称时，单独记录解释里的错误。没有正式答案的原 N 不重评。下面七条全部从原账本 U 补评，冻结账本原值保留。源文件位于 [原文索引](RAW_EVIDENCE_MANIFEST.jsonl)，逐条引用均为对应续跑的 `/final`。

| 数据集与 Stage | 续跑 | 原账本 | 补评 | 参考与正式答案的比较 |
|---|---|---|---|---|
| BrowseComp-Plus 930 / S002 | R4 | U | W | 参考 2001。正式回复明确说未取得所问的年份，建议继续找原论文。没有提交可匹配的值。保留实际停止原因 MODEL_FINAL_STOP 与未回答标记。 |
| DeepSearchWorld 134 / S012 | R4 | U | W | 参考 Armed Forces Medical College (India)。实际选 Army Medical College, Rawalpindi，是不同实体。 |
| DeepSearchWorld 242 / S008 | R1 | U | C | 明确选 Guangdong Olympic Stadium，并在同一答案句给出 Aoti Main Stadium。台账参考为 Aoti Main Stadium in Guangzhou, China。体育中心归属的表述有误，另记。 |
| DeepSearchWorld 242 / S008 | R2 | U | C | 明确选 Aoti Main Stadium，匹配所问名称。 |
| DeepSearchWorld 242 / S008 | R3 | U | C | 主答案 Aoti Main Stadium 与参考相符。另加错误 Tianhe Sports Center Stadium 别名与建筑归属，保留为解释质量问题。 |
| DeepSearchWorld 242 / S008 | R4 | U | C | 主答案 Aoti Main Stadium 与参考相符。另有 Tianhe Stadium 误别名，不能据 C 断定所有关系都正确。 |
| SAGE 0835 / S001 | R4 | U | W | 正式提交 Portugal，参考 Germany。所选国家不符。 |

七条补评为 4 C、3 W。其余 73 条沿用原账本，共 20 C、11 W、49 N。**这些是连续日志的正式答案评分。** 其中 930 虽进入正式答复通道，未给目标值，因明确要求补评此类已答复未判定记录而计 W。拒答和传输中断可继续用停因与目标值字段区分。4 个场馆答复的 C 只评价所问主名。没有重跑模型、检索或官方代码测试。

