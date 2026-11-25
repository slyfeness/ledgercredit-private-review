# v12.2 合并运行记录

| 调用 | 通过 | 重试 | 未判 | 截断 | 含多余键的调用 | 含多余键的尝试 | 多余键项数 | 平均输入 token | 平均输出 token | 用量回执 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q1 | 308/308 | 0 | 0 | 0 | 0 | 0 | 0 | 1,081.6 | 576.2 | 308/308 |
| Q2 | 308/308 | 0 | 0 | 0 | 0 | 0 | 0 | 2,713.3 | 459.0 | 308/308 |
| Q3 | 307/308 | 2 | 1 | 0 | 38 | 40 | 310 | 1,089.8 | 1,295.3 | 310/310 |
| Q4 | 307/308 | 14 | 1 | 0 | 0 | 0 | 0 | 1,009.1 | 931.0 | 322/322 |
| Q5 | 190/190 | 1 | 0 | 0 | 0 | 0 | 0 | 669.0 | 514.7 | 191/191 |
| 合计 | 1420/1422 | 17 | 2 | 0 | 38 | 40 | 310 | 1,361.6 | 777.2 | 1439/1439 |

均值按所有有用量回执的请求计算，包含重试。多余键项数按实际尝试累计。

前缀缓存 token 命中率 45.21%（885,744 / 1,959,391）。

| Q2 范围 | 平均输入 token | 用量回执 |
|---|---:|---:|
| v12.2 全部 14 条 | 2,713.3 | 308 |
| v12.2 同一批留出 8 条 | 3,194.3 | 138 |
| v12.1 留出 8 条 | 2,636.7 | 138 |

| 分组 | 步数 | 档位一致 | 答案一致 |
|---|---:|---:|---:|
| 旧 6 条 | 85 | 65/85 | 77/85 |
| 留出 8 条 | 69 | 49/69 | 58/69 |

两个答案都为空记为一致，有名字时按 ledger 的 same() 比较。

| 轨迹 | v12.2 a 遍证据 | v12 a 遍证据 | v12.1 a 遍证据 | CHAIN | STATE |
|---|---:|---:|---:|---|---|
| 170__rep1 | 10 | 8 | — | [a](results_v122/CHAIN/170__rep1/a.md) · [b](results_v122/CHAIN/170__rep1/b.md) | [a](results_v122/STATE/170__rep1/a.jsonl) · [b](results_v122/STATE/170__rep1/b.jsonl) |
| 205__rep1 | 10 | 9 | — | [a](results_v122/CHAIN/205__rep1/a.md) · [b](results_v122/CHAIN/205__rep1/b.md) | [a](results_v122/STATE/205__rep1/a.jsonl) · [b](results_v122/STATE/205__rep1/b.jsonl) |
| 853__rep1 | 2 | 1 | — | [a](results_v122/CHAIN/853__rep1/a.md) · [b](results_v122/CHAIN/853__rep1/b.md) | [a](results_v122/STATE/853__rep1/a.jsonl) · [b](results_v122/STATE/853__rep1/b.jsonl) |
| 18__rep1 | 6 | 2 | — | [a](results_v122/CHAIN/18__rep1/a.md) · [b](results_v122/CHAIN/18__rep1/b.md) | [a](results_v122/STATE/18__rep1/a.jsonl) · [b](results_v122/STATE/18__rep1/b.jsonl) |
| 55__rep1 | 6 | 6 | — | [a](results_v122/CHAIN/55__rep1/a.md) · [b](results_v122/CHAIN/55__rep1/b.md) | [a](results_v122/STATE/55__rep1/a.jsonl) · [b](results_v122/STATE/55__rep1/b.jsonl) |
| 1190__rep1 | 22 | 5 | — | [a](results_v122/CHAIN/1190__rep1/a.md) · [b](results_v122/CHAIN/1190__rep1/b.md) | [a](results_v122/STATE/1190__rep1/a.jsonl) · [b](results_v122/STATE/1190__rep1/b.jsonl) |
| 270__rep1 | 16 | — | 13 | [a](results_v122/CHAIN/270__rep1/a.md) · [b](results_v122/CHAIN/270__rep1/b.md) | [a](results_v122/STATE/270__rep1/a.jsonl) · [b](results_v122/STATE/270__rep1/b.jsonl) |
| 299__rep1 | 7 | — | 10 | [a](results_v122/CHAIN/299__rep1/a.md) · [b](results_v122/CHAIN/299__rep1/b.md) | [a](results_v122/STATE/299__rep1/a.jsonl) · [b](results_v122/STATE/299__rep1/b.jsonl) |
| 319__rep1 | 10 | — | 8 | [a](results_v122/CHAIN/319__rep1/a.md) · [b](results_v122/CHAIN/319__rep1/b.md) | [a](results_v122/STATE/319__rep1/a.jsonl) · [b](results_v122/STATE/319__rep1/b.jsonl) |
| 301__rep1 | 4 | — | 5 | [a](results_v122/CHAIN/301__rep1/a.md) · [b](results_v122/CHAIN/301__rep1/b.md) | [a](results_v122/STATE/301__rep1/a.jsonl) · [b](results_v122/STATE/301__rep1/b.jsonl) |
| 405__rep1 | 4 | — | 2 | [a](results_v122/CHAIN/405__rep1/a.md) · [b](results_v122/CHAIN/405__rep1/b.md) | [a](results_v122/STATE/405__rep1/a.jsonl) · [b](results_v122/STATE/405__rep1/b.jsonl) |
| 183__rep1 | 2 | — | 2 | [a](results_v122/CHAIN/183__rep1/a.md) · [b](results_v122/CHAIN/183__rep1/b.md) | [a](results_v122/STATE/183__rep1/a.jsonl) · [b](results_v122/STATE/183__rep1/b.jsonl) |
| 233__rep1 | 1 | — | 0 | [a](results_v122/CHAIN/233__rep1/a.md) · [b](results_v122/CHAIN/233__rep1/b.md) | [a](results_v122/STATE/233__rep1/a.jsonl) · [b](results_v122/STATE/233__rep1/b.jsonl) |
| 342__rep1 | 0 | — | 0 | [a](results_v122/CHAIN/342__rep1/a.md) · [b](results_v122/CHAIN/342__rep1/b.md) | [a](results_v122/STATE/342__rep1/a.jsonl) · [b](results_v122/STATE/342__rep1/b.jsonl) |

[STATE 目录](results_v122/STATE/) · [旧 6 条条件](CONDITIONS_v10.json) · [留出条件](CONDITIONS_holdout.json) · [所问对象类型](ANSWER_TYPES_all14.json)
