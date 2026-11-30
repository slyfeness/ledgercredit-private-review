# Stage 建链 v1

链的质量由 Claude 通读判断。

封存 10 条轨迹、每遍 119 步，双遍共 258 次逻辑调用。冒烟请求单独保存。

## JSON 与重试

| 遍 | 首次 JSON 有效 | 修复后成功 | 最终有效 | 重试 | 截断尝试 |
| --- | --- | --- | --- | --- | --- |
| pass1 | 124/129（96.1%） | 1 | 129/129 | 5 | 5 |
| pass2 | 120/129（93.0%） | 2 | 129/129 | 9 | 9 |
| 合计 | 244/258（94.6%） | 3 | 258/258 | 14 | 14 |

| 重试原因 | 次数 |
| --- | --- |
| finish_reason:length | 14 |
| json:no_object | 14 |

终态失败的调用

无。

## 思考字符数

统计正式阶段每次有模型回复的调用，包括重试。空思考按 0 字符计。输入长度包含系统与用户消息，相关性为 Pearson r。

| 遍 | 类型 | 回复数 | 最小 | 中位 | 最大 | <1500 | 空 | 与输入长度 r |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pass1 | gaps | 10 | 16816 | 23676.0 | 35534 | 0 | 0 | 0.11909 |
| pass1 | stage | 124 | 1221 | 17305.0 | 99328 | 2 | 0 | -0.02073 |
| pass2 | gaps | 10 | 17783 | 25721.5 | 32678 | 0 | 0 | 0.18368 |
| pass2 | stage | 128 | 1027 | 18219.5 | 94415 | 3 | 0 | -0.01085 |

## 引文核对


| 遍 | quotes_exact | quotes_near | quotes_missing | bad_gap_ids | bad_conflict_ids |
| --- | --- | --- | --- | --- | --- |
| pass1 | 548 | 8 | 151 | 0 | 0 |
| pass2 | 565 | 11 | 131 | 0 | 1 |

## 步级机制次数

交集按同一轨迹、同一步和同一机制计算。

| 机制 | 第一遍 | 第二遍 | 交集 |
| --- | --- | --- | --- |
| N1 | 0 | 1 | 0 |
| N2 | 3 | 0 | 0 |
| N3_strict | 28 | 27 | 20 |
| N3_wide | 14 | 17 | 11 |
| D1 | 1 | 2 | 1 |
| D1_mem | 41 | 35 | 28 |
| D2_unnoticed | 4 | 9 | 1 |
| D2_known_unresolved | 11 | 5 | 1 |
| D3 | 5 | 5 | 2 |
| O_missed | 15 | 19 | 6 |

## 轨迹终止 T


| 轨迹 | 第一遍 | 第二遍 |
| --- | --- | --- |
| new20c_03 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_05 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":[],"all_gaps_documented_at":2,"stages_after_all_documented":2}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G2","G4","G5"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_06 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_07 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G4"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G3","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_08 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_09 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G2","G3","G4","G7"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G3"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_10 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G4","G5","G7"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G4","G5"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_13 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_14 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G2","G3","G5","G6","G7","G8"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G2","G3","G5","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_16 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |

## 耗时与显存

正式阶段 3898.09 秒，238.3 请求/小时。输入 2,022,106 token，输出 2,014,885 token，输出吞吐 516.9 token/秒。MTP 接受率 85.45%。模型服务关闭后四张卡均实测为 0 MiB。

