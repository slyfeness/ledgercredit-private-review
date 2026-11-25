# v13.1 双遍运行记录

| 调用 | 通过 | 重试 | 未判 | 截断 | 同设置重试 | 重试后仍截断 | Q3 多余键 | 平均输入 token | 平均输出 token | 用量回执 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q0 | 44/44 | 0 | 0 | 0 | 0 | 0 | 0 | 823.4 | 843.4 | 44/44 |
| Q1 | 1038/1038 | 1 | 0 | 0 | 0 | 0 | 0 | 1,057.5 | 604.3 | 1039/1039 |
| Q2 | 3014/3014 | 5 | 0 | 0 | 0 | 0 | 0 | 1,944.4 | 329.6 | 3019/3019 |
| Q3 | 1038/1038 | 3 | 0 | 0 | 0 | 0 | 580 | 1,140.6 | 1,265.1 | 1041/1041 |
| Q4 | 1036/1038 | 35 | 2 | 0 | 0 | 0 | 0 | 1,000.3 | 844.0 | 1073/1073 |
| Q5 | 582/582 | 0 | 0 | 0 | 0 | 0 | 0 | 621.5 | 473.8 | 582/582 |
| 合计 | 6752/6754 | 44 | 2 | 0 | 0 | 0 | 580 | 1,416.2 | 611.7 | 6798/6798 |

截断按实际请求计数。Q2 按单篇新文档统计。token 均值包含有用量回执的重试。旧 14 条沿用手写条件建链。

前缀缓存 token 命中率 **47.19%**（4,542,880/9,627,486）。

| 新 30 条 a 遍（365 步） | v13.1 | v13 |
|---|---:|---:|
| 平均每步事实数 | 0.84（307 条） | 2.22（811 条） |
| 没理会的事实占比 | 69.06%（212/307） | 83.35%（676/811） |
| 放过线索的步数 | 94 | 154 |

| 分组 | 档位一致 | 答案一致 | 低置信步数及占比 |
|---|---:|---:|---:|
| 旧 6 条 | 63/85 | 73/85 | 30/85（35.29%） |
| 留出 8 条 | 48/69 | 53/69 | 35/69（50.72%） |
| 新 30 条 | 287/365 | 329/365 | 103/365（28.22%） |

| 轨迹 | v13.1 a 遍证据 | v13 a 遍证据 | 放过正确线索（a 遍） | CHAIN | STATE | CONFIDENCE |
|---|---:|---:|---|---|---|---|
| 170__rep1 | 13 | 26 | — | [a](results_v131/CHAIN/170__rep1/a.md) · [b](results_v131/CHAIN/170__rep1/b.md) | [a](results_v131/STATE/170__rep1/a.jsonl) · [b](results_v131/STATE/170__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/170__rep1/CONFIDENCE.jsonl) |
| 205__rep1 | 14 | 23 | 第 1 步（排除） | [a](results_v131/CHAIN/205__rep1/a.md) · [b](results_v131/CHAIN/205__rep1/b.md) | [a](results_v131/STATE/205__rep1/a.jsonl) · [b](results_v131/STATE/205__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/205__rep1/CONFIDENCE.jsonl) |
| 853__rep1 | 2 | 5 | 第 4 步（排除）、第 11 步（排除） | [a](results_v131/CHAIN/853__rep1/a.md) · [b](results_v131/CHAIN/853__rep1/b.md) | [a](results_v131/STATE/853__rep1/a.jsonl) · [b](results_v131/STATE/853__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/853__rep1/CONFIDENCE.jsonl) |
| 18__rep1 | 6 | 11 | 第 1 步（返回原文） | [a](results_v131/CHAIN/18__rep1/a.md) · [b](results_v131/CHAIN/18__rep1/b.md) | [a](results_v131/STATE/18__rep1/a.jsonl) · [b](results_v131/STATE/18__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/18__rep1/CONFIDENCE.jsonl) |
| 55__rep1 | 8 | 29 | — | [a](results_v131/CHAIN/55__rep1/a.md) · [b](results_v131/CHAIN/55__rep1/b.md) | [a](results_v131/STATE/55__rep1/a.jsonl) · [b](results_v131/STATE/55__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/55__rep1/CONFIDENCE.jsonl) |
| 1190__rep1 | 19 | 43 | — | [a](results_v131/CHAIN/1190__rep1/a.md) · [b](results_v131/CHAIN/1190__rep1/b.md) | [a](results_v131/STATE/1190__rep1/a.jsonl) · [b](results_v131/STATE/1190__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/1190__rep1/CONFIDENCE.jsonl) |
| 270__rep1 | 15 | 23 | — | [a](results_v131/CHAIN/270__rep1/a.md) · [b](results_v131/CHAIN/270__rep1/b.md) | [a](results_v131/STATE/270__rep1/a.jsonl) · [b](results_v131/STATE/270__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/270__rep1/CONFIDENCE.jsonl) |
| 299__rep1 | 14 | 21 | 第 1 步（排除） | [a](results_v131/CHAIN/299__rep1/a.md) · [b](results_v131/CHAIN/299__rep1/b.md) | [a](results_v131/STATE/299__rep1/a.jsonl) · [b](results_v131/STATE/299__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/299__rep1/CONFIDENCE.jsonl) |
| 319__rep1 | 4 | 11 | 第 2 步（返回原文）、第 3 步（排除） | [a](results_v131/CHAIN/319__rep1/a.md) · [b](results_v131/CHAIN/319__rep1/b.md) | [a](results_v131/STATE/319__rep1/a.jsonl) · [b](results_v131/STATE/319__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/319__rep1/CONFIDENCE.jsonl) |
| 301__rep1 | 5 | 10 | — | [a](results_v131/CHAIN/301__rep1/a.md) · [b](results_v131/CHAIN/301__rep1/b.md) | [a](results_v131/STATE/301__rep1/a.jsonl) · [b](results_v131/STATE/301__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/301__rep1/CONFIDENCE.jsonl) |
| 405__rep1 | 3 | 8 | — | [a](results_v131/CHAIN/405__rep1/a.md) · [b](results_v131/CHAIN/405__rep1/b.md) | [a](results_v131/STATE/405__rep1/a.jsonl) · [b](results_v131/STATE/405__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/405__rep1/CONFIDENCE.jsonl) |
| 183__rep1 | 2 | 7 | — | [a](results_v131/CHAIN/183__rep1/a.md) · [b](results_v131/CHAIN/183__rep1/b.md) | [a](results_v131/STATE/183__rep1/a.jsonl) · [b](results_v131/STATE/183__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/183__rep1/CONFIDENCE.jsonl) |
| 233__rep1 | 6 | 3 | 第 1 步（返回原文）、第 2 步（证据） | [a](results_v131/CHAIN/233__rep1/a.md) · [b](results_v131/CHAIN/233__rep1/b.md) | [a](results_v131/STATE/233__rep1/a.jsonl) · [b](results_v131/STATE/233__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/233__rep1/CONFIDENCE.jsonl) |
| 342__rep1 | 0 | 10 | 第 1 步（返回原文） | [a](results_v131/CHAIN/342__rep1/a.md) · [b](results_v131/CHAIN/342__rep1/b.md) | [a](results_v131/STATE/342__rep1/a.jsonl) · [b](results_v131/STATE/342__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/342__rep1/CONFIDENCE.jsonl) |
| 724__rep1 | 18 | 40 | — | [a](results_v131/CHAIN/724__rep1/a.md) · [b](results_v131/CHAIN/724__rep1/b.md) | [a](results_v131/STATE/724__rep1/a.jsonl) · [b](results_v131/STATE/724__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/724__rep1/CONFIDENCE.jsonl) |
| 1122__rep1 | 0 | 9 | — | [a](results_v131/CHAIN/1122__rep1/a.md) · [b](results_v131/CHAIN/1122__rep1/b.md) | [a](results_v131/STATE/1122__rep1/a.jsonl) · [b](results_v131/STATE/1122__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/1122__rep1/CONFIDENCE.jsonl) |
| 20__rep1 | 11 | 38 | 第 8 步（排除）、第 15 步（排除） | [a](results_v131/CHAIN/20__rep1/a.md) · [b](results_v131/CHAIN/20__rep1/b.md) | [a](results_v131/STATE/20__rep1/a.jsonl) · [b](results_v131/STATE/20__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/20__rep1/CONFIDENCE.jsonl) |
| 69__rep1 | 6 | 22 | — | [a](results_v131/CHAIN/69__rep1/a.md) · [b](results_v131/CHAIN/69__rep1/b.md) | [a](results_v131/STATE/69__rep1/a.jsonl) · [b](results_v131/STATE/69__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/69__rep1/CONFIDENCE.jsonl) |
| 202__rep1 | 10 | 17 | — | [a](results_v131/CHAIN/202__rep1/a.md) · [b](results_v131/CHAIN/202__rep1/b.md) | [a](results_v131/STATE/202__rep1/a.jsonl) · [b](results_v131/STATE/202__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/202__rep1/CONFIDENCE.jsonl) |
| 377__rep1 | 12 | 20 | — | [a](results_v131/CHAIN/377__rep1/a.md) · [b](results_v131/CHAIN/377__rep1/b.md) | [a](results_v131/STATE/377__rep1/a.jsonl) · [b](results_v131/STATE/377__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/377__rep1/CONFIDENCE.jsonl) |
| 408__rep1 | 5 | 10 | — | [a](results_v131/CHAIN/408__rep1/a.md) · [b](results_v131/CHAIN/408__rep1/b.md) | [a](results_v131/STATE/408__rep1/a.jsonl) · [b](results_v131/STATE/408__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/408__rep1/CONFIDENCE.jsonl) |
| 506__rep1 | 11 | 20 | — | [a](results_v131/CHAIN/506__rep1/a.md) · [b](results_v131/CHAIN/506__rep1/b.md) | [a](results_v131/STATE/506__rep1/a.jsonl) · [b](results_v131/STATE/506__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/506__rep1/CONFIDENCE.jsonl) |
| 970__rep1 | 15 | 39 | 第 1 步（返回原文）、第 4 步（证据） | [a](results_v131/CHAIN/970__rep1/a.md) · [b](results_v131/CHAIN/970__rep1/b.md) | [a](results_v131/STATE/970__rep1/a.jsonl) · [b](results_v131/STATE/970__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/970__rep1/CONFIDENCE.jsonl) |
| 980__rep1 | 15 | 23 | — | [a](results_v131/CHAIN/980__rep1/a.md) · [b](results_v131/CHAIN/980__rep1/b.md) | [a](results_v131/STATE/980__rep1/a.jsonl) · [b](results_v131/STATE/980__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/980__rep1/CONFIDENCE.jsonl) |
| 1046__rep1 | 26 | 31 | — | [a](results_v131/CHAIN/1046__rep1/a.md) · [b](results_v131/CHAIN/1046__rep1/b.md) | [a](results_v131/STATE/1046__rep1/a.jsonl) · [b](results_v131/STATE/1046__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/1046__rep1/CONFIDENCE.jsonl) |
| 23__rep1 | 16 | 41 | — | [a](results_v131/CHAIN/23__rep1/a.md) · [b](results_v131/CHAIN/23__rep1/b.md) | [a](results_v131/STATE/23__rep1/a.jsonl) · [b](results_v131/STATE/23__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/23__rep1/CONFIDENCE.jsonl) |
| 85__rep1 | 1 | 42 | — | [a](results_v131/CHAIN/85__rep1/a.md) · [b](results_v131/CHAIN/85__rep1/b.md) | [a](results_v131/STATE/85__rep1/a.jsonl) · [b](results_v131/STATE/85__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/85__rep1/CONFIDENCE.jsonl) |
| 116__rep1 | 11 | 44 | — | [a](results_v131/CHAIN/116__rep1/a.md) · [b](results_v131/CHAIN/116__rep1/b.md) | [a](results_v131/STATE/116__rep1/a.jsonl) · [b](results_v131/STATE/116__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/116__rep1/CONFIDENCE.jsonl) |
| 138__rep1 | 10 | 36 | — | [a](results_v131/CHAIN/138__rep1/a.md) · [b](results_v131/CHAIN/138__rep1/b.md) | [a](results_v131/STATE/138__rep1/a.jsonl) · [b](results_v131/STATE/138__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/138__rep1/CONFIDENCE.jsonl) |
| 226__rep1 | 13 | 41 | — | [a](results_v131/CHAIN/226__rep1/a.md) · [b](results_v131/CHAIN/226__rep1/b.md) | [a](results_v131/STATE/226__rep1/a.jsonl) · [b](results_v131/STATE/226__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/226__rep1/CONFIDENCE.jsonl) |
| 228__rep1 | 15 | 42 | 第 2 步（返回原文） | [a](results_v131/CHAIN/228__rep1/a.md) · [b](results_v131/CHAIN/228__rep1/b.md) | [a](results_v131/STATE/228__rep1/a.jsonl) · [b](results_v131/STATE/228__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/228__rep1/CONFIDENCE.jsonl) |
| 261__rep1 | 10 | 26 | — | [a](results_v131/CHAIN/261__rep1/a.md) · [b](results_v131/CHAIN/261__rep1/b.md) | [a](results_v131/STATE/261__rep1/a.jsonl) · [b](results_v131/STATE/261__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/261__rep1/CONFIDENCE.jsonl) |
| 282__rep1 | 7 | 37 | — | [a](results_v131/CHAIN/282__rep1/a.md) · [b](results_v131/CHAIN/282__rep1/b.md) | [a](results_v131/STATE/282__rep1/a.jsonl) · [b](results_v131/STATE/282__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/282__rep1/CONFIDENCE.jsonl) |
| 410__rep1 | 4 | 30 | 第 5 步（返回原文） | [a](results_v131/CHAIN/410__rep1/a.md) · [b](results_v131/CHAIN/410__rep1/b.md) | [a](results_v131/STATE/410__rep1/a.jsonl) · [b](results_v131/STATE/410__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/410__rep1/CONFIDENCE.jsonl) |
| 427__rep1 | 25 | 67 | — | [a](results_v131/CHAIN/427__rep1/a.md) · [b](results_v131/CHAIN/427__rep1/b.md) | [a](results_v131/STATE/427__rep1/a.jsonl) · [b](results_v131/STATE/427__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/427__rep1/CONFIDENCE.jsonl) |
| 429__rep1 | 10 | 24 | — | [a](results_v131/CHAIN/429__rep1/a.md) · [b](results_v131/CHAIN/429__rep1/b.md) | [a](results_v131/STATE/429__rep1/a.jsonl) · [b](results_v131/STATE/429__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/429__rep1/CONFIDENCE.jsonl) |
| 495__rep1 | 14 | 13 | — | [a](results_v131/CHAIN/495__rep1/a.md) · [b](results_v131/CHAIN/495__rep1/b.md) | [a](results_v131/STATE/495__rep1/a.jsonl) · [b](results_v131/STATE/495__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/495__rep1/CONFIDENCE.jsonl) |
| 527__rep1 | 11 | 8 | 第 5 步（返回原文） | [a](results_v131/CHAIN/527__rep1/a.md) · [b](results_v131/CHAIN/527__rep1/b.md) | [a](results_v131/STATE/527__rep1/a.jsonl) · [b](results_v131/STATE/527__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/527__rep1/CONFIDENCE.jsonl) |
| 551__rep1 | 7 | 20 | 第 1 步（返回原文） | [a](results_v131/CHAIN/551__rep1/a.md) · [b](results_v131/CHAIN/551__rep1/b.md) | [a](results_v131/STATE/551__rep1/a.jsonl) · [b](results_v131/STATE/551__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/551__rep1/CONFIDENCE.jsonl) |
| 592__rep1 | 4 | 7 | — | [a](results_v131/CHAIN/592__rep1/a.md) · [b](results_v131/CHAIN/592__rep1/b.md) | [a](results_v131/STATE/592__rep1/a.jsonl) · [b](results_v131/STATE/592__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/592__rep1/CONFIDENCE.jsonl) |
| 599__rep1 | 8 | 10 | 第 4 步（排除） | [a](results_v131/CHAIN/599__rep1/a.md) · [b](results_v131/CHAIN/599__rep1/b.md) | [a](results_v131/STATE/599__rep1/a.jsonl) · [b](results_v131/STATE/599__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/599__rep1/CONFIDENCE.jsonl) |
| 624__rep1 | 0 | 0 | — | [a](results_v131/CHAIN/624__rep1/a.md) · [b](results_v131/CHAIN/624__rep1/b.md) | [a](results_v131/STATE/624__rep1/a.jsonl) · [b](results_v131/STATE/624__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/624__rep1/CONFIDENCE.jsonl) |
| 625__rep1 | 7 | 9 | 第 1 步（返回原文）、第 5 步（排除） | [a](results_v131/CHAIN/625__rep1/a.md) · [b](results_v131/CHAIN/625__rep1/b.md) | [a](results_v131/STATE/625__rep1/a.jsonl) · [b](results_v131/STATE/625__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/625__rep1/CONFIDENCE.jsonl) |
| 669__rep1 | 5 | 45 | — | [a](results_v131/CHAIN/669__rep1/a.md) · [b](results_v131/CHAIN/669__rep1/b.md) | [a](results_v131/STATE/669__rep1/a.jsonl) · [b](results_v131/STATE/669__rep1/b.jsonl) | [逐步比较](results_v131/CONFIDENCE/669__rep1/CONFIDENCE.jsonl) |

| 新轨迹 | v13.1 条件数（不含 A） | v13 条件数（不含 A） |
|---|---:|---:|
| 724__rep1 | 7 | 7 |
| 1122__rep1 | 5 | 5 |
| 20__rep1 | 6 | 8 |
| 69__rep1 | 3 | 6 |
| 202__rep1 | 6 | 7 |
| 377__rep1 | 6 | 6 |
| 408__rep1 | 4 | 7 |
| 506__rep1 | 5 | 7 |
| 970__rep1 | 7 | 7 |
| 980__rep1 | 4 | 4 |
| 1046__rep1 | 6 | 7 |
| 23__rep1 | 6 | 6 |
| 85__rep1 | 8 | 12 |
| 116__rep1 | 5 | 7 |
| 138__rep1 | 5 | 9 |
| 226__rep1 | 4 | 5 |
| 228__rep1 | 7 | 9 |
| 261__rep1 | 5 | 7 |
| 282__rep1 | 4 | 4 |
| 410__rep1 | 6 | 8 |
| 427__rep1 | 5 | 5 |
| 429__rep1 | 7 | 7 |
| 495__rep1 | 9 | 8 |
| 527__rep1 | 5 | 9 |
| 551__rep1 | 6 | 9 |
| 592__rep1 | 7 | 9 |
| 599__rep1 | 5 | 7 |
| 624__rep1 | 5 | 5 |
| 625__rep1 | 7 | 8 |
| 669__rep1 | 7 | 7 |

[STATE](results_v131/STATE/) · [CONFIDENCE](results_v131/CONFIDENCE/) · [选题清单](SELECTION_v13.json) · [新题条件与所问类型](CONDITIONS_v131_new.json) · [旧 14 条 Q0 对照](Q0_COMPARE_14.md)
