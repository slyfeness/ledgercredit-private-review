# v11.4 留出验证运行记录

| 调用 | 通过 | 重试 | 截断 | 未判 |
|---|---:|---:|---:|---:|
| A1 | 138/138 | 0 | 0 | 0 |
| A2 | 138/138 | 0 | 0 | 0 |
| B2 | 138/138 | 0 | 0 | 0 |

前缀缓存已开启。四副本 token 加权命中率 55.96%（812,512/1,451,861）。

A1 丢弃限定 49 条。B2 归一字段 0 个（含重试回执）。
B2 未判证据 0 条。

| 轨迹 | 档位一致 | 答案本身一致 | 文件 |
|---|---:|---:|---|
| 270__rep1 | 5/5 | 5/5 | [CHAIN a](CHAIN/270__rep1/a.md) · [CHAIN b](CHAIN/270__rep1/b.md) · [STATE a](STATE/270__rep1/a.jsonl) · [STATE b](STATE/270__rep1/b.jsonl) |
| 299__rep1 | 3/3 | 3/3 | [CHAIN a](CHAIN/299__rep1/a.md) · [CHAIN b](CHAIN/299__rep1/b.md) · [STATE a](STATE/299__rep1/a.jsonl) · [STATE b](STATE/299__rep1/b.jsonl) |
| 319__rep1 | 5/5 | 5/5 | [CHAIN a](CHAIN/319__rep1/a.md) · [CHAIN b](CHAIN/319__rep1/b.md) · [STATE a](STATE/319__rep1/a.jsonl) · [STATE b](STATE/319__rep1/b.jsonl) |
| 301__rep1 | 8/9 | 3/9 | [CHAIN a](CHAIN/301__rep1/a.md) · [CHAIN b](CHAIN/301__rep1/b.md) · [STATE a](STATE/301__rep1/a.jsonl) · [STATE b](STATE/301__rep1/b.jsonl) |
| 405__rep1 | 3/4 | 1/4 | [CHAIN a](CHAIN/405__rep1/a.md) · [CHAIN b](CHAIN/405__rep1/b.md) · [STATE a](STATE/405__rep1/a.jsonl) · [STATE b](STATE/405__rep1/b.jsonl) |
| 183__rep1 | 16/16 | 16/16 | [CHAIN a](CHAIN/183__rep1/a.md) · [CHAIN b](CHAIN/183__rep1/b.md) · [STATE a](STATE/183__rep1/a.jsonl) · [STATE b](STATE/183__rep1/b.jsonl) |
| 233__rep1 | 12/18 | 18/18 | [CHAIN a](CHAIN/233__rep1/a.md) · [CHAIN b](CHAIN/233__rep1/b.md) · [STATE a](STATE/233__rep1/a.jsonl) · [STATE b](STATE/233__rep1/b.jsonl) |
| 342__rep1 | 9/9 | 9/9 | [CHAIN a](CHAIN/342__rep1/a.md) · [CHAIN b](CHAIN/342__rep1/b.md) · [STATE a](STATE/342__rep1/a.jsonl) · [STATE b](STATE/342__rep1/b.jsonl) |
| 合计 | 61/69 | 60/69 | |

仅比较当前答案，两边都为空记为一致。有名字时用 ledger 的 same() 比较。
