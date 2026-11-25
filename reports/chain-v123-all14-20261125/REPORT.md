# v12.3 合并运行记录

| 调用 | 通过 | 重试 | 未判 | 截断 | 含多余键的调用 | 含多余键的尝试 | 多余键项数 | 平均输入 token | 平均输出 token | 用量回执 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q1 | 308/308 | 0 | 0 | 0 | 0 | 0 | 0 | 1,091.6 | 584.7 | 308/308 |
| Q2 | 742/742 | 0 | 0 | 0 | 0 | 0 | 0 | 1,681.0 | 431.4 | 742/742 |
| Q3 | 308/308 | 1 | 0 | 0 | 15 | 15 | 87 | 1,167.9 | 1,368.6 | 309/309 |
| Q4 | 307/308 | 17 | 1 | 0 | 0 | 0 | 0 | 1,011.5 | 951.9 | 325/325 |
| Q5 | 202/202 | 0 | 0 | 0 | 0 | 0 | 0 | 687.2 | 490.7 | 202/202 |
| 合计 | 1867/1868 | 18 | 1 | 0 | 15 | 15 | 87 | 1,278.8 | 706.0 | 1886/1886 |

均值按所有有用量回执的请求计算，包含重试。多余键项数按实际尝试累计。

前缀缓存 token 命中率 53.30%（1,285,600 / 2,411,910）。

Q2 的统计单位为单篇新文档。

| 分组 | 步数 | 档位一致 | 答案一致 |
|---|---:|---:|---:|
| 旧 6 条 | 85 | 67/85 | 80/85 |
| 留出 8 条 | 69 | 47/69 | 55/69 |

两个答案都为空记为一致，有名字时按 ledger 的 same() 比较。

| 轨迹 | v12.3 a 遍证据 | v12.2 a 遍证据 | 放过正确线索（a 遍） | CHAIN | STATE |
|---|---:|---:|---|---|---|
| 170__rep1 | 14 | 10 | — | [a](results_v123/CHAIN/170__rep1/a.md) · [b](results_v123/CHAIN/170__rep1/b.md) | [a](results_v123/STATE/170__rep1/a.jsonl) · [b](results_v123/STATE/170__rep1/b.jsonl) |
| 205__rep1 | 16 | 10 | 第 1 步（排除） | [a](results_v123/CHAIN/205__rep1/a.md) · [b](results_v123/CHAIN/205__rep1/b.md) | [a](results_v123/STATE/205__rep1/a.jsonl) · [b](results_v123/STATE/205__rep1/b.jsonl) |
| 853__rep1 | 2 | 2 | 第 4 步（排除） | [a](results_v123/CHAIN/853__rep1/a.md) · [b](results_v123/CHAIN/853__rep1/b.md) | [a](results_v123/STATE/853__rep1/a.jsonl) · [b](results_v123/STATE/853__rep1/b.jsonl) |
| 18__rep1 | 8 | 6 | 第 1 步（证据） | [a](results_v123/CHAIN/18__rep1/a.md) · [b](results_v123/CHAIN/18__rep1/b.md) | [a](results_v123/STATE/18__rep1/a.jsonl) · [b](results_v123/STATE/18__rep1/b.jsonl) |
| 55__rep1 | 15 | 6 | — | [a](results_v123/CHAIN/55__rep1/a.md) · [b](results_v123/CHAIN/55__rep1/b.md) | [a](results_v123/STATE/55__rep1/a.jsonl) · [b](results_v123/STATE/55__rep1/b.jsonl) |
| 1190__rep1 | 39 | 22 | — | [a](results_v123/CHAIN/1190__rep1/a.md) · [b](results_v123/CHAIN/1190__rep1/b.md) | [a](results_v123/STATE/1190__rep1/a.jsonl) · [b](results_v123/STATE/1190__rep1/b.jsonl) |
| 270__rep1 | 18 | 16 | 第 4 步（证据） | [a](results_v123/CHAIN/270__rep1/a.md) · [b](results_v123/CHAIN/270__rep1/b.md) | [a](results_v123/STATE/270__rep1/a.jsonl) · [b](results_v123/STATE/270__rep1/b.jsonl) |
| 299__rep1 | 11 | 7 | 第 1 步（排除） | [a](results_v123/CHAIN/299__rep1/a.md) · [b](results_v123/CHAIN/299__rep1/b.md) | [a](results_v123/STATE/299__rep1/a.jsonl) · [b](results_v123/STATE/299__rep1/b.jsonl) |
| 319__rep1 | 10 | 10 | 第 2 步（返回原文） | [a](results_v123/CHAIN/319__rep1/a.md) · [b](results_v123/CHAIN/319__rep1/b.md) | [a](results_v123/STATE/319__rep1/a.jsonl) · [b](results_v123/STATE/319__rep1/b.jsonl) |
| 301__rep1 | 9 | 4 | — | [a](results_v123/CHAIN/301__rep1/a.md) · [b](results_v123/CHAIN/301__rep1/b.md) | [a](results_v123/STATE/301__rep1/a.jsonl) · [b](results_v123/STATE/301__rep1/b.jsonl) |
| 405__rep1 | 4 | 4 | — | [a](results_v123/CHAIN/405__rep1/a.md) · [b](results_v123/CHAIN/405__rep1/b.md) | [a](results_v123/STATE/405__rep1/a.jsonl) · [b](results_v123/STATE/405__rep1/b.jsonl) |
| 183__rep1 | 7 | 2 | — | [a](results_v123/CHAIN/183__rep1/a.md) · [b](results_v123/CHAIN/183__rep1/b.md) | [a](results_v123/STATE/183__rep1/a.jsonl) · [b](results_v123/STATE/183__rep1/b.jsonl) |
| 233__rep1 | 0 | 1 | 第 1 步（返回原文） | [a](results_v123/CHAIN/233__rep1/a.md) · [b](results_v123/CHAIN/233__rep1/b.md) | [a](results_v123/STATE/233__rep1/a.jsonl) · [b](results_v123/STATE/233__rep1/b.jsonl) |
| 342__rep1 | 2 | 0 | 第 1 步（返回原文） | [a](results_v123/CHAIN/342__rep1/a.md) · [b](results_v123/CHAIN/342__rep1/b.md) | [a](results_v123/STATE/342__rep1/a.jsonl) · [b](results_v123/STATE/342__rep1/b.jsonl) |

[STATE 目录](results_v123/STATE/) · [旧 6 条条件](CONDITIONS_v10.json) · [留出条件](CONDITIONS_holdout.json) · [所问对象类型](ANSWER_TYPES_all14.json)
