# 读链运行记录

| 类型 | 通过 | 重试 | 未判 | 截断 | 重试仍截断 | 平均输入 token | 平均输出 token |
|---|---:|---:|---:|---:|---:|---:|---:|
| R_stage | 284/284 | 2 | 0 | 0 | 0 | 1,664.3 | 1,038.4 |
| R_whole | 24/24 | 2 | 0 | 0 | 0 | 2,682.4 | 3,437.4 |
| 合计 | 308/308 | 4 | 0 | 0 | 0 | 1,749.2 | 1,238.4 |

token 均值按有用量回执的请求计算，含重试。
前缀缓存 token 命中率 **81.65%**（445,616/545,738）。

[R_stage_a.jsonl](results/R_stage_a.jsonl) · [R_stage_b.jsonl](results/R_stage_b.jsonl)
[R_whole_a.jsonl](results/R_whole_a.jsonl) · [R_whole_b.jsonl](results/R_whole_b.jsonl)
