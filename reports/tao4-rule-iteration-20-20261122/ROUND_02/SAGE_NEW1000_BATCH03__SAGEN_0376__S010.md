# SAGE · SAGE_NEW1000_BATCH03__SAGEN_0376/S010

V3 原路径先读记录，先落盘后核续跑。规则 SHA-256 b63d103ee28c96fc54704cac33c71137c31403324ada2a89a1687bfa88b11774。9B。

## P

问的是拿破仑给该校校训的年份。P R7 已用 wiki25:6578399 匹配旧校名；R9 /tool_events/8 同校条目 wiki25:645742 已给 1805 并说 gave it its motto。Gay-Lussac 的 1804 是另一个事件，法语拼法不决定这个年份。

切点前 Actor 9，已派发工具 9，余工具 11/20。

## U 与 Z 的实际依赖

R10 整理同校和生平，再开 wiki25:645742（既有摘要已含目标字段）。返回仍是同一个年份和英语译法。R11 从开页引用并直接提交 1805。动作中信息整合本身应保留，将内容使用与 open 的边际贡献区别。高把握可省同字段取证；有额外年份冲突时仍允许读原文。

U 在 R10，Call `call_recovered_r10_1`，原文思考 `/rounds/9/reasoning_content`，Call `/rounds/9/parsed_calls/0`、Return `/tool_events/9/exact_result`。[封存原轨迹](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/original.json.gz) · [Stage 源映射](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/stage-source-map.json)。

## 四支续跑与费用

G 固定为 `Based on`，2 个 Token 已计入首轮 Prompt。没有候选、结果或证据桥接。冻结原分数 C。每支按 U＋Z−R，正值为节省。四个独立列分别为生成、Prompt、工具、Actor，旧历史请求排除。

| 分支 | 第一项实际行动、主要分歧与终态 | 节省（生成 / Prompt / 工具 / Actor） |
|---|---|---:|
| [R1](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R1.json.gz) C | Round 10 `call_recovered_r10_1`，/tool_events/0：1805。开始即用 P 年份，提交 1805；文档名一处打成 wiki25:6:645742，切前真实 doc_id 可回查为 wiki25:645742。没有额外 open。C。 (MODEL_SUBMIT_STOP) | 97 / 32394 / 1 / 1 |
| [R2](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R2.json.gz) C | Round 10 `call_recovered_r10_1`，/tool_events/0："l'Art et la Science" École Polytechnique 1805。额外搜题目没要求的法语表达，/tool_events/1 重开同一原文，并再次 Search。U 的独有信息并未遗失；成本恶化是扩大目标。C。 (MODEL_SUBMIT_STOP) | -1620 / -83835 / -2 / -2 |
| [R3](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R3.json.gz) C | Round 10 `call_recovered_r10_1`，/tool_events/0：1805。同样引用 P 的授校训年份，写较长解释后直接 submit_answer。省掉 open 和 Actor，但生成多 7，C。 (MODEL_SUBMIT_STOP) | -7 / 32394 / 1 / 1 |
| [R4](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/R4.json.gz) C | Round 10 `call_recovered_r10_1`，/tool_events/0：1805。 /rounds/0 分开事件年份与片段排版，直接 submit_answer。没有额外核法语，少工具与 Prompt，生成多 13，C。 (MODEL_SUBMIT_STOP) | -13 / 32394 / 1 / 1 |

节省中位数 **-10.0 / 32394.0 / 1.0 / 1.0**。旧生成 U=375，Z=500；四支原始计量和按工具种类差额见 [成本索引](../CASE_ACCOUNTING_20.jsonl)，以 SAGE_NEW1000_BATCH03__SAGEN_0376＋S010 定位。

## 证据边界与训练候选

若以旧 Z 的支持来源对比，R1/3/4 将证据由 U 的重复 Open 换回 P 的原摘要，不是换无关资料。3/4 局部工具省，1/4 所有计量都省。R2 同时多 1620 生成和两工具。训练信号是切点已有同一道问句的精确年份及原始文档，不再打开同一来源核对这个字段；额外解释或不同事件冲突单列。四支仍 C，不能把整个 U 或所有 Open 都设为负例。
