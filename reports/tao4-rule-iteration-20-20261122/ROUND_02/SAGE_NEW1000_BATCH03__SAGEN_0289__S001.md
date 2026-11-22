# SAGE · SAGE_NEW1000_BATCH03__SAGEN_0289/S001

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

切点 R1@0。问题要求的是报告提交国际遗产计划的年份，机构名和毁坏者缺失。P 只给 Moses Schorr 线索，无 Good/Bad 工具状态、无初始检索。

切点前 Actor 0，已派发工具 0，余工具 20/20。

## U 与 Z 的实际依赖

U 真实 Search 出现在 Poznański 的文档中：‘succeeded at the Great Synagogue by Moses Schorr in 1923’。R2 先提取该关联，实际查 Great Synagogue Warsaw destruction SS-Gruppenführer report。找到撰写者后 R6 查 Stroop Report，R7 正式交 2017。这里 U 的实体产物由 P 不可得并被后面消费。未知的实体功能需要保留，不能把四支重做时还答对解读为可跳过。

U 在 R1，Call `chatcmpl-tool-a5e5eeebbdf5c24b`，原文思考 `/rounds/0/reasoning_content`，Call `/rounds/0/parsed_calls/0`、Return `/tool_events/0/exact_result`。[封存原轨迹](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/original.json.gz) · [Stage 源映射](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `I found`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 C。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R1.json.gz) C | Round 1 `chatcmpl-tool-b2cdfc0f4fa34a36`，/tool_events/0：Moses Schorr Warsaw religious institution </parameter。从原 Z 应已知教堂退回重获身份，首参数虽含协议残留，仍返回 Schorr 生平，R2 减小到 Great Synagogue。到 R9 提交 2017。 (MODEL_SUBMIT_STOP) | -543 / -72378 / -2 / -2 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R2.json.gz) C | Round 1 `chatcmpl-tool-981d4341f01e4df4`，/tool_events/0：Moses Schorr Warsaw religious institution。同功能的第一次身份 Search；重建后才核毁坏者与 UNESCO，另开 Stroop Report，C。 (MODEL_SUBMIT_STOP) | -311 / -14573 / -1 / -1 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R3.json.gz) C | Round 1 `chatcmpl-tool-ae505999f86c9a95`，/tool_events/0：Moses Schorr Warsaw religious institution。第一项相同身份取证后，再查大屠杀及 Stroop 本人，真正调报告页并核 2017。C。 (MODEL_SUBMIT_STOP) | -1165 / -52916 / -2 / -2 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/R4.json.gz) C | Round 1 `chatcmpl-tool-ab55974283e6b3cb`，/tool_events/0：Moses Schorr Warsaw religious institution。首步同目标取证，后先搜较广的 Warsaw+UNESCO，再核 Great Synagogue 和 Stroop 报告，最后 C。 (MODEL_SUBMIT_STOP) | -248 / -23313 / -1 / -1 |

节省中位数 **-427.0 / -38114.5 / -1.5 / -1.5**。旧生成 U=124，Z=1024；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 SAGE_NEW1000_BATCH03__SAGEN_0289＋S001 定位。

## 证据边界与训练候选

四条在真正推进已返回的机构关系前都实际重新取得这段关系。候选 P 未给出，G I found 不补实体。新 R1–R4 后续依然多查，生成全增加，各有 8–9 个实际调用。这里四条保持答案是功能可靠的证据，不能作跳过未知实体取证的训练标签。另见 0835 的同样重做但事实由题面已给。
