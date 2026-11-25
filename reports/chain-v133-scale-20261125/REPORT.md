# v13.3 双遍运行记录

| 调用 | 通过 | 重试 | 未判 | 截断 | 重试后仍截断 | 平均输入 token | 平均输出 token |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q0（复用） | 0/0 | 0 | 0 | 0 | 0 | — | — |
| Q1.1 | 1038/1038 | 0 | 0 | 0 | 0 | 1,036.8 | 608.7 |
| Q1.2 | 1038/1038 | 0 | 0 | 0 | 0 | 1,036.8 | 594.9 |
| Q1.3 | 1038/1038 | 1 | 0 | 0 | 0 | 1,036.6 | 612.7 |
| Q2 | 3014/3014 | 2 | 0 | 0 | 0 | 2,032.7 | 334.0 |
| Q3 | 1038/1038 | 0 | 0 | 0 | 0 | 1,031.2 | 1,167.7 |
| Q4 | 1035/1038 | 46 | 3 | 0 | 0 | 1,001.7 | 835.4 |
| Q5 | 567/567 | 1 | 0 | 0 | 0 | 630.7 | 466.5 |
| 合计 | 8768/8771 | 50 | 3 | 0 | 0 | 1,346.2 | 598.1 |

截断按实际请求计数。token 均值含有用量回执的重试。Q2 按单篇文档统计。
前缀缓存 token 命中率 **57.78%**（6,861,504/11,874,545）。

| 分组 | v13.3 档位一致 | v13.1 档位一致 | v13.3 答案一致 | v13.1 答案一致 | v13.3 低置信 | v13.1 低置信 |
|---|---:|---:|---:|---:|---:|---:|
| 旧 6 条 | 67/85 | 63/85 | 77/85 | 73/85 | 23/85（27.06%） | 30/85（35.29%） |
| 留出 8 条 | 53/69 | 48/69 | 63/69 | 53/69 | 22/69（31.88%） | 35/69（50.72%） |
| 新 30 条 | 297/365 | 287/365 | 338/365 | 329/365 | 86/365（23.56%） | 103/365（28.22%） |

| 新 30 条 a 遍 | v13.3 | v13.1 |
|---|---:|---:|
| 平均每步事实数 | 0.63（229/365） | 0.84（307/365） |
| 没理会的事实占比 | 67.69%（155/229） | 69.06%（212/307） |
| 出现「放过线索」的步数 | 58 | 94 |
| 因 key 为空丢掉的事实 | 93 | —（未启用） |

Q1 投票（1038 步）　**三票一致 816**，**2 比 1 222**，相对首票改变 60 步（新增 22，去除 38）。

| 轨迹 | v13.3 a 遍证据 | v13.1 a 遍证据 | CHAIN | STATE | CONFIDENCE |
|---|---:|---:|---|---|---|
| 170__rep1 | 10 | 13 | [a](results_v133/CHAIN/170__rep1/a.md) · [b](results_v133/CHAIN/170__rep1/b.md) | [a](results_v133/STATE/170__rep1/a.jsonl) · [b](results_v133/STATE/170__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/170__rep1/CONFIDENCE.jsonl) |
| 205__rep1 | 9 | 14 | [a](results_v133/CHAIN/205__rep1/a.md) · [b](results_v133/CHAIN/205__rep1/b.md) | [a](results_v133/STATE/205__rep1/a.jsonl) · [b](results_v133/STATE/205__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/205__rep1/CONFIDENCE.jsonl) |
| 853__rep1 | 2 | 2 | [a](results_v133/CHAIN/853__rep1/a.md) · [b](results_v133/CHAIN/853__rep1/b.md) | [a](results_v133/STATE/853__rep1/a.jsonl) · [b](results_v133/STATE/853__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/853__rep1/CONFIDENCE.jsonl) |
| 18__rep1 | 4 | 6 | [a](results_v133/CHAIN/18__rep1/a.md) · [b](results_v133/CHAIN/18__rep1/b.md) | [a](results_v133/STATE/18__rep1/a.jsonl) · [b](results_v133/STATE/18__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/18__rep1/CONFIDENCE.jsonl) |
| 55__rep1 | 8 | 8 | [a](results_v133/CHAIN/55__rep1/a.md) · [b](results_v133/CHAIN/55__rep1/b.md) | [a](results_v133/STATE/55__rep1/a.jsonl) · [b](results_v133/STATE/55__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/55__rep1/CONFIDENCE.jsonl) |
| 1190__rep1 | 12 | 19 | [a](results_v133/CHAIN/1190__rep1/a.md) · [b](results_v133/CHAIN/1190__rep1/b.md) | [a](results_v133/STATE/1190__rep1/a.jsonl) · [b](results_v133/STATE/1190__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/1190__rep1/CONFIDENCE.jsonl) |
| 270__rep1 | 7 | 15 | [a](results_v133/CHAIN/270__rep1/a.md) · [b](results_v133/CHAIN/270__rep1/b.md) | [a](results_v133/STATE/270__rep1/a.jsonl) · [b](results_v133/STATE/270__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/270__rep1/CONFIDENCE.jsonl) |
| 299__rep1 | 13 | 14 | [a](results_v133/CHAIN/299__rep1/a.md) · [b](results_v133/CHAIN/299__rep1/b.md) | [a](results_v133/STATE/299__rep1/a.jsonl) · [b](results_v133/STATE/299__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/299__rep1/CONFIDENCE.jsonl) |
| 319__rep1 | 3 | 4 | [a](results_v133/CHAIN/319__rep1/a.md) · [b](results_v133/CHAIN/319__rep1/b.md) | [a](results_v133/STATE/319__rep1/a.jsonl) · [b](results_v133/STATE/319__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/319__rep1/CONFIDENCE.jsonl) |
| 301__rep1 | 6 | 5 | [a](results_v133/CHAIN/301__rep1/a.md) · [b](results_v133/CHAIN/301__rep1/b.md) | [a](results_v133/STATE/301__rep1/a.jsonl) · [b](results_v133/STATE/301__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/301__rep1/CONFIDENCE.jsonl) |
| 405__rep1 | 4 | 3 | [a](results_v133/CHAIN/405__rep1/a.md) · [b](results_v133/CHAIN/405__rep1/b.md) | [a](results_v133/STATE/405__rep1/a.jsonl) · [b](results_v133/STATE/405__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/405__rep1/CONFIDENCE.jsonl) |
| 183__rep1 | 3 | 2 | [a](results_v133/CHAIN/183__rep1/a.md) · [b](results_v133/CHAIN/183__rep1/b.md) | [a](results_v133/STATE/183__rep1/a.jsonl) · [b](results_v133/STATE/183__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/183__rep1/CONFIDENCE.jsonl) |
| 233__rep1 | 1 | 6 | [a](results_v133/CHAIN/233__rep1/a.md) · [b](results_v133/CHAIN/233__rep1/b.md) | [a](results_v133/STATE/233__rep1/a.jsonl) · [b](results_v133/STATE/233__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/233__rep1/CONFIDENCE.jsonl) |
| 342__rep1 | 1 | 0 | [a](results_v133/CHAIN/342__rep1/a.md) · [b](results_v133/CHAIN/342__rep1/b.md) | [a](results_v133/STATE/342__rep1/a.jsonl) · [b](results_v133/STATE/342__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/342__rep1/CONFIDENCE.jsonl) |
| 724__rep1 | 11 | 18 | [a](results_v133/CHAIN/724__rep1/a.md) · [b](results_v133/CHAIN/724__rep1/b.md) | [a](results_v133/STATE/724__rep1/a.jsonl) · [b](results_v133/STATE/724__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/724__rep1/CONFIDENCE.jsonl) |
| 1122__rep1 | 0 | 0 | [a](results_v133/CHAIN/1122__rep1/a.md) · [b](results_v133/CHAIN/1122__rep1/b.md) | [a](results_v133/STATE/1122__rep1/a.jsonl) · [b](results_v133/STATE/1122__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/1122__rep1/CONFIDENCE.jsonl) |
| 20__rep1 | 12 | 11 | [a](results_v133/CHAIN/20__rep1/a.md) · [b](results_v133/CHAIN/20__rep1/b.md) | [a](results_v133/STATE/20__rep1/a.jsonl) · [b](results_v133/STATE/20__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/20__rep1/CONFIDENCE.jsonl) |
| 69__rep1 | 3 | 6 | [a](results_v133/CHAIN/69__rep1/a.md) · [b](results_v133/CHAIN/69__rep1/b.md) | [a](results_v133/STATE/69__rep1/a.jsonl) · [b](results_v133/STATE/69__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/69__rep1/CONFIDENCE.jsonl) |
| 202__rep1 | 0 | 10 | [a](results_v133/CHAIN/202__rep1/a.md) · [b](results_v133/CHAIN/202__rep1/b.md) | [a](results_v133/STATE/202__rep1/a.jsonl) · [b](results_v133/STATE/202__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/202__rep1/CONFIDENCE.jsonl) |
| 377__rep1 | 15 | 12 | [a](results_v133/CHAIN/377__rep1/a.md) · [b](results_v133/CHAIN/377__rep1/b.md) | [a](results_v133/STATE/377__rep1/a.jsonl) · [b](results_v133/STATE/377__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/377__rep1/CONFIDENCE.jsonl) |
| 408__rep1 | 6 | 5 | [a](results_v133/CHAIN/408__rep1/a.md) · [b](results_v133/CHAIN/408__rep1/b.md) | [a](results_v133/STATE/408__rep1/a.jsonl) · [b](results_v133/STATE/408__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/408__rep1/CONFIDENCE.jsonl) |
| 506__rep1 | 10 | 11 | [a](results_v133/CHAIN/506__rep1/a.md) · [b](results_v133/CHAIN/506__rep1/b.md) | [a](results_v133/STATE/506__rep1/a.jsonl) · [b](results_v133/STATE/506__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/506__rep1/CONFIDENCE.jsonl) |
| 970__rep1 | 10 | 15 | [a](results_v133/CHAIN/970__rep1/a.md) · [b](results_v133/CHAIN/970__rep1/b.md) | [a](results_v133/STATE/970__rep1/a.jsonl) · [b](results_v133/STATE/970__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/970__rep1/CONFIDENCE.jsonl) |
| 980__rep1 | 7 | 15 | [a](results_v133/CHAIN/980__rep1/a.md) · [b](results_v133/CHAIN/980__rep1/b.md) | [a](results_v133/STATE/980__rep1/a.jsonl) · [b](results_v133/STATE/980__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/980__rep1/CONFIDENCE.jsonl) |
| 1046__rep1 | 16 | 26 | [a](results_v133/CHAIN/1046__rep1/a.md) · [b](results_v133/CHAIN/1046__rep1/b.md) | [a](results_v133/STATE/1046__rep1/a.jsonl) · [b](results_v133/STATE/1046__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/1046__rep1/CONFIDENCE.jsonl) |
| 23__rep1 | 16 | 16 | [a](results_v133/CHAIN/23__rep1/a.md) · [b](results_v133/CHAIN/23__rep1/b.md) | [a](results_v133/STATE/23__rep1/a.jsonl) · [b](results_v133/STATE/23__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/23__rep1/CONFIDENCE.jsonl) |
| 85__rep1 | 1 | 1 | [a](results_v133/CHAIN/85__rep1/a.md) · [b](results_v133/CHAIN/85__rep1/b.md) | [a](results_v133/STATE/85__rep1/a.jsonl) · [b](results_v133/STATE/85__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/85__rep1/CONFIDENCE.jsonl) |
| 116__rep1 | 11 | 11 | [a](results_v133/CHAIN/116__rep1/a.md) · [b](results_v133/CHAIN/116__rep1/b.md) | [a](results_v133/STATE/116__rep1/a.jsonl) · [b](results_v133/STATE/116__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/116__rep1/CONFIDENCE.jsonl) |
| 138__rep1 | 12 | 10 | [a](results_v133/CHAIN/138__rep1/a.md) · [b](results_v133/CHAIN/138__rep1/b.md) | [a](results_v133/STATE/138__rep1/a.jsonl) · [b](results_v133/STATE/138__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/138__rep1/CONFIDENCE.jsonl) |
| 226__rep1 | 3 | 13 | [a](results_v133/CHAIN/226__rep1/a.md) · [b](results_v133/CHAIN/226__rep1/b.md) | [a](results_v133/STATE/226__rep1/a.jsonl) · [b](results_v133/STATE/226__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/226__rep1/CONFIDENCE.jsonl) |
| 228__rep1 | 11 | 15 | [a](results_v133/CHAIN/228__rep1/a.md) · [b](results_v133/CHAIN/228__rep1/b.md) | [a](results_v133/STATE/228__rep1/a.jsonl) · [b](results_v133/STATE/228__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/228__rep1/CONFIDENCE.jsonl) |
| 261__rep1 | 7 | 10 | [a](results_v133/CHAIN/261__rep1/a.md) · [b](results_v133/CHAIN/261__rep1/b.md) | [a](results_v133/STATE/261__rep1/a.jsonl) · [b](results_v133/STATE/261__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/261__rep1/CONFIDENCE.jsonl) |
| 282__rep1 | 11 | 7 | [a](results_v133/CHAIN/282__rep1/a.md) · [b](results_v133/CHAIN/282__rep1/b.md) | [a](results_v133/STATE/282__rep1/a.jsonl) · [b](results_v133/STATE/282__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/282__rep1/CONFIDENCE.jsonl) |
| 410__rep1 | 11 | 4 | [a](results_v133/CHAIN/410__rep1/a.md) · [b](results_v133/CHAIN/410__rep1/b.md) | [a](results_v133/STATE/410__rep1/a.jsonl) · [b](results_v133/STATE/410__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/410__rep1/CONFIDENCE.jsonl) |
| 427__rep1 | 12 | 25 | [a](results_v133/CHAIN/427__rep1/a.md) · [b](results_v133/CHAIN/427__rep1/b.md) | [a](results_v133/STATE/427__rep1/a.jsonl) · [b](results_v133/STATE/427__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/427__rep1/CONFIDENCE.jsonl) |
| 429__rep1 | 9 | 10 | [a](results_v133/CHAIN/429__rep1/a.md) · [b](results_v133/CHAIN/429__rep1/b.md) | [a](results_v133/STATE/429__rep1/a.jsonl) · [b](results_v133/STATE/429__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/429__rep1/CONFIDENCE.jsonl) |
| 495__rep1 | 7 | 14 | [a](results_v133/CHAIN/495__rep1/a.md) · [b](results_v133/CHAIN/495__rep1/b.md) | [a](results_v133/STATE/495__rep1/a.jsonl) · [b](results_v133/STATE/495__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/495__rep1/CONFIDENCE.jsonl) |
| 527__rep1 | 7 | 11 | [a](results_v133/CHAIN/527__rep1/a.md) · [b](results_v133/CHAIN/527__rep1/b.md) | [a](results_v133/STATE/527__rep1/a.jsonl) · [b](results_v133/STATE/527__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/527__rep1/CONFIDENCE.jsonl) |
| 551__rep1 | 5 | 7 | [a](results_v133/CHAIN/551__rep1/a.md) · [b](results_v133/CHAIN/551__rep1/b.md) | [a](results_v133/STATE/551__rep1/a.jsonl) · [b](results_v133/STATE/551__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/551__rep1/CONFIDENCE.jsonl) |
| 592__rep1 | 0 | 4 | [a](results_v133/CHAIN/592__rep1/a.md) · [b](results_v133/CHAIN/592__rep1/b.md) | [a](results_v133/STATE/592__rep1/a.jsonl) · [b](results_v133/STATE/592__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/592__rep1/CONFIDENCE.jsonl) |
| 599__rep1 | 5 | 8 | [a](results_v133/CHAIN/599__rep1/a.md) · [b](results_v133/CHAIN/599__rep1/b.md) | [a](results_v133/STATE/599__rep1/a.jsonl) · [b](results_v133/STATE/599__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/599__rep1/CONFIDENCE.jsonl) |
| 624__rep1 | 0 | 0 | [a](results_v133/CHAIN/624__rep1/a.md) · [b](results_v133/CHAIN/624__rep1/b.md) | [a](results_v133/STATE/624__rep1/a.jsonl) · [b](results_v133/STATE/624__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/624__rep1/CONFIDENCE.jsonl) |
| 625__rep1 | 5 | 7 | [a](results_v133/CHAIN/625__rep1/a.md) · [b](results_v133/CHAIN/625__rep1/b.md) | [a](results_v133/STATE/625__rep1/a.jsonl) · [b](results_v133/STATE/625__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/625__rep1/CONFIDENCE.jsonl) |
| 669__rep1 | 6 | 5 | [a](results_v133/CHAIN/669__rep1/a.md) · [b](results_v133/CHAIN/669__rep1/b.md) | [a](results_v133/STATE/669__rep1/a.jsonl) · [b](results_v133/STATE/669__rep1/b.jsonl) | [逐步比较](results_v133/CONFIDENCE/669__rep1/CONFIDENCE.jsonl) |

[CHAIN](results_v133/CHAIN/) · [STATE](results_v133/STATE/) · [CONFIDENCE](results_v133/CONFIDENCE/)
