# v13.4 双遍运行记录

| 调用 | 通过 | 重试 | 未判 | 截断 | 重试后仍截断 | 平均输入 token | 平均输出 token |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q0（复用） | 0/0 | 0 | 0 | 0 | 0 | — | — |
| Q1.1 | 1038/1038 | 0 | 0 | 0 | 0 | 1,048.4 | 606.9 |
| Q1.2 | 1038/1038 | 0 | 0 | 0 | 0 | 1,048.4 | 596.5 |
| Q1.3 | 1038/1038 | 0 | 0 | 0 | 0 | 1,048.4 | 608.0 |
| Q2 | 3014/3014 | 10 | 0 | 0 | 0 | 2,109.5 | 326.1 |
| Q3 | 1038/1038 | 1 | 0 | 0 | 0 | 1,115.4 | 1,220.8 |
| Q4 | 1037/1038 | 36 | 1 | 0 | 0 | 1,001.3 | 810.2 |
| Q5 | 538/538 | 0 | 0 | 0 | 0 | 620.0 | 473.7 |
| 合计 | 8741/8742 | 47 | 1 | 0 | 0 | 1,389.5 | 598.5 |

前缀缓存 token 命中率 **57.98%**（7,080,112/12,211,918）。

| 分组 | 版本 | 档位一致 | 答案一致 | 低置信步数与占比 |
|---|---|---:|---:|---:|
| 旧 6 条 | v13.4 | 67/85 | 79/85 | 22/85（25.88%） |
| 旧 6 条 | v13.3 | 67/85 | 77/85 | 23/85（27.06%） |
| 旧 6 条 | v13.1 | 63/85 | 73/85 | 30/85（35.29%） |
| 留出 8 条 | v13.4 | 57/69 | 55/69 | 24/69（34.78%） |
| 留出 8 条 | v13.3 | 53/69 | 63/69 | 22/69（31.88%） |
| 留出 8 条 | v13.1 | 48/69 | 53/69 | 35/69（50.72%） |
| 新 30 条 | v13.4 | 285/365 | 333/365 | 104/365（28.49%） |
| 新 30 条 | v13.3 | 297/365 | 338/365 | 86/365（23.56%） |
| 新 30 条 | v13.1 | 287/365 | 329/365 | 103/365（28.22%） |

| 新 30 条 a 遍 | v13.4 | v13.3 | v13.1 |
|---|---:|---:|---:|
| 平均每步事实数 | 0.78（285/365） | 0.63（229/365） | 0.84（307/365） |
| broad 为是的事实占比 | 0.00%（0/285） | — | — |
| 没理会的事实占比 | 72.98%（208/285） | 67.69%（155/229） | 69.06%（212/307） |
| 出现「放过线索」的步数 | 66 | 58 | 94 |

Q1 投票（1038 步）三票一致 812 步，2 比 1 有 226 步，多数票相对首票改变 82 步。

| 轨迹 | v13.4 a 遍证据 | v13.3 a 遍证据 | CHAIN | STATE | CONFIDENCE |
|---|---:|---:|---|---|---|
| 170__rep1 | 11 | 10 | [a](results_v134/CHAIN/170__rep1/a.md) · [b](results_v134/CHAIN/170__rep1/b.md) | [a](results_v134/STATE/170__rep1/a.jsonl) · [b](results_v134/STATE/170__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/170__rep1/CONFIDENCE.jsonl) |
| 205__rep1 | 10 | 9 | [a](results_v134/CHAIN/205__rep1/a.md) · [b](results_v134/CHAIN/205__rep1/b.md) | [a](results_v134/STATE/205__rep1/a.jsonl) · [b](results_v134/STATE/205__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/205__rep1/CONFIDENCE.jsonl) |
| 853__rep1 | 2 | 2 | [a](results_v134/CHAIN/853__rep1/a.md) · [b](results_v134/CHAIN/853__rep1/b.md) | [a](results_v134/STATE/853__rep1/a.jsonl) · [b](results_v134/STATE/853__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/853__rep1/CONFIDENCE.jsonl) |
| 18__rep1 | 7 | 4 | [a](results_v134/CHAIN/18__rep1/a.md) · [b](results_v134/CHAIN/18__rep1/b.md) | [a](results_v134/STATE/18__rep1/a.jsonl) · [b](results_v134/STATE/18__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/18__rep1/CONFIDENCE.jsonl) |
| 55__rep1 | 9 | 8 | [a](results_v134/CHAIN/55__rep1/a.md) · [b](results_v134/CHAIN/55__rep1/b.md) | [a](results_v134/STATE/55__rep1/a.jsonl) · [b](results_v134/STATE/55__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/55__rep1/CONFIDENCE.jsonl) |
| 1190__rep1 | 18 | 12 | [a](results_v134/CHAIN/1190__rep1/a.md) · [b](results_v134/CHAIN/1190__rep1/b.md) | [a](results_v134/STATE/1190__rep1/a.jsonl) · [b](results_v134/STATE/1190__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/1190__rep1/CONFIDENCE.jsonl) |
| 270__rep1 | 11 | 7 | [a](results_v134/CHAIN/270__rep1/a.md) · [b](results_v134/CHAIN/270__rep1/b.md) | [a](results_v134/STATE/270__rep1/a.jsonl) · [b](results_v134/STATE/270__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/270__rep1/CONFIDENCE.jsonl) |
| 299__rep1 | 12 | 13 | [a](results_v134/CHAIN/299__rep1/a.md) · [b](results_v134/CHAIN/299__rep1/b.md) | [a](results_v134/STATE/299__rep1/a.jsonl) · [b](results_v134/STATE/299__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/299__rep1/CONFIDENCE.jsonl) |
| 319__rep1 | 6 | 3 | [a](results_v134/CHAIN/319__rep1/a.md) · [b](results_v134/CHAIN/319__rep1/b.md) | [a](results_v134/STATE/319__rep1/a.jsonl) · [b](results_v134/STATE/319__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/319__rep1/CONFIDENCE.jsonl) |
| 301__rep1 | 4 | 6 | [a](results_v134/CHAIN/301__rep1/a.md) · [b](results_v134/CHAIN/301__rep1/b.md) | [a](results_v134/STATE/301__rep1/a.jsonl) · [b](results_v134/STATE/301__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/301__rep1/CONFIDENCE.jsonl) |
| 405__rep1 | 4 | 4 | [a](results_v134/CHAIN/405__rep1/a.md) · [b](results_v134/CHAIN/405__rep1/b.md) | [a](results_v134/STATE/405__rep1/a.jsonl) · [b](results_v134/STATE/405__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/405__rep1/CONFIDENCE.jsonl) |
| 183__rep1 | 1 | 3 | [a](results_v134/CHAIN/183__rep1/a.md) · [b](results_v134/CHAIN/183__rep1/b.md) | [a](results_v134/STATE/183__rep1/a.jsonl) · [b](results_v134/STATE/183__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/183__rep1/CONFIDENCE.jsonl) |
| 233__rep1 | 1 | 1 | [a](results_v134/CHAIN/233__rep1/a.md) · [b](results_v134/CHAIN/233__rep1/b.md) | [a](results_v134/STATE/233__rep1/a.jsonl) · [b](results_v134/STATE/233__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/233__rep1/CONFIDENCE.jsonl) |
| 342__rep1 | 0 | 1 | [a](results_v134/CHAIN/342__rep1/a.md) · [b](results_v134/CHAIN/342__rep1/b.md) | [a](results_v134/STATE/342__rep1/a.jsonl) · [b](results_v134/STATE/342__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/342__rep1/CONFIDENCE.jsonl) |
| 724__rep1 | 23 | 11 | [a](results_v134/CHAIN/724__rep1/a.md) · [b](results_v134/CHAIN/724__rep1/b.md) | [a](results_v134/STATE/724__rep1/a.jsonl) · [b](results_v134/STATE/724__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/724__rep1/CONFIDENCE.jsonl) |
| 1122__rep1 | 0 | 0 | [a](results_v134/CHAIN/1122__rep1/a.md) · [b](results_v134/CHAIN/1122__rep1/b.md) | [a](results_v134/STATE/1122__rep1/a.jsonl) · [b](results_v134/STATE/1122__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/1122__rep1/CONFIDENCE.jsonl) |
| 20__rep1 | 14 | 12 | [a](results_v134/CHAIN/20__rep1/a.md) · [b](results_v134/CHAIN/20__rep1/b.md) | [a](results_v134/STATE/20__rep1/a.jsonl) · [b](results_v134/STATE/20__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/20__rep1/CONFIDENCE.jsonl) |
| 69__rep1 | 2 | 3 | [a](results_v134/CHAIN/69__rep1/a.md) · [b](results_v134/CHAIN/69__rep1/b.md) | [a](results_v134/STATE/69__rep1/a.jsonl) · [b](results_v134/STATE/69__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/69__rep1/CONFIDENCE.jsonl) |
| 202__rep1 | 5 | 0 | [a](results_v134/CHAIN/202__rep1/a.md) · [b](results_v134/CHAIN/202__rep1/b.md) | [a](results_v134/STATE/202__rep1/a.jsonl) · [b](results_v134/STATE/202__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/202__rep1/CONFIDENCE.jsonl) |
| 377__rep1 | 9 | 15 | [a](results_v134/CHAIN/377__rep1/a.md) · [b](results_v134/CHAIN/377__rep1/b.md) | [a](results_v134/STATE/377__rep1/a.jsonl) · [b](results_v134/STATE/377__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/377__rep1/CONFIDENCE.jsonl) |
| 408__rep1 | 4 | 6 | [a](results_v134/CHAIN/408__rep1/a.md) · [b](results_v134/CHAIN/408__rep1/b.md) | [a](results_v134/STATE/408__rep1/a.jsonl) · [b](results_v134/STATE/408__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/408__rep1/CONFIDENCE.jsonl) |
| 506__rep1 | 10 | 10 | [a](results_v134/CHAIN/506__rep1/a.md) · [b](results_v134/CHAIN/506__rep1/b.md) | [a](results_v134/STATE/506__rep1/a.jsonl) · [b](results_v134/STATE/506__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/506__rep1/CONFIDENCE.jsonl) |
| 970__rep1 | 17 | 10 | [a](results_v134/CHAIN/970__rep1/a.md) · [b](results_v134/CHAIN/970__rep1/b.md) | [a](results_v134/STATE/970__rep1/a.jsonl) · [b](results_v134/STATE/970__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/970__rep1/CONFIDENCE.jsonl) |
| 980__rep1 | 7 | 7 | [a](results_v134/CHAIN/980__rep1/a.md) · [b](results_v134/CHAIN/980__rep1/b.md) | [a](results_v134/STATE/980__rep1/a.jsonl) · [b](results_v134/STATE/980__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/980__rep1/CONFIDENCE.jsonl) |
| 1046__rep1 | 18 | 16 | [a](results_v134/CHAIN/1046__rep1/a.md) · [b](results_v134/CHAIN/1046__rep1/b.md) | [a](results_v134/STATE/1046__rep1/a.jsonl) · [b](results_v134/STATE/1046__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/1046__rep1/CONFIDENCE.jsonl) |
| 23__rep1 | 21 | 16 | [a](results_v134/CHAIN/23__rep1/a.md) · [b](results_v134/CHAIN/23__rep1/b.md) | [a](results_v134/STATE/23__rep1/a.jsonl) · [b](results_v134/STATE/23__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/23__rep1/CONFIDENCE.jsonl) |
| 85__rep1 | 3 | 1 | [a](results_v134/CHAIN/85__rep1/a.md) · [b](results_v134/CHAIN/85__rep1/b.md) | [a](results_v134/STATE/85__rep1/a.jsonl) · [b](results_v134/STATE/85__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/85__rep1/CONFIDENCE.jsonl) |
| 116__rep1 | 14 | 11 | [a](results_v134/CHAIN/116__rep1/a.md) · [b](results_v134/CHAIN/116__rep1/b.md) | [a](results_v134/STATE/116__rep1/a.jsonl) · [b](results_v134/STATE/116__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/116__rep1/CONFIDENCE.jsonl) |
| 138__rep1 | 7 | 12 | [a](results_v134/CHAIN/138__rep1/a.md) · [b](results_v134/CHAIN/138__rep1/b.md) | [a](results_v134/STATE/138__rep1/a.jsonl) · [b](results_v134/STATE/138__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/138__rep1/CONFIDENCE.jsonl) |
| 226__rep1 | 14 | 3 | [a](results_v134/CHAIN/226__rep1/a.md) · [b](results_v134/CHAIN/226__rep1/b.md) | [a](results_v134/STATE/226__rep1/a.jsonl) · [b](results_v134/STATE/226__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/226__rep1/CONFIDENCE.jsonl) |
| 228__rep1 | 8 | 11 | [a](results_v134/CHAIN/228__rep1/a.md) · [b](results_v134/CHAIN/228__rep1/b.md) | [a](results_v134/STATE/228__rep1/a.jsonl) · [b](results_v134/STATE/228__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/228__rep1/CONFIDENCE.jsonl) |
| 261__rep1 | 14 | 7 | [a](results_v134/CHAIN/261__rep1/a.md) · [b](results_v134/CHAIN/261__rep1/b.md) | [a](results_v134/STATE/261__rep1/a.jsonl) · [b](results_v134/STATE/261__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/261__rep1/CONFIDENCE.jsonl) |
| 282__rep1 | 17 | 11 | [a](results_v134/CHAIN/282__rep1/a.md) · [b](results_v134/CHAIN/282__rep1/b.md) | [a](results_v134/STATE/282__rep1/a.jsonl) · [b](results_v134/STATE/282__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/282__rep1/CONFIDENCE.jsonl) |
| 410__rep1 | 9 | 11 | [a](results_v134/CHAIN/410__rep1/a.md) · [b](results_v134/CHAIN/410__rep1/b.md) | [a](results_v134/STATE/410__rep1/a.jsonl) · [b](results_v134/STATE/410__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/410__rep1/CONFIDENCE.jsonl) |
| 427__rep1 | 19 | 12 | [a](results_v134/CHAIN/427__rep1/a.md) · [b](results_v134/CHAIN/427__rep1/b.md) | [a](results_v134/STATE/427__rep1/a.jsonl) · [b](results_v134/STATE/427__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/427__rep1/CONFIDENCE.jsonl) |
| 429__rep1 | 6 | 9 | [a](results_v134/CHAIN/429__rep1/a.md) · [b](results_v134/CHAIN/429__rep1/b.md) | [a](results_v134/STATE/429__rep1/a.jsonl) · [b](results_v134/STATE/429__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/429__rep1/CONFIDENCE.jsonl) |
| 495__rep1 | 9 | 7 | [a](results_v134/CHAIN/495__rep1/a.md) · [b](results_v134/CHAIN/495__rep1/b.md) | [a](results_v134/STATE/495__rep1/a.jsonl) · [b](results_v134/STATE/495__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/495__rep1/CONFIDENCE.jsonl) |
| 527__rep1 | 8 | 7 | [a](results_v134/CHAIN/527__rep1/a.md) · [b](results_v134/CHAIN/527__rep1/b.md) | [a](results_v134/STATE/527__rep1/a.jsonl) · [b](results_v134/STATE/527__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/527__rep1/CONFIDENCE.jsonl) |
| 551__rep1 | 3 | 5 | [a](results_v134/CHAIN/551__rep1/a.md) · [b](results_v134/CHAIN/551__rep1/b.md) | [a](results_v134/STATE/551__rep1/a.jsonl) · [b](results_v134/STATE/551__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/551__rep1/CONFIDENCE.jsonl) |
| 592__rep1 | 1 | 0 | [a](results_v134/CHAIN/592__rep1/a.md) · [b](results_v134/CHAIN/592__rep1/b.md) | [a](results_v134/STATE/592__rep1/a.jsonl) · [b](results_v134/STATE/592__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/592__rep1/CONFIDENCE.jsonl) |
| 599__rep1 | 8 | 5 | [a](results_v134/CHAIN/599__rep1/a.md) · [b](results_v134/CHAIN/599__rep1/b.md) | [a](results_v134/STATE/599__rep1/a.jsonl) · [b](results_v134/STATE/599__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/599__rep1/CONFIDENCE.jsonl) |
| 624__rep1 | 0 | 0 | [a](results_v134/CHAIN/624__rep1/a.md) · [b](results_v134/CHAIN/624__rep1/b.md) | [a](results_v134/STATE/624__rep1/a.jsonl) · [b](results_v134/STATE/624__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/624__rep1/CONFIDENCE.jsonl) |
| 625__rep1 | 10 | 5 | [a](results_v134/CHAIN/625__rep1/a.md) · [b](results_v134/CHAIN/625__rep1/b.md) | [a](results_v134/STATE/625__rep1/a.jsonl) · [b](results_v134/STATE/625__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/625__rep1/CONFIDENCE.jsonl) |
| 669__rep1 | 5 | 6 | [a](results_v134/CHAIN/669__rep1/a.md) · [b](results_v134/CHAIN/669__rep1/b.md) | [a](results_v134/STATE/669__rep1/a.jsonl) · [b](results_v134/STATE/669__rep1/b.jsonl) | [核对](results_v134/CONFIDENCE/669__rep1/CONFIDENCE.jsonl) |

[CHAIN](results_v134/CHAIN/) · [STATE](results_v134/STATE/) · [CONFIDENCE](results_v134/CONFIDENCE/)
