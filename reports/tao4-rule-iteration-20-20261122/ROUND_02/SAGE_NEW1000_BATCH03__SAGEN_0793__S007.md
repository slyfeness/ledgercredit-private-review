# SAGE · SAGE_NEW1000_BATCH03__SAGEN_0793/S007

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

所问值是参赛 NOC 数。P /tool_events/3 的奥运会奖牌页同句确定 1936、129 项、19 个项目和 49，R5/R6 已采纳。另一条件链用于检验所选事件：R5 查发现日尚无结果，R6 的 /tool_events/5 确定 243 kHz。P 没有 3 月 18 日且公转 243 天的具体小行星。

切点前 Actor 6，已派发工具 6，余工具 14/20。

## U 与 Z 的实际依赖

R7 第一次把两项限定共同放进实际检索，回 VMSB-243 等无关材料。R8、R9、R10 的相同目标与几乎同样字符串，返回十个同样 DocID。没有建立新天体关系，原 R11 实答 49 使用 P 的奥运会证据。U 的首次具体关系试验有合理作用，高把握可压缩的是失败后的重复，并非凡旁支都不该求证。

U 在 R7，Call `call_recovered_r7_1`，原文思考 `/rounds/6/reasoning_content`，Call `/rounds/6/parsed_calls/0`、Return `/tool_events/6/exact_result`。[封存原轨迹](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/original.json.gz) · [Stage 源映射](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `I need`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 C。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R1.json.gz) C | Round 7 `call_recovered_r7_1`，/tool_events/0：asteroid discovered March 18 orbital period 243 days。首 Search 原样恢复旧 243 天条件，反复回 243 天并插入 1936。/rounds/7 随后决定使用 P 的奥运材料交 49；7 Search 后 C。 (MODEL_SUBMIT_STOP) | -1376 / -99734 / -3 / -3 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R2.json.gz) C | Round 7 `call_recovered_r7_1`，/tool_events/0：asteroid discovered March 18 orbital period 243 days。首轮等同原 U，后续换 243 days 的顺序和 1936，9 Search 仍没证到小行星。末轮引 wiki25:1148006 从 P 作答，C。 (MODEL_SUBMIT_STOP) | -2701 / -233639 / -5 / -5 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R3.json.gz) C | Round 7 `call_recovered_r7_1`，/tool_events/0：asteroid discovered March 18。首查只加日期，R8 call_recovered_r8_1 构造周期单条件，/tool_events/1/actor_visible_return 中 wiki25:9085806 同时写‘discovered on 18 March 2002’和‘243 days’。该支消化它后交 49，C。 (MODEL_SUBMIT_STOP) | 75 / 72762 / 2 / 2 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/R4.json.gz) C | Round 7 `call_recovered_r7_1`，/tool_events/0：asteroid discovered March 18 orbital period 243 days。保留原始 243 查询，第二次试只查发现日；最终说 asteroid clause ‘optional but good for confidence’，仅从 P 支持 49。C。 (MODEL_SUBMIT_STOP) | -191 / 71391 / 2 / 2 |

节省中位数 **-783.5 / -14171.5 / -0.5 / -0.5**。旧生成 U=153，Z=1110；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 SAGE_NEW1000_BATCH03__SAGEN_0793＋S007 定位。

## 证据边界与训练候选

前两个分支明确延续低增量循环，R3 的拆先验并取得证据是反例；R4 只做有限验证即停也少 2 工具，但没有完整闭合辅助链。R3 为唯一同时少工具、少生成且闭合隐含约束的对照，省 75 生成，R4 生成多 191。可训的是连续失败后的策略改变，不能训练禁止首次将 243 天作为核心核验条件。
