S1 和 S2 的 20 条轨迹重新映射后，未定位事件从 52 行降到 25 行，两遍事件键一致度从 36.57% 变为 50.00%。

# M3-SIMPLE-01 · 位置解析修订

只用原请求和作答做 CPU 复算，未调用模型。提示词、原始输出、事件字段及计数口径不变。未定位事件计入事件总数，不进入事件键交并集。

[原报告](https://github.com/slyfeness/ledgercredit-private-review/blob/1203a7bb8330b1a70b33e84ce4eeb666a3759187/experiments/m3-simple-01-20261214/REPORT.md) · [逐行变更及文件指纹](POSITION_AUDIT.json) · [并排对照](OUT/SIDE_BY_SIDE/) · [统计明细](STATS.json)

## 一致度

| 20 条对照 | 原解析总体 | 新解析总体 | P-ret | P-use | E | O | W |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1-S2 | 36.57% (79/216) | 50.00% (107/214) | 87.23% (41/47) | 69.39% (34/49) | 47.37% (18/38) | 14.71% (5/34) | 19.57% (9/46) |
| S1-A0 | 46.96% (85/181) | 50.84% (91/179) | 77.55% (38/49) | 61.54% (32/52) | 31.43% (11/35) | — | 23.26% (10/43) |
| S2-A0 | 46.02% (81/176) | 53.67% (95/177) | 78.00% (39/50) | 63.46% (33/52) | 35.48% (11/31) | — | 27.27% (12/44) |

在单条轨迹内，按（标签、原样需求 ID、真实生成单元）取集合。Jaccard 为各轨迹交集数之和除以并集数之和。与 A0 比较时两边剔除 O。此指标只反映事件键重合。

不含 04 的 19 条 S1/S2 为 50.97% (105/206)。完整 20 条去掉 O 后为 56.67% (102/180)。逐行组 M3-DIAG-01 A1/A2 为 59.04% (111/188)，仅作参照。

## 位置变化

| 组 | 原未定位 | 新增定位 | 已有归属变更 | 仍未定位 | 多个单元 | 无独立终局生成 |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | 19 | 4 | 2 | 15 | 10 | 5 |
| S2 | 33 | 23 | 9 | 10 | 6 | 4 |

- 支持括号列号、冒号列号、行号列表、连续行和共享列范围。明确以“结合”“见”等引出的括注作辅助引用，主位置单独映射。
- 核对原表头“次”及四个内容列。同份作答同时使用第 4、5 列且所有编号与含序号的表格一致时，按物理第 2–5 列对应内容 C1–C4 处理。这是对列号约定的推定。孤立的第 5 列需要明确列名才能映射。逐行变更见下表。
- 归属以 LOCATIONS.json 为准。多个坐标须落在同一生成单元。无独立终局生成时，不将“终局”强行归到最后一次搜索。即使同时列有一个可定位的普通坐标，也保留缺失的终局锚点。

## 剩余异常明细

保留每行原文。候选单元仅用于排查，不额外计入事件。

| 组 | 轨迹 | 原正文行 | 发生位置原文 | 原因 | 候选单元 |
| --- | --- | --- | --- | --- | --- |
| S1 | new20c_03 | [L11](OUTPUTS/S1/new20c_03.md#L11) | `终局（S5 返回后无后续思考）` | 无独立终局生成 | — |
| S1 | new20c_05 | [L8](OUTPUTS/S1/new20c_05.md#L8) | `S4 第2-4列` | 多个生成单元 | S4、Final |
| S1 | new20c_06 | [L15](OUTPUTS/S1/new20c_06.md#L15) | `S3—S7 第2/4列` | 多个生成单元 | S3、S4、S5、S6、S7、S8 |
| S1 | new20c_06 | [L16](OUTPUTS/S1/new20c_06.md#L16) | `S13—S14 第2/4列及 S20 第2/4列` | 多个生成单元 | S13、S14、S15、S20 |
| S1 | new20c_06 | [L17](OUTPUTS/S1/new20c_06.md#L17) | `S17—S19 第4列` | 多个生成单元 | S18、S19、S20 |
| S1 | new20c_06 | [L18](OUTPUTS/S1/new20c_06.md#L18) | `终局 / S20 后` | 无独立终局生成 | — |
| S1 | new20c_08 | [L14](OUTPUTS/S1/new20c_08.md#L14) | `真实终局位置（S18 后 / CONTEXT_LIMIT_STOP）` | 无独立终局生成 | — |
| S1 | new20c_09 | [L13](OUTPUTS/S1/new20c_09.md#L13) | `S7-2、S8-2` | 多个生成单元 | S7、S8 |
| S1 | new20c_13 | [L7](OUTPUTS/S1/new20c_13.md#L7) | `S3–S13 第2/3列` | 多个生成单元 | S3、S4、S5、S6、S7、S8、S9、S10、S11、S12、S13 |
| S1 | new20c_13 | [L14](OUTPUTS/S1/new20c_13.md#L14) | `终局（S19 后）` | 无独立终局生成 | — |
| S1 | new20c_16 | [L18](OUTPUTS/S1/new20c_16.md#L18) | `终局（S19后）` | 无独立终局生成 | — |
| S1 | new20c_17 | [L7](OUTPUTS/S1/new20c_17.md#L7) | `S2 第2–4列` | 多个生成单元 | S2、S3 |
| S1 | new20c_18 | [L7](OUTPUTS/S1/new20c_18.md#L7) | `S1（第3列/第4列）` | 多个生成单元 | S1、S2 |
| S1 | new20c_19 | [L12](OUTPUTS/S1/new20c_19.md#L12) | `S10、S13 第1/2列` | 多个生成单元 | S10、S13 |
| S1 | new20c_19 | [L14](OUTPUTS/S1/new20c_19.md#L14) | `S16–S17 第1/2列` | 多个生成单元 | S16、S17 |
| S2 | new20c_03 | [L13](OUTPUTS/S2/new20c_03.md#L13) | `终局` | 无独立终局生成 | — |
| S2 | new20c_06 | [L15](OUTPUTS/S2/new20c_06.md#L15) | `真实终局（S20后）` | 无独立终局生成 | — |
| S2 | new20c_08 | [L12](OUTPUTS/S2/new20c_08.md#L12) | `真实终局（S18 后）` | 无独立终局生成 | — |
| S2 | new20c_13 | [L7](OUTPUTS/S2/new20c_13.md#L7) | `S3-S13 第2-3列` | 多个生成单元 | S3、S4、S5、S6、S7、S8、S9、S10、S11、S12、S13 |
| S2 | new20c_13 | [L13](OUTPUTS/S2/new20c_13.md#L13) | `S17-S19 第2-3列` | 多个生成单元 | S17、S18、S19 |
| S2 | new20c_16 | [L8](OUTPUTS/S2/new20c_16.md#L8) | `S7 第3-4列` | 多个生成单元 | S7、S8 |
| S2 | new20c_16 | [L10](OUTPUTS/S2/new20c_16.md#L10) | `S16 第3-4列` | 多个生成单元 | S16、S17 |
| S2 | new20c_16 | [L12](OUTPUTS/S2/new20c_16.md#L12) | `终局（S19后）` | 无独立终局生成 | — |
| S2 | new20c_20 | [L14](OUTPUTS/S2/new20c_20.md#L14) | `S3 第4列/终局` | 多个生成单元 | S4、Final |
| S2 | new20c_20 | [L15](OUTPUTS/S2/new20c_20.md#L15) | `S5 第4列/终局` | 多个生成单元 | S6、Final |

## 逐行修复记录

| 组 | 轨迹 | 原正文行 | 发生位置原文 | 旧单元 | 新单元 | 解析规则 |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | new20c_12 | [L5](OUTPUTS/S1/new20c_12.md#L5) | `S1-列4` | Final | S1 | index_included |
| S1 | new20c_12 | [L6](OUTPUTS/S1/new20c_12.md#L6) | `S1-列4` | Final | S1 | index_included |
| S1 | new20c_12 | [L7](OUTPUTS/S1/new20c_12.md#L7) | `S1-列4（具体日期见 S1-列5）` | — | S1 | supporting_reference、index_included |
| S1 | new20c_12 | [L8](OUTPUTS/S1/new20c_12.md#L8) | `S1-列5` | — | Final | index_included |
| S1 | new20c_12 | [L9](OUTPUTS/S1/new20c_12.md#L9) | `S1-列5` | — | Final | index_included |
| S1 | new20c_12 | [L10](OUTPUTS/S1/new20c_12.md#L10) | `S1-列5` | — | Final | index_included |
| S2 | new20c_01 | [L5](OUTPUTS/S2/new20c_01.md#L5) | `S1 第4列（搜索得到了什么）` | S2 | S1 | explicit_header |
| S2 | new20c_01 | [L6](OUTPUTS/S2/new20c_01.md#L6) | `S1 第5列（怎样理解这次返回）` | — | S2 | explicit_header |
| S2 | new20c_01 | [L7](OUTPUTS/S2/new20c_01.md#L7) | `S2 第4列（搜索得到了什么）` | Final | S2 | explicit_header |
| S2 | new20c_01 | [L8](OUTPUTS/S2/new20c_01.md#L8) | `S2 第5列（怎样理解这次返回）` | — | Final | explicit_header |
| S2 | new20c_01 | [L9](OUTPUTS/S2/new20c_01.md#L9) | `S2 第4列（搜索得到了什么）` | Final | S2 | explicit_header |
| S2 | new20c_01 | [L10](OUTPUTS/S2/new20c_01.md#L10) | `S1 第5列（怎样理解这次返回）` | — | S2 | explicit_header |
| S2 | new20c_01 | [L11](OUTPUTS/S2/new20c_01.md#L11) | `S1 第5列（怎样理解这次返回）` | — | S2 | explicit_header |
| S2 | new20c_01 | [L12](OUTPUTS/S2/new20c_01.md#L12) | `S2 第5列（怎样理解这次返回）` | — | Final | explicit_header |
| S2 | new20c_01 | [L13](OUTPUTS/S2/new20c_01.md#L13) | `S2 第5列（怎样理解这次返回）` | — | Final | explicit_header |
| S2 | new20c_01 | [L14](OUTPUTS/S2/new20c_01.md#L14) | `S2 第5列（怎样理解这次返回）` | — | Final | explicit_header |
| S2 | new20c_05 | [L5](OUTPUTS/S2/new20c_05.md#L5) | `S2 第4列` | S3 | S2 | index_included |
| S2 | new20c_05 | [L6](OUTPUTS/S2/new20c_05.md#L6) | `S2 第5列` | — | S3 | index_included |
| S2 | new20c_05 | [L7](OUTPUTS/S2/new20c_05.md#L7) | `S3 第5列` | — | S4 | index_included |
| S2 | new20c_13 | [L5](OUTPUTS/S2/new20c_13.md#L5) | `S2 第4列` | S3 | S2 | index_included |
| S2 | new20c_13 | [L6](OUTPUTS/S2/new20c_13.md#L6) | `S2 第5列` | — | S3 | index_included |
| S2 | new20c_13 | [L9](OUTPUTS/S2/new20c_13.md#L9) | `S15 第4列` | S16 | S15 | index_included |
| S2 | new20c_13 | [L10](OUTPUTS/S2/new20c_13.md#L10) | `S15 第4列` | S16 | S15 | index_included |
| S2 | new20c_13 | [L11](OUTPUTS/S2/new20c_13.md#L11) | `S15 第5列` | — | S16 | index_included |
| S2 | new20c_13 | [L12](OUTPUTS/S2/new20c_13.md#L12) | `S16 第5列` | — | S17 | index_included |
| S2 | new20c_18 | [L5](OUTPUTS/S2/new20c_18.md#L5) | `S1 第4列` | S2 | S1 | index_included |
| S2 | new20c_18 | [L7](OUTPUTS/S2/new20c_18.md#L7) | `S11 第5列` | — | S12 | index_included |
| S2 | new20c_18 | [L9](OUTPUTS/S2/new20c_18.md#L9) | `S15 第5列` | — | S16 | index_included |
| S2 | new20c_18 | [L11](OUTPUTS/S2/new20c_18.md#L11) | `S16 第5列` | — | S17 | index_included |
| S2 | new20c_18 | [L12](OUTPUTS/S2/new20c_18.md#L12) | `S18 第5列` | — | Final | index_included |
| S2 | new20c_18 | [L13](OUTPUTS/S2/new20c_18.md#L13) | `S18 第5列` | — | Final | index_included |
| S2 | new20c_18 | [L14](OUTPUTS/S2/new20c_18.md#L14) | `S18 第5列` | — | Final | index_included |
| S2 | new20c_18 | [L15](OUTPUTS/S2/new20c_18.md#L15) | `S18 第5列` | — | Final | index_included |
| S2 | new20c_19 | [L5](OUTPUTS/S2/new20c_19.md#L5) | `S7 第4列（搜索得到了什么）` | S8 | S7 | explicit_header |
| S2 | new20c_19 | [L6](OUTPUTS/S2/new20c_19.md#L6) | `S7 第5列（怎样理解这次返回）` | — | S8 | explicit_header |
| S2 | new20c_19 | [L7](OUTPUTS/S2/new20c_19.md#L7) | `S11 第5列（怎样理解这次返回）` | — | S12 | explicit_header |
| S2 | new20c_19 | [L8](OUTPUTS/S2/new20c_19.md#L8) | `S12 第5列（怎样理解这次返回）` | — | S13 | explicit_header |
| S2 | new20c_19 | [L9](OUTPUTS/S2/new20c_19.md#L9) | `S18 第5列（怎样理解这次返回）` | — | Final | explicit_header |

## 事件与解析计数

| 组 | P-ret | P-use | E | O | W | 总数 | 重复记功 | 解析失败 | 非法标签 | 表外行 | 未定位 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 43 | 41 | 30 | 22 | 39 | 175 | 0 | 0 | 0 | 1 | 15 |
| S2 | 45 | 42 | 26 | 25 | 34 | 172 | 0 | 0 | 0 | 1 | 10 |
| A0 | 44 | 43 | 16 | 1 | 27 | 131 | 0 | 0 | 0 | 0 | 0 |

重复记功仅计同一轨迹内同一 P 类型、需求 ID、候选原文超过首次的出现次数。没有增加、删除或合并 Judge 事件。

## 核验与复算

每个实验复核 40 组请求、RAW 与 OUTPUTS，逐条核对返回正文和原始事件字段，独立重算交并集。两个实验共用同一解析器，单测各 14 项通过。

复算入口为 python -B CODE/replay_positions.py。两个实验与 Pilot-11 放在同一父目录，修订前两个实验的目录保留在同级 original/ 下。先执行 SIMPLE-01 再执行 Pilot-12。原始运行脚本、配置和当时的快照仅供追溯。

## 原始推理成本

本次新增推理消耗为 0。S2 的累计耗时包括旧规则中断与一次补发，原中断未收到用量。S2 的 token 只计已返回的 20 条。

| 组 | 返回数 | 墙钟秒 | 输入 | 思考 | 正文 | 总生成 | 中位秒 | MTP 接受率 | KV 峰值 | 抢占 | 补发 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 20 | 505.64 | 33223 | 288207 | 14519 | 302772 | 266.74 | 71.45% | 14.23% / 14.50% | 0 | 0 |
| S2 | 20 | 1665.14 | 33223 | 282461 | 14939 | 297458 | 253.85 | — | — | — | 1 |
| A0 | 20 | 1426.6 | 94143 | 266612 | 65264 | 331927 | 342.83 | — | — | — | 0 |

### S2 中断和补发

**new20c_04 中断：超过 25 分钟（旧规则）**。旧请求采用非流式返回，未收到响应体或用量。实际消耗未知，未按零估计。保留原请求、[超时记录](TIMEOUT.json) 和[可恢复的服务统计](METRICS/S2/INTERRUPTED.json)。未改动原有 39 份响应及对应正文。

原批次运行 1500.001 秒，已返回 19 条，首个可核实的请求发出至这 19 条最后返回用时 503.20 秒。按原服务约 10 秒一次的日志，双副本 KV 峰值分别约为 16.80% / 13.10%。全程日志的接受数、草拟数分别扣除 S1 实测增量，得到中断前已记入日志的 S2 接受率约 76.66%。该估计包含被中断请求的生成，末段不足一个日志周期的部分可能未计入。原批次抢占计数未落盘，不推定为零。

仅向原副本 0 原样补发 S2 的 new20c_04 一次，沿用 S2 缓存盐，耗时 165.13 秒。补发 MTP 接受率 68.64%，双副本 KV 峰值 1.71% / 0.00%，抢占 0 次。原 19 条正文和思考按离线分词器复算，先核对 S1 20/20 与服务端一致。

| 补发 | 输入 | 思考 | 正文 | 总生成 | 正文空 | 结束标记数 | 终止原因 | 长生成 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 04 | 750 | 11596 | 426 | 12025 | 否 | 1 | stop | 否 |

### 长生成

当前停止线为单组 60 分钟、单条 45 分钟。触及 max_tokens 或上下文耗尽按自然返回保存，不重发。旧中断未收到终止原因，单独记录。

40 个返回均未触及生成或上下文上限。




## 逐轨迹一致度

| 轨迹 | S1-S2 | S1-A0 | S2-A0 |
| --- | --- | --- | --- |
| [new20c_01](OUT/SIDE_BY_SIDE/new20c_01.md) | 100.00% (11/11) | 60.00% (6/10) | 60.00% (6/10) |
| [new20c_02](OUT/SIDE_BY_SIDE/new20c_02.md) | 100.00% (5/5) | 100.00% (5/5) | 100.00% (5/5) |
| [new20c_03](OUT/SIDE_BY_SIDE/new20c_03.md) | 55.56% (5/9) | 83.33% (5/6) | 44.44% (4/9) |
| [new20c_04](OUT/SIDE_BY_SIDE/new20c_04.md) | 25.00% (2/8) | 40.00% (2/5) | 33.33% (2/6) |
| [new20c_05](OUT/SIDE_BY_SIDE/new20c_05.md) | 60.00% (3/5) | 0.00% (0/10) | 9.09% (1/11) |
| [new20c_06](OUT/SIDE_BY_SIDE/new20c_06.md) | 6.67% (1/15) | 0.00% (0/6) | 0.00% (0/8) |
| [new20c_07](OUT/SIDE_BY_SIDE/new20c_07.md) | 78.57% (11/14) | 100.00% (12/12) | 78.57% (11/14) |
| [new20c_08](OUT/SIDE_BY_SIDE/new20c_08.md) | 33.33% (4/12) | 27.27% (3/11) | 50.00% (4/8) |
| [new20c_09](OUT/SIDE_BY_SIDE/new20c_09.md) | 38.46% (5/13) | 50.00% (6/12) | 58.33% (7/12) |
| [new20c_10](OUT/SIDE_BY_SIDE/new20c_10.md) | 70.59% (12/17) | 60.00% (9/15) | 52.94% (9/17) |
| [new20c_11](OUT/SIDE_BY_SIDE/new20c_11.md) | 75.00% (6/8) | 85.71% (6/7) | 85.71% (6/7) |
| [new20c_12](OUT/SIDE_BY_SIDE/new20c_12.md) | 100.00% (6/6) | 100.00% (6/6) | 100.00% (6/6) |
| [new20c_13](OUT/SIDE_BY_SIDE/new20c_13.md) | 60.00% (6/10) | 33.33% (4/12) | 33.33% (4/12) |
| [new20c_14](OUT/SIDE_BY_SIDE/new20c_14.md) | 40.00% (2/5) | 25.00% (1/4) | 100.00% (3/3) |
| [new20c_15](OUT/SIDE_BY_SIDE/new20c_15.md) | 0.00% (0/9) | 0.00% (0/6) | 25.00% (1/4) |
| [new20c_16](OUT/SIDE_BY_SIDE/new20c_16.md) | 28.57% (4/14) | 50.00% (6/12) | 42.86% (3/7) |
| [new20c_17](OUT/SIDE_BY_SIDE/new20c_17.md) | 50.00% (4/8) | 57.14% (4/7) | 100.00% (5/5) |
| [new20c_18](OUT/SIDE_BY_SIDE/new20c_18.md) | 44.44% (8/18) | 35.71% (5/14) | 41.67% (5/12) |
| [new20c_19](OUT/SIDE_BY_SIDE/new20c_19.md) | 33.33% (5/15) | 40.00% (4/10) | 50.00% (6/12) |
| [new20c_20](OUT/SIDE_BY_SIDE/new20c_20.md) | 58.33% (7/12) | 77.78% (7/9) | 77.78% (7/9) |
