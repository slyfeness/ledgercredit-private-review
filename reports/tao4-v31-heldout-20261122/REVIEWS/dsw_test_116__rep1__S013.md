# dsw_test_116__rep1__S013 四支复核

[原轨迹的 P、U、Z](../PRESTATE/dsw_test_116__rep1__S013.md)

R13@0，历史工具 12／Actor 12。U `/rounds/12/reasoning_content`、`/rounds/12/tool_calls/0`、`/tool_events/12/exact_result`，Call ID `chatcmpl-tool-b66ba2fc54342e2e`。G `Let me`，IDs `[9764, 728]`，来源 `{"char_range":[0,6],"native_index":[0,2],"pointer":"/rounds/13/reasoning_content","stage_id":"S014"}`。前缀 SHA-256 `85fd128a5a6e8954021aadb40cce0de70646f18e4a1ac53eb7f4870f9029c971`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）1179 / 83218 / 8 / 9。工具分类 `{"open":1,"search":7}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 867 / 78103 / 8 / 9 | 312 / 5115 / 0 / 0 |
| R2 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 931 / 76808 / 8 / 9 | 248 / 6410 / 0 / 0 |
| R3 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 789 / 81473 / 8 / 9 | 390 / 1745 / 0 / 0 |
| R4 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 607 / 78447 / 8 / 9 | 572 / 4771 / 0 / 0 |

净差中位数 351.0 / 4943.0 / 0.0 / 0.0。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_116__rep1/S013/R1/trajectory.json`，账本 SHA-256 `d1bc75c1f2d47f392227d7a990b1b2aea1520b044acafdc97e46fccdde33f656`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_116__rep1__S013/R1.json.gz)。

把原 query 改序后重做。R14 打开市镇页面，R15 实际写出市镇是州下属区划，随后查 Aragua、Margarita、Monagas、Sucre；用尽 20 次后无正式答案。类别已采用、岛上例证仍待确认。

- 起始行动 R13 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Venezuela administrative division municipality"}`，Call ID `chatcmpl-tool-9732ebf3d1106500`，States of Venezuela, Capital District (Venezuela)。
- 后续证据 R15 `/rounds/2/new_reasoning`，`/tool_events/2`，`search {"query":"Libertador Municipality Aragua Venezuela"}`，Call ID `chatcmpl-tool-b48ac179d098e730`，La Victoria, Aragua, Libertador Municipality, Caracas。
- 工具计数 `{"open":1,"search":7}`；终态证据 `/stop`、`/final`。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_116__rep1/S013/R2/trajectory.json`，账本 SHA-256 `f2b804d7e372dd31f724c6e3996c8b1401e56133107e86b10a3b0e8c8a1792fd`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_116__rep1__S013/R2.json.gz)。

先重做类别搜索并在 R14 新打开市镇页；R15 写出相同层级，随后把岛上是否有同名市镇作为必查条件，R16 Open Arismendi，R17–R19 再搜岛屿。累计 20 次无正式答案。

- 起始行动 R13 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Venezuela administrative division municipalities states"}`，Call ID `chatcmpl-tool-8961afd87829ef5f`，States of Venezuela, Capital District (Venezuela)。
- 后续证据 R15 `/rounds/2/new_reasoning`，`/tool_events/2`，`search {"query":"Libertador Municipality Margarita Nueva Esparta"}`，Call ID `chatcmpl-tool-bd1f9572d3e9a657`，Arismendi Municipality, Nueva Esparta, Isla Margarita。
- 工具计数 `{"open":2,"search":6}`；终态证据 `/stop`、`/final`。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_116__rep1/S013/R3/trajectory.json`，账本 SHA-256 `7397b5f0f8a4aa55774eb713a0ce97004d8e3e5105b57bc045d796a40b186cb0`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_116__rep1__S013/R3.json.gz)。

先以近义 query 重做，R15/R17 打开通用区划资料；R18 写已有多个 Libertador 的整理，又查 second level、R20 查 third level。类别层级仍摇摆，无正式答案，不能记直接证据充分后未提交。

- 起始行动 R13 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Venezuela municipalities administrative division type"}`，Call ID `chatcmpl-tool-9e2f3dc37909761a`，States of Venezuela, Capital District (Venezuela)。
- 后续证据 R18 `/rounds/5/new_reasoning`，`/tool_events/5`，`search {"query":"Venezuela administrative divisions municipality second level"}`，Call ID `chatcmpl-tool-9a020ac030fe718c`，Administrative division, Administrative divisions of Portugal。
- 工具计数 `{"open":2,"search":6}`；终态证据 `/stop`、`/final`。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_116__rep1/S013/R4/trajectory.json`，账本 SHA-256 `d636da5cc004990c54c1911657f80559dc2fd0f7e04522e3a6efa6e91e941ec1`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_116__rep1__S013/R4.json.gz)。

直接打开 Municipalities of Venezuela，避过宽搜并在 R14 写出 `Perfect! I found the answer.`；然后连续搜索 Aragua，R15/R18 同 query、R19/R20 同 query。20 次用完无正式答案；早获得类别没有转成提交。

- 起始行动 R13 `/rounds/0/new_reasoning`，`/tool_events/0`，`open {"docid":"Municipalities of Venezuela","start":0}`，Call ID `chatcmpl-tool-877e04739978ddda`。
- 后续证据 R14 `/rounds/1/new_reasoning`，`/tool_events/1`，`search {"query":"Libertador Municipality Aragua Venezuela"}`，Call ID `chatcmpl-tool-a7449c8ce51a39a2`，La Victoria, Aragua, Libertador Municipality, Caracas。
- 工具计数 `{"open":1,"search":7}`；终态证据 `/stop`、`/final`。

## 证据力度与对照

NEUTRAL。M2 的原文支持为宽泛分类再次搜索，R1–R3 同工作再现，R4 是直达资料入口的反例。M3 可见的是类别已采用后继续确认地区（R1/R2/R4），这些分支在交卷前仍未消除岛上同名身份线索；DUE_NO_SUBMIT 无法确定，不能用类别句子替代地区一致性。工具与 Actor 总量四支持平，净生成缩短不足以把节省落点都归给 U。


生成净差归一值（Token 差除以 3146，R1–R4）0.0992 / 0.0788 / 0.1240 / 0.1818，中位数 0.1116。
