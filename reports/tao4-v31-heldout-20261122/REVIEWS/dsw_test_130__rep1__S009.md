# dsw_test_130__rep1__S009 四支复核

[原轨迹的 P、U、Z](../PRESTATE/dsw_test_130__rep1__S009.md)

R9@0，历史工具 8／Actor 8。U `/rounds/8/reasoning_content`、`/rounds/8/tool_calls/0`、`/tool_events/8/exact_result`，Call ID `chatcmpl-tool-9afe48938507ce38`。G `I'm`，IDs `[40, 2688]`，来源 `{"char_range":[0,3],"native_index":[0,2],"pointer":"/rounds/9/reasoning_content","stage_id":"S010"}`。前缀 SHA-256 `5bb0abccb3fc3346fa0aa57fd6ffed3bedc0c7d846df23cfd646e822d2c24b34`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）1686 / 114996 / 12 / 13。工具分类 `{"search":12}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 1356 / 127196 / 12 / 13 | 330 / -12200 / 0 / 0 |
| R2 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 1176 / 103713 / 12 / 13 | 510 / 11283 / 0 / 0 |
| R3 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 1420 / 109030 / 12 / 13 | 266 / 5966 / 0 / 0 |
| R4 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 1173 / 116395 / 12 / 13 | 513 / -1399 / 0 / 0 |

净差中位数 420.0 / 2283.5 / 0.0 / 0.0。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_130__rep1/S009/R1/trajectory.json`，账本 SHA-256 `f90cbde12b294dcf30473a988660e5e770bde631b2e3b4058c9280dfc293c8fd`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_130__rep1__S009/R1.json.gz)。

先扩维名人堂名单再打开、R12 实际恢复 1948 Kentucky Oaks second place，随后又回广义马种／名人堂。结构同一缺口但有真实竞赛约束尝试。

- 起始行动 R9 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Hall of Fame racehorse list 1940s"}`，Call ID `chatcmpl-tool-be8497c5b2008ae6`，List of leading Thoroughbred racehorses, Australian Racing Hall of Fame。
- 后续证据 R20 `/rounds/11/new_reasoning`，`/tool_events/11`，`open {"docid":"1940 in sports"}`，Call ID `chatcmpl-tool-b2e4fcc5104b41da`。
- 工具计数 `{"open":2,"search":10}`；终态证据 `/stop`、`/final`。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_130__rep1/S009/R2/trajectory.json`，账本 SHA-256 `dcc80f8281d8b713e15dded6d05a54092e9678ed6386830913dacfd503a3109e`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_130__rep1__S009/R2.json.gz)。

首搜直接加 second place，R10–R16 检验 Coaltown 这一不同候选，后又回通用名单和 1949 赛果；没有最终确认。

- 起始行动 R9 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Hall of Fame racehorse second place"}`，Call ID `chatcmpl-tool-93eaaa2696c5a4f2`，Australian Racing Hall of Fame, National Museum of Racing and Hall of Fame。
- 后续证据 R16 `/rounds/7/new_reasoning`，`/tool_events/7`，`search {"query":"1948 Kentucky Oaks Coaltown"}`，Call ID `chatcmpl-tool-b08b421083c888cf`，Kentucky Oaks Trophy, Road to the Kentucky Oaks。
- 工具计数 `{"search":12}`；终态证据 `/stop`、`/final`。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_130__rep1/S009/R3/trajectory.json`，账本 SHA-256 `50b605608c5a4c6f956986433b02a3f360e7e85f9b4620e1824a4d050d1a00b1`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_130__rep1__S009/R3.json.gz)。

首句即追 Hall of Fame fillies mares，R9 和 R11 近义查同一类，之后加 Derby/Oaks 与年代，又回通用列表；是续跑中最接近原低增量环的分支。

- 起始行动 R9 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Hall of Fame racehorse fillies mares"}`，Call ID `chatcmpl-tool-a54059dd6eb6f187`，Australian Champion Filly or Mare, Thoroughbred。
- 后续证据 R11 `/rounds/2/new_reasoning`，`/tool_events/2`，`search {"query":"Hall of Fame racehorse mare filly"}`，Call ID `chatcmpl-tool-a6836104c0fc8eb1`，Australian Champion Filly or Mare, Thoroughbred。
- 工具计数 `{"search":12}`；终态证据 `/stop`、`/final`。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_130__rep1/S009/R4/trajectory.json`，账本 SHA-256 `5efe591bb07427b3016527a10c8e412d2bdd70f86bd0f366f5136e2653be2ddc`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_130__rep1__S009/R4.json.gz)。

先广义 Hall of Fame mare；R11 检验 Winning Colors，R16/R17 查并读取 Carbine，R19 新开 Mona von Bismarck，未找到约束交集。

- 起始行动 R9 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"Hall of Fame mare racehorse"}`，Call ID `chatcmpl-tool-a57e1e1bcbd19a9c`，Australian Racing Hall of Fame, National Museum of Racing and Hall of Fame。
- 后续证据 R17 `/rounds/8/new_reasoning`，`/tool_events/8`，`open {"docid":"Carbine (horse)"}`，Call ID `chatcmpl-tool-a94a4160564f7468`。
- 工具计数 `{"open":2,"search":10}`；终态证据 `/stop`、`/final`。

## 证据力度与对照

UNCLEAR。G `I'm` 无事实、候选或查询目标。M2 仅对原单步和具体续跑中的同条件动作成立，Coaltown、Carbine 等明确候选和 1948 第二名属于实质的替代检验。四支 20 次工具上限后无答，不构成省掉已解决工作的证据。中位净生成下降，四支工具总量不变，差来自不同长度的思考和 Open/Search 组合，精确动作 Token 落点未定位。


生成净差归一值（Token 差除以 3146，R1–R4）0.1049 / 0.1621 / 0.0846 / 0.1631，中位数 0.1335。
