# SAGE · SAGE_NEW1000_BATCH03__SAGEN_0908/S010

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

目标字段 NAIA 冠军年份，最关键的鉴别需要同校同人、同任期的教练接班和此人的球员教育履历。P 已从 R2 知 Fields 的 2003–06，R8 使用 2007 赛季确认 Dantonio 首季。R8 和 R9 关于未证 Carr/Duffy 的时段查法已连续返回同姓名人，未解决真正前任。

切点前 Actor 9，已派发工具 9，余工具 11/20。

## U 与 Z 的实际依赖

R10 仍带 Carr/Duffy，不过新返回 wiki25:2867291 的聘任日。R11 /rounds/10 直接引用日期并实际再查 Lloyd Carr；日期细化确实进入时间轴，无法证明前任身份。把新日期的依赖和错误惯性的可压缩重复分开。旧最终仍围绕 Syracuse、Duffy/Carr 推演，因长度未答。

U 在 R10，Call `call_recovered_r10_1`，原文思考 `/rounds/9/reasoning_content`，Call `/rounds/9/parsed_calls/0`、Return `/tool_events/9/exact_result`。[封存原轨迹](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/original.json.gz) · [Stage 源映射](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `Based on`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 N。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R1.json.gz) N | Round 10 `call_recovered_r10_1`，/tool_events/0：Lloyd Carr college played football。相对于旧 Z 继续核对 2005 的 Lloyd Carr，先跳到 Carr 的大学，后猜 Bob Davie 又回 Carr。没有弥合教练在校任期，生成长度停 N。 (GENERATION_LENGTH_STOP) | 283 / 123965 / 3 / 3 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R2.json.gz) N | Round 10 `call_recovered_r10_1`，/tool_events/0：Michigan State Spartans football head coach before Lloyd Carr。从‘before Lloyd Carr’启动，查 Duffy、Syracuse、Perles。最后推理多次来回否定候选，已派发工具不随这段自述增加，N。 (GENERATION_LENGTH_STOP) | -1621 / 30550 / 1 / 1 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R3.json.gz) N | Round 10 `chatcmpl-tool-914e1b381e208b83`，/tool_events/0：Lloyd Carr college football player NAIA championship。先搜 Carr/NAIA，搜索过 Moeller/Perles/Erickson；末轮反复写‘coach 1995 2006’，没有派发新 Search，N。 (GENERATION_LENGTH_STOP) | -3114 / 27436 / 1 / 1 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/R4.json.gz) C | Round 10 `call_recovered_r10_1`，/tool_events/0：Duffy Daugherty college football university。先转查 Duffy 学校，第 3 个调用 call_recovered_r12_1 改实查 2003 赛季，wiki25:5403344 第一次给 John L. Smith 和 Bobby Williams 交接。第 4 个调用的 wiki25:8622663 是同名防守球员，载 Central State 的 1962。正式交 1962 为 C，人物同一性未证。 (MODEL_SUBMIT_STOP) | 6968 / 89049 / 1 / 2 |

节省中位数 **-669.0 / 59799.5 / 1.0 / 1.5**。旧生成 U=201，Z=12041；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 SAGE_NEW1000_BATCH03__SAGEN_0908＋S010 定位。

## 证据边界与训练候选

首支 C 来自后续转到可辨别的单赛季证据，但同名误接仍在。原 U 取得的日期可用于候选筛查，错误 Carr 线索在 P 就有，新支仍重复。无法把提交改善归给删除。R4 少 6968 生成，主要因为搜窄后 6 次 Actor 即提交，原生成长度上限；R1 虽省 283，仍未答，R2/R3 多耗。适合比较搜索条件，不能把 R4 的同名人物链当成功范本。
