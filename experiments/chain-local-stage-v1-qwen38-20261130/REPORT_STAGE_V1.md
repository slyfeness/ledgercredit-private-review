# Stage 建链 v1

链的质量由 Claude 通读判断。

封存 10 条轨迹、每遍 119 步，单遍共 129 次逻辑调用。冒烟请求单独保存。

## JSON 与重试

| 遍 | 首次 JSON 有效 | 修复后成功 | 最终有效 | 重试 | 截断尝试 |
| --- | --- | --- | --- | --- | --- |
| pass1 | 129/129（100.0%） | 0 | 129/129 | 0 | 0 |
| 合计 | 129/129（100.0%） | 0 | 129/129 | 0 | 0 |

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

终态失败的调用

无。

## 思考字符数

统计正式阶段每次有模型回复的调用，包括重试。空思考按 0 字符计。输入长度包含系统与用户消息，相关性为 Pearson r。

| 遍 | 类型 | 回复数 | 最小 | 中位 | 最大 | <1500 | 空 | 与输入长度 r |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pass1 | gaps | 10 | 8540 | 15742.0 | 31335 | 0 | 0 | 0.04156 |
| pass1 | stage | 119 | 4080 | 21762 | 71551 | 0 | 0 | 0.4081 |

## 引文核对


| 遍 | quotes_exact | quotes_near | quotes_missing | bad_gap_ids | bad_conflict_ids |
| --- | --- | --- | --- | --- | --- |
| pass1 | 873 | 1 | 4 | 0 | 0 |

## 步级机制次数

每个机制按命中的步数列出。

| 机制 | Qwen3.8 pass1 |
| --- | --- |
| N1 | 1 |
| N2 | 7 |
| N3_strict | 42 |
| N3_wide | 19 |
| D1 | 7 |
| D1_mem | 52 |
| D2_unnoticed | 8 |
| D2_known_unresolved | 3 |
| D3 | 8 |
| O_missed | 4 |

## 轨迹终止 T


| 轨迹 | Qwen3.8 pass1 |
| --- | --- |
| new20c_03 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_05 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G4","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_06 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_07 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G5","G7"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_08 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_09 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G2","G3","G4","G5","G7","G8"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_10 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G2","G3","G4","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_13 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_14 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G2","G3","G4","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_16 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |

## 耗时与显存

正式阶段 3251.39 秒，142.8 请求/小时。输入 1,028,311 token，输出 1,100,566 token，输出吞吐 338.5 token/秒。MTP 接受率 74.58%。模型服务关闭后四张卡均实测为 0 MiB。

