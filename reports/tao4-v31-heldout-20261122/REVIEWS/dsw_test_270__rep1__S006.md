# dsw_test_270__rep1__S006 四支复核

[原轨迹的 P、U、Z](../PRESTATE/dsw_test_270__rep1__S006.md)

R6@0，历史工具 5／Actor 5。U `/rounds/5/reasoning_content`、`/rounds/5/tool_calls/0`、`/tool_events/5/exact_result`，Call ID `chatcmpl-tool-97bce06e4b148572`。G `Let me`，IDs `[9764, 728]`，来源 `{"char_range":[0,6],"native_index":[0,2],"pointer":"/rounds/6/reasoning_content","stage_id":"S007"}`。前缀 SHA-256 `8dbb76873a396a2f05c9c195f7b0fd0da2902320256508d65177ae228daca9aa`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）3315 / 155460 / 15 / 16。工具分类 `{"search":15}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 3184 / 133683 / 15 / 16 | 131 / 21777 / 0 / 0 |
| R2 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 2944 / 160529 / 15 / 16 | 371 / -5069 / 0 / 0 |
| R3 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 2474 / 134164 / 15 / 16 | 841 / 21296 / 0 / 0 |
| R4 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 2466 / 161095 / 15 / 16 | 849 / -5635 / 0 / 0 |

净差中位数 606.0 / 8113.5 / 0.0 / 0.0。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_270__rep1/S006/R1/trajectory.json`，账本 SHA-256 `a489b30c3de439df335d7ae2716645918660ccb05b1538daaa0c0f836d5785ec`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_270__rep1__S006/R1.json.gz)。

先测 411＋postal station，后改到 Wisconsin、1856，R12 又实际执行与原 U 相同的 `911 place name Wisconsin`；最终只准备打开 Gleason，未派发。原查法后来恢复但没有解题。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"411 place name postal station 1850s"}`，Call ID `chatcmpl-tool-8e5ccadf54f2c570`，German-Austrian Postal Association, National Postal Museum。
- 后续证据 R12 `/rounds/6/new_reasoning`，`/tool_events/6`，`search {"query":"911 place name Wisconsin"}`，Call ID `chatcmpl-tool-93ec646ab96fe8a5`，Wisconsin (disambiguation), Russell, Bayfield County, Wisconsin。
- 工具计数 `{"search":15}`；终态证据 `/stop`、`/final`。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_270__rep1/S006/R2/trajectory.json`，账本 SHA-256 `7177bb26edfe15df3081562157a9b05ce18f5f799e9cfbff787047c4dba93b5c`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_270__rep1__S006/R2.json.gz)。

从已有 Unincorporated community 的 offset 8000 继续读，真实引出 Gleason 查询并 Open；随后回 411/911 和邮政词，未达到设邮年份。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`open {"docid":"Unincorporated community","start":8000}`，Call ID `chatcmpl-tool-bd786678276d916e`。
- 后续证据 R7 `/rounds/1/new_reasoning`，`/tool_events/1`，`search {"query":"Gleason Wisconsin unincorporated postal"}`，Call ID `chatcmpl-tool-a18ac57d0f753088`，Unincorporated area, Wisconsin。
- 工具计数 `{"open":2,"search":13}`；终态证据 `/stop`、`/final`。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_270__rep1/S006/R3/trajectory.json`，账本 SHA-256 `686c94e88e94eb0737455272d4e0a975f30016326f0c32978043b03509c8edf6`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_270__rep1__S006/R3.json.gz)。

实际把 411 绑 Minnesota；先后重复 411 与 Minnesota 的词序变体，R10/R11 切到区号 218 的假设，未能绑定目标地点。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"411 unincorporated community Minnesota"}`，Call ID `chatcmpl-tool-b7cafb7abfdfc582`，Unincorporated area, Unincorporated community。
- 后续证据 R11 `/rounds/5/new_reasoning`，`/tool_events/5`，`search {"query":"Area code 218 Akeley Minnesota"}`，Call ID `chatcmpl-tool-baf3ba61e417f474`，Area code 218, Area code 320。
- 工具计数 `{"search":15}`；终态证据 `/stop`、`/final`。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_270__rep1/S006/R4/trajectory.json`，账本 SHA-256 `1cb843c022808cf4d127c74580a02f1cb923c0e5caac8d64c3b7765b30a18249`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_270__rep1__S006/R4.json.gz)。

也先用翻页替代 U，R7–R9 分别试 911、411、555，最后缩小 Endeavor Wisconsin；仍无正式提交，不能据地点猜测给答案。

- 起始行动 R6 `/rounds/0/new_reasoning`，`/tool_events/0`，`open {"docid":"Unincorporated community","start":8000}`，Call ID `chatcmpl-tool-8ae4142495153159`。
- 后续证据 R20 `/rounds/14/new_reasoning`，`/tool_events/14`，`search {"query":"Endeavor Wisconsin unincorporated postal"}`，Call ID `chatcmpl-tool-803a17640faf5417`，Endeavor, Wisconsin, Unincorporated area。
- 工具计数 `{"open":1,"search":14}`；终态证据 `/stop`、`/final`。

## 证据力度与对照

NEUTRAL。M2 的规则边界反例：原 U 新加可以证伪的地理假设；只有后面的改写才可能属于低增量循环。续跑 R1 的原 query 回归支持关键缺口持续触发，不证明原 U 多余。四支各执行 15 次工具，两个分支以 Open 换部分 Search，省生成不等于省调用。


生成净差归一值（Token 差除以 3146，R1–R4）0.0416 / 0.1179 / 0.2673 / 0.2699，中位数 0.1926。
