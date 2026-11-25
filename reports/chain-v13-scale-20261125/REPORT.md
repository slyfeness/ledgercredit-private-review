# v13 双遍运行记录

| 调用 | 通过 | 重试（含降级） | 未判 | 截断 | 降级 | 降级后仍截断 | Q3 多余键 | 平均输入 token | 平均输出 token | 用量回执 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q0 | 44/44 | 1 | 0 | 1 | 1 | 0 | 0 | 680.0 | 2,821.6 | 45/45 |
| Q1 | 1038/1038 | 16 | 0 | 16 | 16 | 0 | 0 | 1,102.4 | 2,503.1 | 1054/1054 |
| Q2 | 3014/3014 | 20 | 0 | 20 | 20 | 0 | 0 | 1,771.6 | 2,549.8 | 3034/3034 |
| Q3 | 1038/1038 | 58 | 0 | 52 | 52 | 0 | 110 | 1,552.7 | 5,227.3 | 1096/1096 |
| Q4 | 1035/1038 | 107 | 3 | 83 | 83 | 0 | 0 | 1,013.6 | 3,942.0 | 1145/1145 |
| Q5 | 613/613 | 5 | 0 | 5 | 5 | 0 | 0 | 653.4 | 2,071.6 | 618/618 |
| 合计 | 6782/6785 | 207 | 3 | 177 | 177 | 0 | 110 | 1,406.4 | 3,149.9 | 6992/6992 |

截断和降级按实际请求计数。Q2 按单篇新文档统计。token 均值按有用量回执的请求计算，包含重试。
Q0 复用 43 份已通过结果。183 的初次 high 截断和 medium 补跑都计入；其 Q0 仅进入旧题对照。

| 调用 | v13 旧 14 条平均输入 | v13 平均输出 | v12.3 medium 平均输入 | v12.3 平均输出 |
|---|---:|---:|---:|---:|
| Q0 | 701.3 | 3,801.3 | — | — |
| Q1 | 1,096.1 | 2,660.4 | 1,091.6 | 584.7 |
| Q2 | 1,765.8 | 2,543.9 | 1,681.0 | 431.4 |
| Q3 | 1,318.4 | 5,203.7 | 1,167.9 | 1,368.6 |
| Q4 | 1,007.3 | 4,824.6 | 1,011.5 | 951.9 |
| Q5 | 701.1 | 2,237.5 | 687.2 | 490.7 |

前缀缓存 token 命中率 **29.58%**（3,451,904/11,670,256），合并首次 Q0 与重启后的计数。

| 分组 | 档位一致 | 答案一致 | 低置信步数及占比 |
|---|---:|---:|---:|
| 旧 6 条 | 68/85 | 79/85 | 23/85（27.06%） |
| 留出 8 条 | 49/69 | 59/69 | 26/69（37.68%） |
| 新 30 条 | 266/365 | 333/365 | 122/365（33.42%） |

| 轨迹 | v13 a 遍证据 | v12.3 a 遍证据 | 放过正确线索（a 遍） | CHAIN | STATE | CONFIDENCE |
|---|---:|---:|---|---|---|---|
| 170__rep1 | 26 | 14 | — | [a](results_v13/CHAIN/170__rep1/a.md) · [b](results_v13/CHAIN/170__rep1/b.md) | [a](results_v13/STATE/170__rep1/a.jsonl) · [b](results_v13/STATE/170__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/170__rep1/CONFIDENCE.jsonl) |
| 205__rep1 | 23 | 16 | 第 1 步（排除） | [a](results_v13/CHAIN/205__rep1/a.md) · [b](results_v13/CHAIN/205__rep1/b.md) | [a](results_v13/STATE/205__rep1/a.jsonl) · [b](results_v13/STATE/205__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/205__rep1/CONFIDENCE.jsonl) |
| 853__rep1 | 5 | 2 | 第 4 步（排除）、第 8 步（排除）、第 12 步（排除）、第 14 步（排除） | [a](results_v13/CHAIN/853__rep1/a.md) · [b](results_v13/CHAIN/853__rep1/b.md) | [a](results_v13/STATE/853__rep1/a.jsonl) · [b](results_v13/STATE/853__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/853__rep1/CONFIDENCE.jsonl) |
| 18__rep1 | 11 | 8 | 第 1 步（返回原文） | [a](results_v13/CHAIN/18__rep1/a.md) · [b](results_v13/CHAIN/18__rep1/b.md) | [a](results_v13/STATE/18__rep1/a.jsonl) · [b](results_v13/STATE/18__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/18__rep1/CONFIDENCE.jsonl) |
| 55__rep1 | 29 | 15 | — | [a](results_v13/CHAIN/55__rep1/a.md) · [b](results_v13/CHAIN/55__rep1/b.md) | [a](results_v13/STATE/55__rep1/a.jsonl) · [b](results_v13/STATE/55__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/55__rep1/CONFIDENCE.jsonl) |
| 1190__rep1 | 43 | 39 | — | [a](results_v13/CHAIN/1190__rep1/a.md) · [b](results_v13/CHAIN/1190__rep1/b.md) | [a](results_v13/STATE/1190__rep1/a.jsonl) · [b](results_v13/STATE/1190__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/1190__rep1/CONFIDENCE.jsonl) |
| 270__rep1 | 23 | 18 | 第 4 步（证据） | [a](results_v13/CHAIN/270__rep1/a.md) · [b](results_v13/CHAIN/270__rep1/b.md) | [a](results_v13/STATE/270__rep1/a.jsonl) · [b](results_v13/STATE/270__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/270__rep1/CONFIDENCE.jsonl) |
| 299__rep1 | 21 | 11 | 第 1 步（排除 / 证据）、第 2 步（证据） | [a](results_v13/CHAIN/299__rep1/a.md) · [b](results_v13/CHAIN/299__rep1/b.md) | [a](results_v13/STATE/299__rep1/a.jsonl) · [b](results_v13/STATE/299__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/299__rep1/CONFIDENCE.jsonl) |
| 319__rep1 | 11 | 10 | 第 2 步（返回原文） | [a](results_v13/CHAIN/319__rep1/a.md) · [b](results_v13/CHAIN/319__rep1/b.md) | [a](results_v13/STATE/319__rep1/a.jsonl) · [b](results_v13/STATE/319__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/319__rep1/CONFIDENCE.jsonl) |
| 301__rep1 | 10 | 9 | — | [a](results_v13/CHAIN/301__rep1/a.md) · [b](results_v13/CHAIN/301__rep1/b.md) | [a](results_v13/STATE/301__rep1/a.jsonl) · [b](results_v13/STATE/301__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/301__rep1/CONFIDENCE.jsonl) |
| 405__rep1 | 8 | 4 | — | [a](results_v13/CHAIN/405__rep1/a.md) · [b](results_v13/CHAIN/405__rep1/b.md) | [a](results_v13/STATE/405__rep1/a.jsonl) · [b](results_v13/STATE/405__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/405__rep1/CONFIDENCE.jsonl) |
| 183__rep1 | 7 | 7 | — | [a](results_v13/CHAIN/183__rep1/a.md) · [b](results_v13/CHAIN/183__rep1/b.md) | [a](results_v13/STATE/183__rep1/a.jsonl) · [b](results_v13/STATE/183__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/183__rep1/CONFIDENCE.jsonl) |
| 233__rep1 | 3 | 0 | 第 1 步（返回原文） | [a](results_v13/CHAIN/233__rep1/a.md) · [b](results_v13/CHAIN/233__rep1/b.md) | [a](results_v13/STATE/233__rep1/a.jsonl) · [b](results_v13/STATE/233__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/233__rep1/CONFIDENCE.jsonl) |
| 342__rep1 | 10 | 2 | 第 1 步（返回原文） | [a](results_v13/CHAIN/342__rep1/a.md) · [b](results_v13/CHAIN/342__rep1/b.md) | [a](results_v13/STATE/342__rep1/a.jsonl) · [b](results_v13/STATE/342__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/342__rep1/CONFIDENCE.jsonl) |
| 724__rep1 | 40 | — | — | [a](results_v13/CHAIN/724__rep1/a.md) · [b](results_v13/CHAIN/724__rep1/b.md) | [a](results_v13/STATE/724__rep1/a.jsonl) · [b](results_v13/STATE/724__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/724__rep1/CONFIDENCE.jsonl) |
| 1122__rep1 | 9 | — | — | [a](results_v13/CHAIN/1122__rep1/a.md) · [b](results_v13/CHAIN/1122__rep1/b.md) | [a](results_v13/STATE/1122__rep1/a.jsonl) · [b](results_v13/STATE/1122__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/1122__rep1/CONFIDENCE.jsonl) |
| 20__rep1 | 38 | — | 第 8 步（排除） | [a](results_v13/CHAIN/20__rep1/a.md) · [b](results_v13/CHAIN/20__rep1/b.md) | [a](results_v13/STATE/20__rep1/a.jsonl) · [b](results_v13/STATE/20__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/20__rep1/CONFIDENCE.jsonl) |
| 69__rep1 | 22 | — | — | [a](results_v13/CHAIN/69__rep1/a.md) · [b](results_v13/CHAIN/69__rep1/b.md) | [a](results_v13/STATE/69__rep1/a.jsonl) · [b](results_v13/STATE/69__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/69__rep1/CONFIDENCE.jsonl) |
| 202__rep1 | 17 | — | — | [a](results_v13/CHAIN/202__rep1/a.md) · [b](results_v13/CHAIN/202__rep1/b.md) | [a](results_v13/STATE/202__rep1/a.jsonl) · [b](results_v13/STATE/202__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/202__rep1/CONFIDENCE.jsonl) |
| 377__rep1 | 20 | — | — | [a](results_v13/CHAIN/377__rep1/a.md) · [b](results_v13/CHAIN/377__rep1/b.md) | [a](results_v13/STATE/377__rep1/a.jsonl) · [b](results_v13/STATE/377__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/377__rep1/CONFIDENCE.jsonl) |
| 408__rep1 | 10 | — | — | [a](results_v13/CHAIN/408__rep1/a.md) · [b](results_v13/CHAIN/408__rep1/b.md) | [a](results_v13/STATE/408__rep1/a.jsonl) · [b](results_v13/STATE/408__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/408__rep1/CONFIDENCE.jsonl) |
| 506__rep1 | 20 | — | — | [a](results_v13/CHAIN/506__rep1/a.md) · [b](results_v13/CHAIN/506__rep1/b.md) | [a](results_v13/STATE/506__rep1/a.jsonl) · [b](results_v13/STATE/506__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/506__rep1/CONFIDENCE.jsonl) |
| 970__rep1 | 39 | — | — | [a](results_v13/CHAIN/970__rep1/a.md) · [b](results_v13/CHAIN/970__rep1/b.md) | [a](results_v13/STATE/970__rep1/a.jsonl) · [b](results_v13/STATE/970__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/970__rep1/CONFIDENCE.jsonl) |
| 980__rep1 | 23 | — | — | [a](results_v13/CHAIN/980__rep1/a.md) · [b](results_v13/CHAIN/980__rep1/b.md) | [a](results_v13/STATE/980__rep1/a.jsonl) · [b](results_v13/STATE/980__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/980__rep1/CONFIDENCE.jsonl) |
| 1046__rep1 | 31 | — | — | [a](results_v13/CHAIN/1046__rep1/a.md) · [b](results_v13/CHAIN/1046__rep1/b.md) | [a](results_v13/STATE/1046__rep1/a.jsonl) · [b](results_v13/STATE/1046__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/1046__rep1/CONFIDENCE.jsonl) |
| 23__rep1 | 41 | — | — | [a](results_v13/CHAIN/23__rep1/a.md) · [b](results_v13/CHAIN/23__rep1/b.md) | [a](results_v13/STATE/23__rep1/a.jsonl) · [b](results_v13/STATE/23__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/23__rep1/CONFIDENCE.jsonl) |
| 85__rep1 | 42 | — | — | [a](results_v13/CHAIN/85__rep1/a.md) · [b](results_v13/CHAIN/85__rep1/b.md) | [a](results_v13/STATE/85__rep1/a.jsonl) · [b](results_v13/STATE/85__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/85__rep1/CONFIDENCE.jsonl) |
| 116__rep1 | 44 | — | — | [a](results_v13/CHAIN/116__rep1/a.md) · [b](results_v13/CHAIN/116__rep1/b.md) | [a](results_v13/STATE/116__rep1/a.jsonl) · [b](results_v13/STATE/116__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/116__rep1/CONFIDENCE.jsonl) |
| 138__rep1 | 36 | — | — | [a](results_v13/CHAIN/138__rep1/a.md) · [b](results_v13/CHAIN/138__rep1/b.md) | [a](results_v13/STATE/138__rep1/a.jsonl) · [b](results_v13/STATE/138__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/138__rep1/CONFIDENCE.jsonl) |
| 226__rep1 | 41 | — | — | [a](results_v13/CHAIN/226__rep1/a.md) · [b](results_v13/CHAIN/226__rep1/b.md) | [a](results_v13/STATE/226__rep1/a.jsonl) · [b](results_v13/STATE/226__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/226__rep1/CONFIDENCE.jsonl) |
| 228__rep1 | 42 | — | 第 2 步（返回原文） | [a](results_v13/CHAIN/228__rep1/a.md) · [b](results_v13/CHAIN/228__rep1/b.md) | [a](results_v13/STATE/228__rep1/a.jsonl) · [b](results_v13/STATE/228__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/228__rep1/CONFIDENCE.jsonl) |
| 261__rep1 | 26 | — | — | [a](results_v13/CHAIN/261__rep1/a.md) · [b](results_v13/CHAIN/261__rep1/b.md) | [a](results_v13/STATE/261__rep1/a.jsonl) · [b](results_v13/STATE/261__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/261__rep1/CONFIDENCE.jsonl) |
| 282__rep1 | 37 | — | — | [a](results_v13/CHAIN/282__rep1/a.md) · [b](results_v13/CHAIN/282__rep1/b.md) | [a](results_v13/STATE/282__rep1/a.jsonl) · [b](results_v13/STATE/282__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/282__rep1/CONFIDENCE.jsonl) |
| 410__rep1 | 30 | — | 第 5 步（返回原文） | [a](results_v13/CHAIN/410__rep1/a.md) · [b](results_v13/CHAIN/410__rep1/b.md) | [a](results_v13/STATE/410__rep1/a.jsonl) · [b](results_v13/STATE/410__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/410__rep1/CONFIDENCE.jsonl) |
| 427__rep1 | 67 | — | 第 4 步（证据） | [a](results_v13/CHAIN/427__rep1/a.md) · [b](results_v13/CHAIN/427__rep1/b.md) | [a](results_v13/STATE/427__rep1/a.jsonl) · [b](results_v13/STATE/427__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/427__rep1/CONFIDENCE.jsonl) |
| 429__rep1 | 24 | — | — | [a](results_v13/CHAIN/429__rep1/a.md) · [b](results_v13/CHAIN/429__rep1/b.md) | [a](results_v13/STATE/429__rep1/a.jsonl) · [b](results_v13/STATE/429__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/429__rep1/CONFIDENCE.jsonl) |
| 495__rep1 | 13 | — | — | [a](results_v13/CHAIN/495__rep1/a.md) · [b](results_v13/CHAIN/495__rep1/b.md) | [a](results_v13/STATE/495__rep1/a.jsonl) · [b](results_v13/STATE/495__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/495__rep1/CONFIDENCE.jsonl) |
| 527__rep1 | 8 | — | 第 5 步（返回原文） | [a](results_v13/CHAIN/527__rep1/a.md) · [b](results_v13/CHAIN/527__rep1/b.md) | [a](results_v13/STATE/527__rep1/a.jsonl) · [b](results_v13/STATE/527__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/527__rep1/CONFIDENCE.jsonl) |
| 551__rep1 | 20 | — | 第 1 步（返回原文） | [a](results_v13/CHAIN/551__rep1/a.md) · [b](results_v13/CHAIN/551__rep1/b.md) | [a](results_v13/STATE/551__rep1/a.jsonl) · [b](results_v13/STATE/551__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/551__rep1/CONFIDENCE.jsonl) |
| 592__rep1 | 7 | — | — | [a](results_v13/CHAIN/592__rep1/a.md) · [b](results_v13/CHAIN/592__rep1/b.md) | [a](results_v13/STATE/592__rep1/a.jsonl) · [b](results_v13/STATE/592__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/592__rep1/CONFIDENCE.jsonl) |
| 599__rep1 | 10 | — | — | [a](results_v13/CHAIN/599__rep1/a.md) · [b](results_v13/CHAIN/599__rep1/b.md) | [a](results_v13/STATE/599__rep1/a.jsonl) · [b](results_v13/STATE/599__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/599__rep1/CONFIDENCE.jsonl) |
| 624__rep1 | 0 | — | — | [a](results_v13/CHAIN/624__rep1/a.md) · [b](results_v13/CHAIN/624__rep1/b.md) | [a](results_v13/STATE/624__rep1/a.jsonl) · [b](results_v13/STATE/624__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/624__rep1/CONFIDENCE.jsonl) |
| 625__rep1 | 9 | — | 第 1 步（返回原文）、第 5 步（排除） | [a](results_v13/CHAIN/625__rep1/a.md) · [b](results_v13/CHAIN/625__rep1/b.md) | [a](results_v13/STATE/625__rep1/a.jsonl) · [b](results_v13/STATE/625__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/625__rep1/CONFIDENCE.jsonl) |
| 669__rep1 | 45 | — | — | [a](results_v13/CHAIN/669__rep1/a.md) · [b](results_v13/CHAIN/669__rep1/b.md) | [a](results_v13/STATE/669__rep1/a.jsonl) · [b](results_v13/STATE/669__rep1/b.jsonl) | [逐步比较](results_v13/CONFIDENCE/669__rep1/CONFIDENCE.jsonl) |

[STATE](results_v13/STATE/) · [CONFIDENCE](results_v13/CONFIDENCE/) · [选题清单](SELECTION_v13.json) · [新题条件与所问类型](CONDITIONS_v13_new.json) · [旧 14 条 Q0 对照](Q0_COMPARE_14.md)
