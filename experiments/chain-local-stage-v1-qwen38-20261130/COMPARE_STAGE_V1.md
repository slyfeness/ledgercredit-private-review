# Stage 建链 v1 · Qwen3.5-27B 与 Qwen3.8-27B 对照

链的质量由 Claude 通读判断。

两列分别使用同一 10 条轨迹、119 步的 pass1。冻结提示词、程序、输入、采样参数和输出上限规则相同。Qwen3.5 的 pass1 与 pass2 同时调度，Qwen3.8 只执行 pass1。时延对应各自的并发负载。

| 模型 | 首次 JSON | 最终有效 | 修复后成功 | 重试 | 输入 token | 输出 token | 单调用时延中位数（秒） |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3.5-27B | 124/129 | 129/129 | 1 | 5 | 995250 | 918397 | 123.359 |
| Qwen3.8-27B | 129/129 | 129/129 | 0 | 0 | 1028311 | 1100566 | 152.562 |

| 模型 | 类型 | 字符数最小 | 字符数中位 | 字符数最大 | 少于 1500 | 输入长度 r |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3.5-27B | gaps | 16816 | 23676.0 | 35534 | 0 | 0.11909 |
| Qwen3.5-27B | stage | 1221 | 17305.0 | 99328 | 2 | -0.02073 |
| Qwen3.8-27B | gaps | 8540 | 15742.0 | 31335 | 0 | 0.04156 |
| Qwen3.8-27B | stage | 4080 | 21762 | 71551 | 0 | 0.4081 |

| 模型 | quotes_exact | quotes_near | quotes_missing | bad_gap_ids | bad_conflict_ids |
| --- | --- | --- | --- | --- | --- |
| Qwen3.5-27B | 548 | 8 | 151 | 0 | 0 |
| Qwen3.8-27B | 873 | 1 | 4 | 0 | 0 |

| 机制 | Qwen3.5 | Qwen3.8 | 同一步交集 |
| --- | --- | --- | --- |
| N1 | 0 | 1 | 0 |
| N2 | 3 | 7 | 0 |
| N3_strict | 28 | 42 | 28 |
| N3_wide | 14 | 19 | 9 |
| D1 | 1 | 7 | 1 |
| D1_mem | 41 | 52 | 30 |
| D2_unnoticed | 4 | 8 | 0 |
| D2_known_unresolved | 11 | 3 | 1 |
| D3 | 5 | 8 | 2 |
| O_missed | 15 | 4 | 1 |

| 轨迹 T | Qwen3.5 | Qwen3.8 |
| --- | --- | --- |
| new20c_03 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_05 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":[],"all_gaps_documented_at":2,"stages_after_all_documented":2}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G4","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_06 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_07 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G4"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G5","G7"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_08 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_09 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G2","G3","G4","G7"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G2","G3","G4","G5","G7","G8"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_10 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G4","G5","G7"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G2","G3","G4","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_13 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_14 | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G1","G2","G3","G5","G6","G7","G8"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":true,"remaining_at_end":0,"budget_exhausted":false,"gaps_without_doc_at_submit":["G2","G3","G4","G6"],"all_gaps_documented_at":null,"stages_after_all_documented":null}` |
| new20c_16 | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` | `{"submitted":false,"remaining_at_end":0,"budget_exhausted":true,"all_gaps_documented_at":null,"stages_after_all_documented":null}` |

