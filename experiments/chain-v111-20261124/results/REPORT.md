# v11.1 小批量运行记录

| 调用 | 通过 | 重试 | 截断 | 未判 |
|---|---:|---:|---:|---:|
| A1 | 170/170 | 0 | 0 | 0 |
| A2 | 168/170 | 11 | 0 | 2 |
| B2 | 170/170 | 0 | 0 | 0 |

A1 丢弃限定 26 条。B2 归一字段 3 个（含重试回执）。
B2 未判证据 0 条。

| 轨迹 | 档位一致 | 答案链一致 | 文件 |
|---|---:|---:|---|
| 170__rep1 | 5/7 | 3/7 | [CHAIN a](CHAIN/170__rep1/a.md) · [CHAIN b](CHAIN/170__rep1/b.md) · [STATE a](STATE/170__rep1/a.jsonl) · [STATE b](STATE/170__rep1/b.jsonl) |
| 205__rep1 | 7/8 | 5/8 | [CHAIN a](CHAIN/205__rep1/a.md) · [CHAIN b](CHAIN/205__rep1/b.md) · [STATE a](STATE/205__rep1/a.jsonl) · [STATE b](STATE/205__rep1/b.jsonl) |
| 853__rep1 | 10/14 | 4/14 | [CHAIN a](CHAIN/853__rep1/a.md) · [CHAIN b](CHAIN/853__rep1/b.md) · [STATE a](STATE/853__rep1/a.jsonl) · [STATE b](STATE/853__rep1/b.jsonl) |
| 18__rep1 | 14/19 | 1/19 | [CHAIN a](CHAIN/18__rep1/a.md) · [CHAIN b](CHAIN/18__rep1/b.md) · [STATE a](STATE/18__rep1/a.jsonl) · [STATE b](STATE/18__rep1/b.jsonl) |
| 55__rep1 | 17/18 | 4/18 | [CHAIN a](CHAIN/55__rep1/a.md) · [CHAIN b](CHAIN/55__rep1/b.md) · [STATE a](STATE/55__rep1/a.jsonl) · [STATE b](STATE/55__rep1/b.jsonl) |
| 1190__rep1 | 17/19 | 19/19 | [CHAIN a](CHAIN/1190__rep1/a.md) · [CHAIN b](CHAIN/1190__rep1/b.md) · [STATE a](STATE/1190__rep1/a.jsonl) · [STATE b](STATE/1190__rep1/b.jsonl) |
| 合计 | 70/85 | 36/85 | |

答案链按完整对象逐步比较。
