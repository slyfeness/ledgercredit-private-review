# E2E-40-01 · 40 题审查索引

[报告](REPORT.md) · [异常定位](EXCEPTIONS.md) · [机器可读信号](SIGNALS/) · [输入清单](ROSTER.json)

每题文档包含生成过程、请求、输出、原始位置和映射。BCPNEW20 的 09、16、17 仅限固定输入 M3，需求栏记为 —。

## NEW20C

| 题目 | 条件 | 轮数 | 调用 | 需求 | P-ret | P-use | E | O | W | STATE | 异常索引 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [new20c_01](READ/new20c_01.md) | NEW20C | 3 | 2 | 4 | 2 | 1 | 2 | 0 | 0 | 3 | [记录](SIGNALS/new20c_01.json) |
| [new20c_02](READ/new20c_02.md) | NEW20C | 2 | 2 | 3 | 2 | 3 | 0 | 0 | 0 | 3 | [记录](SIGNALS/new20c_02.json) |
| [new20c_03](READ/new20c_03.md) | NEW20C | 5 | 20 | 6 | 2 | 1 | 2 | 0 | 4 | 2 | [记录](SIGNALS/new20c_03.json) |
| [new20c_04](READ/new20c_04.md) | NEW20C | 2 | 1 | 3 | 2 | 3 | 0 | 0 | 0 | 0 | [记录](SIGNALS/new20c_04.json) |
| [new20c_05](READ/new20c_05.md) | NEW20C | 5 | 4 | 3 | 3 | 3 | 0 | 0 | 0 | 3 | [记录](SIGNALS/new20c_05.json) |
| [new20c_06](READ/new20c_06.md) | NEW20C | 20 | 20 | 10 | 0 | 0 | 2 | 0 | 9 | 0 | [记录](SIGNALS/new20c_06.json) |
| [new20c_07](READ/new20c_07.md) | NEW20C | 7 | 6 | 7 | 4 | 4 | 1 | 0 | 3 | 6 | [记录](SIGNALS/new20c_07.json) |
| [new20c_08](READ/new20c_08.md) | NEW20C | 18 | 18 | 7 | 3 | 3 | 0 | 0 | 9 | 4 | [记录](SIGNALS/new20c_08.json) |
| [new20c_09](READ/new20c_09.md) | NEW20C | 9 | 8 | 3 | 0 | 0 | 3 | 0 | 3 | 0 | [记录](SIGNALS/new20c_09.json) |
| [new20c_10](READ/new20c_10.md) | NEW20C | 17 | 16 | 9 | 6 | 6 | 1 | 0 | 8 | 7 | [记录](SIGNALS/new20c_10.json) |
| [new20c_11](READ/new20c_11.md) | NEW20C · 仅 U6T | 4 | 3 | 3 | — | — | — | — | — | — | [第二项缺少 id，M2、M3 未运行](SIGNALS/new20c_11.json) |
| [new20c_12](READ/new20c_12.md) | NEW20C | 2 | 2 | 3 | 3 | 3 | 0 | 0 | 0 | 3 | [记录](SIGNALS/new20c_12.json) |
| [new20c_13](READ/new20c_13.md) | NEW20C | 19 | 19 | 7 | 5 | 4 | 0 | 0 | 13 | 0 | [记录](SIGNALS/new20c_13.json) |
| [new20c_14](READ/new20c_14.md) | NEW20C | 5 | 4 | 3 | 1 | 1 | 1 | 0 | 1 | 1 | [记录](SIGNALS/new20c_14.json) |
| [new20c_15](READ/new20c_15.md) | NEW20C | 2 | 1 | 5 | 0 | 0 | 1 | 0 | 1 | 0 | [记录](SIGNALS/new20c_15.json) |
| [new20c_16](READ/new20c_16.md) | NEW20C | 19 | 19 | 10 | 2 | 1 | 1 | 0 | 7 | 0 | [记录](SIGNALS/new20c_16.json) |
| [new20c_17](READ/new20c_17.md) | NEW20C | 4 | 3 | 3 | 2 | 2 | 0 | 1 | 1 | 2 | [记录](SIGNALS/new20c_17.json) |
| [new20c_18](READ/new20c_18.md) | NEW20C | 19 | 18 | 9 | 0 | 0 | 1 | 1 | 9 | 0 | [记录](SIGNALS/new20c_18.json) |
| [new20c_19](READ/new20c_19.md) | NEW20C | 19 | 18 | 12 | 2 | 2 | 3 | 0 | 7 | 2 | [记录](SIGNALS/new20c_19.json) |
| [new20c_20](READ/new20c_20.md) | NEW20C | 7 | 6 | 9 | 3 | 4 | 1 | 0 | 2 | 5 | [记录](SIGNALS/new20c_20.json) |

## BCP自动

| 题目 | 条件 | 轮数 | 调用 | 需求 | P-ret | P-use | E | O | W | STATE | 异常索引 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [BCPNEW20_01](READ/BCPNEW20_01.md) | BCP自动 | 2 | 1 | 10 | 6 | 6 | 4 | 0 | 0 | 6 | [记录](SIGNALS/BCPNEW20_01.json) |
| [BCPNEW20_02](READ/BCPNEW20_02.md) | BCP自动 | 3 | 2 | 6 | 6 | 6 | 0 | 0 | 0 | 0 | [记录](SIGNALS/BCPNEW20_02.json) |
| [BCPNEW20_03](READ/BCPNEW20_03.md) | BCP自动 | 3 | 2 | 8 | 8 | 8 | 0 | 0 | 0 | 8 | [记录](SIGNALS/BCPNEW20_03.json) |
| [BCPNEW20_04](READ/BCPNEW20_04.md) | BCP自动 | 3 | 2 | 6 | 4 | 3 | 2 | 0 | 0 | 6 | [记录](SIGNALS/BCPNEW20_04.json) |
| [BCPNEW20_05](READ/BCPNEW20_05.md) | BCP自动 | 4 | 3 | 6 | 5 | 6 | 0 | 0 | 1 | 0 | [记录](SIGNALS/BCPNEW20_05.json) |
| [BCPNEW20_06](READ/BCPNEW20_06.md) | BCP自动 | 2 | 1 | 5 | 0 | 0 | 1 | 0 | 0 | 0 | [记录](SIGNALS/BCPNEW20_06.json) |
| [BCPNEW20_07](READ/BCPNEW20_07.md) | BCP自动 | 3 | 4 | 7 | 0 | 0 | 1 | 1 | 0 | 0 | [记录](SIGNALS/BCPNEW20_07.json) |
| [BCPNEW20_08](READ/BCPNEW20_08.md) | BCP自动 | 3 | 2 | 5 | 0 | 0 | 1 | 0 | 1 | 1 | [记录](SIGNALS/BCPNEW20_08.json) |
| [BCPNEW20_10](READ/BCPNEW20_10.md) | BCP自动 | 7 | 6 | 5 | 4 | 4 | 1 | 0 | 2 | 7 | [记录](SIGNALS/BCPNEW20_10.json) |
| [BCPNEW20_11](READ/BCPNEW20_11.md) | BCP自动 | 7 | 7 | 12 | 8 | 7 | 2 | 0 | 3 | 0 | [记录](SIGNALS/BCPNEW20_11.json) |
| [BCPNEW20_12](READ/BCPNEW20_12.md) | BCP自动 | 5 | 8 | 5 | 3 | 3 | 2 | 1 | 3 | 0 | [记录](SIGNALS/BCPNEW20_12.json) |
| [BCPNEW20_13](READ/BCPNEW20_13.md) | BCP自动 | 8 | 7 | 4 | 1 | 1 | 0 | 0 | 2 | 0 | [记录](SIGNALS/BCPNEW20_13.json) |
| [BCPNEW20_14](READ/BCPNEW20_14.md) | BCP自动 | 3 | 6 | 10 | 0 | 0 | 1 | 0 | 3 | 0 | [记录](SIGNALS/BCPNEW20_14.json) |
| [BCPNEW20_15](READ/BCPNEW20_15.md) | BCP自动 | 7 | 6 | 4 | 0 | 0 | 0 | 0 | 5 | 0 | [记录](SIGNALS/BCPNEW20_15.json) |
| [BCPNEW20_18](READ/BCPNEW20_18.md) | BCP自动 | 7 | 21 | 8 | 3 | 1 | 1 | 0 | 5 | 3 | [记录](SIGNALS/BCPNEW20_18.json) |
| [BCPNEW20_19](READ/BCPNEW20_19.md) | BCP自动 | 13 | 12 | 7 | 0 | 0 | 0 | 0 | 9 | 0 | [记录](SIGNALS/BCPNEW20_19.json) |
| [BCPNEW20_20](READ/BCPNEW20_20.md) | BCP自动 | 18 | 18 | 8 | 0 | 0 | 0 | 0 | 15 | 0 | [记录](SIGNALS/BCPNEW20_20.json) |

## BCP固定

| 题目 | 条件 | 轮数 | 调用 | 需求 | P-ret | P-use | E | O | W | STATE | 异常索引 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [BCPNEW20_09](READ/BCPNEW20_09.md) | BCP固定 | 4 | 6 | — | 4 | 4 | 0 | 0 | 2 | 0 | [记录](SIGNALS/BCPNEW20_09.json) |
| [BCPNEW20_16](READ/BCPNEW20_16.md) | BCP固定 | 7 | 11 | — | 4 | 4 | 1 | 0 | 2 | 5 | [记录](SIGNALS/BCPNEW20_16.json) |
| [BCPNEW20_17](READ/BCPNEW20_17.md) | BCP固定 | 13 | 12 | — | 2 | 2 | 1 | 0 | 6 | 2 | [记录](SIGNALS/BCPNEW20_17.json) |
