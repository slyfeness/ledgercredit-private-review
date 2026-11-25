# v11.3 留出验证运行记录

| 调用 | 通过 | 重试 | 截断 | 未判 |
|---|---:|---:|---:|---:|
| A1 | 138/138 | 0 | 0 | 0 |
| A2 | 138/138 | 0 | 0 | 0 |
| B2 | 138/138 | 0 | 0 | 0 |

前缀缓存已开启。四副本 token 加权命中率 56.49%（765,312/1,354,721）。

A1 丢弃限定 53 条。B2 归一字段 0 个（含重试回执）。
B2 未判证据 0 条。

| 轨迹 | 档位一致 | 答案本身一致 | 文件 |
|---|---:|---:|---|
| 270__rep1 | 3/5 | 5/5 | [CHAIN a](results/CHAIN/270__rep1/a.md) · [CHAIN b](results/CHAIN/270__rep1/b.md) · [STATE a](results/STATE/270__rep1/a.jsonl) · [STATE b](results/STATE/270__rep1/b.jsonl) |
| 299__rep1 | 3/3 | 3/3 | [CHAIN a](results/CHAIN/299__rep1/a.md) · [CHAIN b](results/CHAIN/299__rep1/b.md) · [STATE a](results/STATE/299__rep1/a.jsonl) · [STATE b](results/STATE/299__rep1/b.jsonl) |
| 319__rep1 | 5/5 | 5/5 | [CHAIN a](results/CHAIN/319__rep1/a.md) · [CHAIN b](results/CHAIN/319__rep1/b.md) · [STATE a](results/STATE/319__rep1/a.jsonl) · [STATE b](results/STATE/319__rep1/b.jsonl) |
| 301__rep1 | 6/9 | 7/9 | [CHAIN a](results/CHAIN/301__rep1/a.md) · [CHAIN b](results/CHAIN/301__rep1/b.md) · [STATE a](results/STATE/301__rep1/a.jsonl) · [STATE b](results/STATE/301__rep1/b.jsonl) |
| 405__rep1 | 3/4 | 2/4 | [CHAIN a](results/CHAIN/405__rep1/a.md) · [CHAIN b](results/CHAIN/405__rep1/b.md) · [STATE a](results/STATE/405__rep1/a.jsonl) · [STATE b](results/STATE/405__rep1/b.jsonl) |
| 183__rep1 | 15/16 | 11/16 | [CHAIN a](results/CHAIN/183__rep1/a.md) · [CHAIN b](results/CHAIN/183__rep1/b.md) · [STATE a](results/STATE/183__rep1/a.jsonl) · [STATE b](results/STATE/183__rep1/b.jsonl) |
| 233__rep1 | 17/18 | 18/18 | [CHAIN a](results/CHAIN/233__rep1/a.md) · [CHAIN b](results/CHAIN/233__rep1/b.md) · [STATE a](results/STATE/233__rep1/a.jsonl) · [STATE b](results/STATE/233__rep1/b.jsonl) |
| 342__rep1 | 8/9 | 9/9 | [CHAIN a](results/CHAIN/342__rep1/a.md) · [CHAIN b](results/CHAIN/342__rep1/b.md) · [STATE a](results/STATE/342__rep1/a.jsonl) · [STATE b](results/STATE/342__rep1/b.jsonl) |
| 合计 | 60/69 | 60/69 | |

仅比较当前答案，两边都为空记为一致。有名字时用 ledger 的 same() 比较。

[STATE](results/STATE/) · [prepared](results/prepared/) · [条件清单](CONDITIONS_holdout.json)
