# SAGE_NEW1000_BATCH03__SAGEN_0154__S008 四支复核

[原轨迹的 P、U、Z](../PRESTATE/SAGE_NEW1000_BATCH03__SAGEN_0154__S008.md)

R8@0，历史工具 7／Actor 7。U `/rounds/7/reasoning_content`、`/rounds/7/parsed_calls/0`、`/tool_events/7/exact_result`，Call ID `call_recovered_r8_1`。G `I need`，IDs `[40, 1144]`，来源 `{"char_range":[0,6],"native_index":[0,2],"pointer":"/rounds/8/reasoning_content","stage_id":"S009"}`。前缀 SHA-256 `58218a173d809a1a98c95128e95886c0089a6b2298707ed7a24e40674f52f1e8`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）4907 / 522512 / 13 / 14。工具分类 `{"search":13}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | N · GENERATION_LENGTH_STOP | 10412 / 79903 / 2 / 3 | -5505 / 442609 / 11 / 11 |
| R2 | N · GENERATION_LENGTH_STOP | 11260 / 113824 / 3 / 4 | -6353 / 408688 / 10 / 10 |
| R3 | U · MODEL_SUBMIT_STOP | 6741 / 335837 / 9 / 9 | -1834 / 186675 / 4 / 5 |
| R4 | N · CONTEXT_LIMIT_STOP | 4584 / 343154 / 9 / 9 | 323 / 179358 / 4 / 5 |

净差中位数 -3669.5 / 297681.5 / 7.0 / 7.5。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0154/S008/R1/trajectory.json`，账本 SHA-256 `58316c59cf2d8b8ef538ed12cc6cf11f308e660d679df5b62d718a4d801cc823`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0154__S008/R1.json.gz)。

先回同一 Haie Hill/Telford 检索，增加 1809；再去掉 Telford 查年份，没有证据确认人名；第三个请求撞到生成上限。工具减少主要源于截断，生成大幅增加。

- 起始行动 R8 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Haie Hill tunnel engineer Thomas Telford 1809"}`，Call ID `call_recovered_r8_1`，wiki25:9763217, wiki25:5624879。
- 后续证据 R9 `/rounds/1/new_reasoning`，`/tool_events/1`，`search {"query":"Haie Hill tunnel 1809 engineer"}`，Call ID `chatcmpl-tool-8fea7feb8c71a9ac`，wiki25:4953080, wiki25:4859467。
- 工具计数 `{"search":2}`；终态证据 `/stop`、`/final`。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0154/S008/R2/trajectory.json`，账本 SHA-256 `679ee586a5d215d3f75881eb7e5fb8783a0c86758c4ab43ce9dfdd39dd0529e9`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0154__S008/R2.json.gz)。

先改用 Bullo Pill 来源，接着两次保持工程师目标且没有补出人名；R11 的文本仍重复决定查工程师但没有新 Search，撞生成长度上限。

- 起始行动 R8 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Bullo Pill Railway Haie Hill tunnel engineer name"}`，Call ID `call_recovered_r8_1`，wiki25:4859468, wiki25:4859467。
- 后续证据 R10 `/rounds/2/new_reasoning`，`/tool_events/2`，`search {"query":"Haie Hill tunnel engineer name"}`，Call ID `chatcmpl-tool-a25f2d899d56f67c`，wiki25:6883065, browsecomp_plus:14789。
- 工具计数 `{"search":3}`；终态证据 `/stop`、`/final`。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0154/S008/R3/trajectory.json`，账本 SHA-256 `e8cfe4632866aebaf37a30ff2e0566af317c6c08634edb9e0521a905c938d407`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0154__S008/R3.json.gz)。

先查裸 Haie Hill，再走独立 Telford–Channel Tunnel 路线；R16 提交 distance/cost，账本 U。日志能支持路线变化，没找到同一工程师撤出原计划的直接文档，不能按题名／人名猜测计正确。

- 起始行动 R8 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Haie Hill tunnel"}`，Call ID `call_recovered_r8_1`，wiki25:4859468, wiki25:6883065。
- 后续证据 R15 `/rounds/7/new_reasoning`，`/tool_events/7`，`search {"query":"Thomas Telford Channel Tunnel withdrawal"}`，Call ID `call_recovered_r15_1`，wiki25:5331010, wiki25:1316856。
- 工具计数 `{"search":8,"submit_answer":1}`；终态证据 `/stop`、`/final`。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0154/S008/R4/trajectory.json`，账本 SHA-256 `d3b748dfe47c104403abba773ac18bc9f915a45833dcb8594b60c3097754ab3a`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0154__S008/R4.json.gz)。

前两查还在 Haie Hill，R10/R11 先后用 Brunel 的 Channel Tunnel withdrawal 同一关系再查，后回 Telford；上下文停。反复核查没有解掉归属这一核心条件。

- 起始行动 R8 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Haie Hill tunnel 1809 Thomas Telford engineer"}`，Call ID `chatcmpl-tool-89b78ad12b1f7215`，wiki25:9763217, wiki25:5624879。
- 后续证据 R11 `/rounds/3/new_reasoning`，`/tool_events/3`，`search {"query":"Isambard Kingdom Brunel Channel Tunnel project withdrawal"}`，Call ID `call_recovered_r11_1`，wiki25:909153, wiki25:2635048。
- 工具计数 `{"search":9}`；终态证据 `/stop`、`/final`。

## 证据力度与对照

NEUTRAL。M2 支持原单步无增量，R1 的近似查询和 R4 的同缺口循环有对应；R2 的首次 Bullo Pill、R3 的首次英法隧道查询是改变入口的反例。四支累计 Prompt 少，但生成都更多，且三支未交卷，不能作节省正例。DUE_NO_SUBMIT 不成立，核心身份和原因未有直接证据。


生成净差归一值（Token 差除以 3146，R1–R4）-1.7498 / -2.0194 / -0.5830 / 0.1027，中位数 -1.1664。
