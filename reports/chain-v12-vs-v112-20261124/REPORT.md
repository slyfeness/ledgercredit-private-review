# v11.2 与 v12 小批量运行记录

| 版本 | 调用 | 通过 | 重试 | 未判 | 截断 | 平均输入 token | 平均输出 token | 计量请求 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| v11.2 | A1 | 170/170 | 0 | 0 | 0 | 2106.3 | 739.8 | 170 |
| v11.2 | A2 | 169/170 | 6 | 1 | 0 | 3582.6 | 361.6 | 176 |
| v11.2 | B2 | 170/170 | 0 | 0 | 0 | 2722.3 | 778.9 | 170 |
| v11.2 | 全部 | | | | | 2812.8 | 623.7 | 516/516 |
| v12 | Q1 | 170/170 | 0 | 0 | 0 | 910.8 | 537.0 | 170 |
| v12 | Q2 | 170/170 | 0 | 0 | 0 | 1336.9 | 343.9 | 170 |
| v12 | Q3 | 165/170 | 19 | 5 | 0 | 786.2 | 1024.5 | 189 |
| v12 | Q4 | 168/170 | 9 | 2 | 0 | 753.8 | 1158.2 | 179 |
| v12 | Q5 | 153/153 | 0 | 0 | 0 | 510.9 | 494.5 | 153 |
| v12 | 全部 | | | | | 863.9 | 727.5 | 861/861 |

token 均值使用服务回执中的 prompt_tokens 和 completion_tokens，计入有用量回执的重试请求。

| 轨迹 | v11.2 档位一致 | v12 档位一致 | v11.2 答案链一致 | v12 答案链一致 | v11.2 文件 | v12 文件 |
|---|---:|---:|---:|---:|---|---|
| 170__rep1 | 6/7 | 7/7 | 3/7 | 0/7 | [CHAIN a](results_v112/CHAIN/170__rep1/a.md) · [CHAIN b](results_v112/CHAIN/170__rep1/b.md) · [STATE a](results_v112/STATE/170__rep1/a.jsonl) · [STATE b](results_v112/STATE/170__rep1/b.jsonl) | [CHAIN a](results_v12/CHAIN/170__rep1/a.md) · [CHAIN b](results_v12/CHAIN/170__rep1/b.md) · [STATE a](results_v12/STATE/170__rep1/a.jsonl) · [STATE b](results_v12/STATE/170__rep1/b.jsonl) |
| 205__rep1 | 3/8 | 4/8 | 6/8 | 0/8 | [CHAIN a](results_v112/CHAIN/205__rep1/a.md) · [CHAIN b](results_v112/CHAIN/205__rep1/b.md) · [STATE a](results_v112/STATE/205__rep1/a.jsonl) · [STATE b](results_v112/STATE/205__rep1/b.jsonl) | [CHAIN a](results_v12/CHAIN/205__rep1/a.md) · [CHAIN b](results_v12/CHAIN/205__rep1/b.md) · [STATE a](results_v12/STATE/205__rep1/a.jsonl) · [STATE b](results_v12/STATE/205__rep1/b.jsonl) |
| 853__rep1 | 11/14 | 12/14 | 14/14 | 0/14 | [CHAIN a](results_v112/CHAIN/853__rep1/a.md) · [CHAIN b](results_v112/CHAIN/853__rep1/b.md) · [STATE a](results_v112/STATE/853__rep1/a.jsonl) · [STATE b](results_v112/STATE/853__rep1/b.jsonl) | [CHAIN a](results_v12/CHAIN/853__rep1/a.md) · [CHAIN b](results_v12/CHAIN/853__rep1/b.md) · [STATE a](results_v12/STATE/853__rep1/a.jsonl) · [STATE b](results_v12/STATE/853__rep1/b.jsonl) |
| 18__rep1 | 12/19 | 18/19 | 1/19 | 1/19 | [CHAIN a](results_v112/CHAIN/18__rep1/a.md) · [CHAIN b](results_v112/CHAIN/18__rep1/b.md) · [STATE a](results_v112/STATE/18__rep1/a.jsonl) · [STATE b](results_v112/STATE/18__rep1/b.jsonl) | [CHAIN a](results_v12/CHAIN/18__rep1/a.md) · [CHAIN b](results_v12/CHAIN/18__rep1/b.md) · [STATE a](results_v12/STATE/18__rep1/a.jsonl) · [STATE b](results_v12/STATE/18__rep1/b.jsonl) |
| 55__rep1 | 18/18 | 15/18 | 0/18 | 3/18 | [CHAIN a](results_v112/CHAIN/55__rep1/a.md) · [CHAIN b](results_v112/CHAIN/55__rep1/b.md) · [STATE a](results_v112/STATE/55__rep1/a.jsonl) · [STATE b](results_v112/STATE/55__rep1/b.jsonl) | [CHAIN a](results_v12/CHAIN/55__rep1/a.md) · [CHAIN b](results_v12/CHAIN/55__rep1/b.md) · [STATE a](results_v12/STATE/55__rep1/a.jsonl) · [STATE b](results_v12/STATE/55__rep1/b.jsonl) |
| 1190__rep1 | 12/19 | 12/19 | 18/19 | 5/19 | [CHAIN a](results_v112/CHAIN/1190__rep1/a.md) · [CHAIN b](results_v112/CHAIN/1190__rep1/b.md) · [STATE a](results_v112/STATE/1190__rep1/a.jsonl) · [STATE b](results_v112/STATE/1190__rep1/b.jsonl) | [CHAIN a](results_v12/CHAIN/1190__rep1/a.md) · [CHAIN b](results_v12/CHAIN/1190__rep1/b.md) · [STATE a](results_v12/STATE/1190__rep1/a.jsonl) · [STATE b](results_v12/STATE/1190__rep1/b.jsonl) |
| 合计 | 62/85 | 68/85 | 42/85 | 9/85 | | |

答案链按完整对象逐步比较。
