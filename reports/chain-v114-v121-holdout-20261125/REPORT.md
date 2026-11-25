# v11.4 与 v12.1 留出运行记录

| 版本 | 调用 | 通过 | 重试 | 未判 | 截断 | 平均输入 token | 平均输出 token | 用量回执 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| v11.4 | A1 | 138/138 | 0 | 0 | 0 | 2,520.3 | 878.8 | 138/138 |
| v11.4 | A2 | 138/138 | 0 | 0 | 0 | 4,533.1 | 569.2 | 138/138 |
| v11.4 | B2 | 138/138 | 0 | 0 | 0 | 3,467.3 | 929.3 | 138/138 |
| v11.4 | 合计 | 414/414 | 0 | 0 | 0 | 3,506.9 | 792.5 | 414/414 |
| v12.1 | Q1 | 138/138 | 0 | 0 | 0 | 1,270.1 | 652.7 | 138/138 |
| v12.1 | Q2 | 138/138 | 0 | 0 | 0 | 2,636.7 | 440.1 | 138/138 |
| v12.1 | Q3 | 116/138 | 53 | 22 | 0 | 1,275.9 | 1,493.7 | 191/191 |
| v12.1 | Q4 | 138/138 | 7 | 0 | 0 | 1,235.5 | 993.7 | 145/145 |
| v12.1 | Q5 | 97/97 | 0 | 0 | 0 | 817.9 | 521.4 | 97/97 |
| v12.1 | 合计 | 627/649 | 60 | 22 | 0 | 1,468.7 | 889.7 | 709/709 |

输入和输出 token 均值按实际请求的用量回执计算，包含有回执的重试。

| 版本 | 前缀缓存 token 命中率 | 命中 / 查询 token |
|---|---:|---:|
| v11.4 | 55.96% | 812,512 / 1,451,861 |
| v12.1 | 51.10% | 532,064 / 1,041,321 |

| 轨迹 | v11.4 a 遍证据 | v12.1 a 遍证据 | v11.4 档位一致 | v12.1 档位一致 | v11.4 答案一致 | v12.1 答案一致 | v11.4 文件 | v12.1 文件 |
|---|---:|---:|---:|---:|---:|---:|---|---|
| 270__rep1 | 19 | 13 | 5/5 | 4/5 | 5/5 | 4/5 | [CHAIN a](results_v114/CHAIN/270__rep1/a.md) · [CHAIN b](results_v114/CHAIN/270__rep1/b.md) · [STATE a](results_v114/STATE/270__rep1/a.jsonl) · [STATE b](results_v114/STATE/270__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/270__rep1/a.md) · [CHAIN b](results_v121/CHAIN/270__rep1/b.md) · [STATE a](results_v121/STATE/270__rep1/a.jsonl) · [STATE b](results_v121/STATE/270__rep1/b.jsonl) |
| 299__rep1 | 10 | 10 | 3/3 | 2/3 | 3/3 | 3/3 | [CHAIN a](results_v114/CHAIN/299__rep1/a.md) · [CHAIN b](results_v114/CHAIN/299__rep1/b.md) · [STATE a](results_v114/STATE/299__rep1/a.jsonl) · [STATE b](results_v114/STATE/299__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/299__rep1/a.md) · [CHAIN b](results_v121/CHAIN/299__rep1/b.md) · [STATE a](results_v121/STATE/299__rep1/a.jsonl) · [STATE b](results_v121/STATE/299__rep1/b.jsonl) |
| 319__rep1 | 20 | 8 | 5/5 | 5/5 | 5/5 | 2/5 | [CHAIN a](results_v114/CHAIN/319__rep1/a.md) · [CHAIN b](results_v114/CHAIN/319__rep1/b.md) · [STATE a](results_v114/STATE/319__rep1/a.jsonl) · [STATE b](results_v114/STATE/319__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/319__rep1/a.md) · [CHAIN b](results_v121/CHAIN/319__rep1/b.md) · [STATE a](results_v121/STATE/319__rep1/a.jsonl) · [STATE b](results_v121/STATE/319__rep1/b.jsonl) |
| 301__rep1 | 14 | 5 | 8/9 | 6/9 | 3/9 | 9/9 | [CHAIN a](results_v114/CHAIN/301__rep1/a.md) · [CHAIN b](results_v114/CHAIN/301__rep1/b.md) · [STATE a](results_v114/STATE/301__rep1/a.jsonl) · [STATE b](results_v114/STATE/301__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/301__rep1/a.md) · [CHAIN b](results_v121/CHAIN/301__rep1/b.md) · [STATE a](results_v121/STATE/301__rep1/a.jsonl) · [STATE b](results_v121/STATE/301__rep1/b.jsonl) |
| 405__rep1 | 2 | 2 | 3/4 | 3/4 | 1/4 | 4/4 | [CHAIN a](results_v114/CHAIN/405__rep1/a.md) · [CHAIN b](results_v114/CHAIN/405__rep1/b.md) · [STATE a](results_v114/STATE/405__rep1/a.jsonl) · [STATE b](results_v114/STATE/405__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/405__rep1/a.md) · [CHAIN b](results_v121/CHAIN/405__rep1/b.md) · [STATE a](results_v121/STATE/405__rep1/a.jsonl) · [STATE b](results_v121/STATE/405__rep1/b.jsonl) |
| 183__rep1 | 10 | 2 | 16/16 | 15/16 | 16/16 | 14/16 | [CHAIN a](results_v114/CHAIN/183__rep1/a.md) · [CHAIN b](results_v114/CHAIN/183__rep1/b.md) · [STATE a](results_v114/STATE/183__rep1/a.jsonl) · [STATE b](results_v114/STATE/183__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/183__rep1/a.md) · [CHAIN b](results_v121/CHAIN/183__rep1/b.md) · [STATE a](results_v121/STATE/183__rep1/a.jsonl) · [STATE b](results_v121/STATE/183__rep1/b.jsonl) |
| 233__rep1 | 0 | 0 | 12/18 | 15/18 | 18/18 | 15/18 | [CHAIN a](results_v114/CHAIN/233__rep1/a.md) · [CHAIN b](results_v114/CHAIN/233__rep1/b.md) · [STATE a](results_v114/STATE/233__rep1/a.jsonl) · [STATE b](results_v114/STATE/233__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/233__rep1/a.md) · [CHAIN b](results_v121/CHAIN/233__rep1/b.md) · [STATE a](results_v121/STATE/233__rep1/a.jsonl) · [STATE b](results_v121/STATE/233__rep1/b.jsonl) |
| 342__rep1 | 0 | 0 | 9/9 | 3/9 | 9/9 | 9/9 | [CHAIN a](results_v114/CHAIN/342__rep1/a.md) · [CHAIN b](results_v114/CHAIN/342__rep1/b.md) · [STATE a](results_v114/STATE/342__rep1/a.jsonl) · [STATE b](results_v114/STATE/342__rep1/b.jsonl) | [CHAIN a](results_v121/CHAIN/342__rep1/a.md) · [CHAIN b](results_v121/CHAIN/342__rep1/b.md) · [STATE a](results_v121/STATE/342__rep1/a.jsonl) · [STATE b](results_v121/STATE/342__rep1/b.jsonl) |
| 合计 | 75 | 40 | 61/69 | 53/69 | 60/69 | 60/69 | | |

答案一致只比较当前答案。两个答案都为空记为一致，有名字时使用 ledger 的 same() 比较。

[v11.4 STATE](results_v114/STATE/) · [v12.1 STATE](results_v121/STATE/) · [条件清单](CONDITIONS_holdout.json) · [所问对象类型](ANSWER_TYPES_holdout.json)
