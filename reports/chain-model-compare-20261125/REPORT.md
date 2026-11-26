# Qwen3.5 与 gpt-oss 建链对照


## Qwen3.5

| 请求类型 | 已判/逻辑调用 | 重试 | 未判 | 截断/请求 | 重试后仍截断 | 输入 token/请求 | 输出 token/请求 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1.1 | 142/142 | 2 | 0 | 2 (1.39%) | 0 | 1075.2 | 5311.6 |
| Q1.2 | 142/142 | 0 | 0 | 0 (0.00%) | 0 | 1072.5 | 5289.4 |
| Q1.3 | 142/142 | 0 | 0 | 0 (0.00%) | 0 | 1072.5 | 5149.6 |
| Q2 | 342/342 | 7 | 0 | 3 (0.86%) | 0 | 2134.3 | 4649.8 |
| Q3 | 142/142 | 1 | 0 | 0 (0.00%) | 0 | 1176.4 | 6763.9 |
| Q4 | 142/142 | 5 | 0 | 5 (3.40%) | 0 | 1034.5 | 6232.1 |
| Q5 | 75/75 | 1 | 0 | 1 (1.32%) | 0 | 670.6 | 5249.9 |
| 总计 | 1127/1127 | 16 | 0 | 11 (0.96%) | 0 | 1378.4 | 5382.6 |

16509.09 秒，共 1143 次请求，每分钟 4.2 次请求。

## gpt-oss-120b

| 请求类型 | 已判/逻辑调用 | 重试 | 未判 | 截断/请求 | 重试后仍截断 | 输入 token/请求 | 输出 token/请求 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1.1 | 142/142 | 0 | 0 | 0 (0.00%) | 0 | 1133.2 | 500.7 |
| Q1.2 | 142/142 | 0 | 0 | 0 (0.00%) | 0 | 1133.2 | 484.1 |
| Q1.3 | 142/142 | 0 | 0 | 0 (0.00%) | 0 | 1133.2 | 492.1 |
| Q2 | 342/342 | 0 | 0 | 0 (0.00%) | 0 | 2161.9 | 285.7 |
| Q3 | 142/142 | 0 | 0 | 0 (0.00%) | 0 | 1064.4 | 1243.1 |
| Q4 | 141/142 | 15 | 1 | 0 (0.00%) | 0 | 1073.8 | 801.3 |
| Q5 | 88/88 | 0 | 0 | 0 (0.00%) | 0 | 695.4 | 488.3 |
| 总计 | 1139/1140 | 15 | 1 | 0 (0.00%) | 0 | 1387.9 | 565.1 |

1745.46 秒，共 1155 次请求，每分钟 39.7 次请求。gpt-oss 复用 v13.4 的六条基线，当时与其余 38 条并发运行。计时从这六条最早的请求发出至最后一个响应结束。

## Qwen3.5 读链

| 请求类型 | 已判/逻辑调用 | 重试 | 未判 | 截断/请求 | 重试后仍截断 | 输入 token/请求 | 输出 token/请求 |
|---|---:|---:|---:|---:|---:|---:|---:|
| R_stage | 284/284 | 0 | 0 | 0 (0.00%) | 0 | 1571.6 | 5298.6 |
| R_whole | 24/24 | 1 | 0 | 0 (0.00%) | 0 | 2649.5 | 8130.9 |
| 总计 | 308/308 | 1 | 0 | 0 (0.00%) | 0 | 1658.8 | 5527.7 |

1947.10 秒，共 180 次请求，每分钟 5.5 次请求。计时和吞吐取续接窗口。汇总覆盖两段回执，续接复用 129 个已完成样本。

| 模型 | 两遍档位一致 | 两遍答案一致 |
|---|---:|---:|
| qwen | 61/71 | 67/71 |
| oss | 61/71 | 64/71 |

| 轨迹 | Qwen a 遍证据数 | gpt-oss a 遍证据数 | Qwen 链 | gpt-oss 链 |
|---|---:|---:|---|---|
| 205__rep1 | 17 | 10 | [a](results/qwen_v134/CHAIN/205__rep1/a.md) · [b](results/qwen_v134/CHAIN/205__rep1/b.md) | [a](results/oss_v134/CHAIN/205__rep1/a.md) · [b](results/oss_v134/CHAIN/205__rep1/b.md) |
| 18__rep1 | 11 | 7 | [a](results/qwen_v134/CHAIN/18__rep1/a.md) · [b](results/qwen_v134/CHAIN/18__rep1/b.md) | [a](results/oss_v134/CHAIN/18__rep1/a.md) · [b](results/oss_v134/CHAIN/18__rep1/b.md) |
| 853__rep1 | 5 | 2 | [a](results/qwen_v134/CHAIN/853__rep1/a.md) · [b](results/qwen_v134/CHAIN/853__rep1/b.md) | [a](results/oss_v134/CHAIN/853__rep1/a.md) · [b](results/oss_v134/CHAIN/853__rep1/b.md) |
| 270__rep1 | 29 | 11 | [a](results/qwen_v134/CHAIN/270__rep1/a.md) · [b](results/qwen_v134/CHAIN/270__rep1/b.md) | [a](results/oss_v134/CHAIN/270__rep1/a.md) · [b](results/oss_v134/CHAIN/270__rep1/b.md) |
| 301__rep1 | 16 | 4 | [a](results/qwen_v134/CHAIN/301__rep1/a.md) · [b](results/qwen_v134/CHAIN/301__rep1/b.md) | [a](results/oss_v134/CHAIN/301__rep1/a.md) · [b](results/oss_v134/CHAIN/301__rep1/b.md) |
| 183__rep1 | 10 | 1 | [a](results/qwen_v134/CHAIN/183__rep1/a.md) · [b](results/qwen_v134/CHAIN/183__rep1/b.md) | [a](results/oss_v134/CHAIN/183__rep1/a.md) · [b](results/oss_v134/CHAIN/183__rep1/b.md) |

[Qwen STATE](results/qwen_v134/STATE/) · [Qwen CONFIDENCE](results/qwen_v134/CONFIDENCE/) · [gpt-oss STATE](results/oss_v134/STATE/) · [gpt-oss CONFIDENCE](results/oss_v134/CONFIDENCE/)

[R_stage_a](results/reader_qwen/R_stage_a.jsonl) · [R_stage_b](results/reader_qwen/R_stage_b.jsonl) · [R_whole_a](results/reader_qwen/R_whole_a.jsonl) · [R_whole_b](results/reader_qwen/R_whole_b.jsonl)
