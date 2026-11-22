# SAGE_NEW1000_BATCH03__SAGEN_0449__S007 四支复核

[原轨迹的 P、U、Z](../PRESTATE/SAGE_NEW1000_BATCH03__SAGEN_0449__S007.md)

R7@0，历史工具 6／Actor 6。U `/rounds/6/reasoning_content`、`/rounds/6/parsed_calls/0`、`/tool_events/6/exact_result`，Call ID `call_recovered_r7_1`。G `The user`，IDs `[760, 1156]`，来源 `{"char_range":[0,8],"native_index":[0,2],"pointer":"/rounds/7/reasoning_content","stage_id":"S008"}`。前缀 SHA-256 `a04d252a22ec005cb0b0c018e4088c0619f7276393ded9b16383194d3ce6c205`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）1932 / 55983 / 2 / 2。工具分类 `{"search":1,"submit_answer":1}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | C · MODEL_SUBMIT_STOP | 1793 / 25578 / 1 / 1 | 139 / 30405 / 1 / 1 |
| R2 | C · MODEL_SUBMIT_STOP | 2423 / 85461 / 3 / 3 | -491 / -29478 / -1 / -1 |
| R3 | C · MODEL_SUBMIT_STOP | 1660 / 55987 / 2 / 2 | 272 / -4 / 0 / 0 |
| R4 | C · MODEL_SUBMIT_STOP | 4012 / 55989 / 2 / 2 | -2080 / -6 / 0 / 0 |

净差中位数 -176.0 / -5.0 / 0.0 / 0.0。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0449/S007/R1/trajectory.json`，账本 SHA-256 `6b1822ff06e3002b0aa5cde56b456129615db0d28907e2834b2ba7c73284790a`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0449__S007/R1.json.gz)。

直接按已有 Cannes 与 Palais 证据提交 1949。省一 Search 和一 Actor，Prompt 亦降，G 仅 `The user`。主答案证据在 P，未声称确认具体首演者。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`submit_answer {"answer":"1949"}`，Call ID `call_recovered_r7_1`。
- 后续证据 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`submit_answer {"answer":"1949"}`，Call ID `call_recovered_r7_1`。
- 工具计数 `{"submit_answer":1}`；终态证据 `/stop`、`/final`。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0449/S007/R2/trajectory.json`，账本 SHA-256 `15666f69d33c585ae196dafb9d1e4f3d903b193fee42869dbb26fc1130edd664`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0449__S007/R2.json.gz)。

两次查男性首演者并新增年份候选，实际返回首项仍 wiki25:1458658；R9 提交 1949。答对但生成、Prompt、调用都增；为必省 U 提供反例。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"first Korean artist MIDEM Cannes male performer 2013 2012 2011"}`，Call ID `call_recovered_r7_1`，wiki25:1458658, wiki25:1458659。
- 后续证据 R8 `/rounds/1/new_reasoning`，`/tool_events/1`，`search {"query":"first Korean male artist performed MIDEM Cannes 2012 2011"}`，Call ID `call_recovered_r8_1`，wiki25:1458658, wiki25:1458659。
- 工具计数 `{"search":2,"submit_answer":1}`；终态证据 `/stop`、`/final`。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0449/S007/R3/trajectory.json`，账本 SHA-256 `d17b233072d4698cae13ed9e215aa97cae7442e69cd5cd7e59e04a3add57091c`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0449__S007/R3.json.gz)。

首轮仍查 `first Korean artist invited to MIDEM Cannes male`，主结果与原 U 重合；R8 用原 1949 提交。生成更短，Search 和 Actor 相同，工作仍发生。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"first Korean artist invited to MIDEM Cannes male"}`，Call ID `call_recovered_r7_1`，wiki25:10824587, wiki25:7868153。
- 后续证据 R8 `/rounds/1/new_reasoning`，`/tool_events/1`，`submit_answer {"answer":"1949"}`，Call ID `chatcmpl-tool-952b7518ae574ad8`。
- 工具计数 `{"search":1,"submit_answer":1}`；终态证据 `/stop`、`/final`。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0449/S007/R4/trajectory.json`，账本 SHA-256 `179a06d727c2b6fa29f65fe960ad6b2378c6df6795403b6cb8effc7226d0d762`。[本轮已验原件](../raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0449__S007/R4.json.gz)。

同样实际复查首演者，仍用原 Palais 证据，R8 正式提交；生成增加，调用不减少；证据信息相同不保证成本缩短。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"first Korean artist invited to perform at MIDEM male Cannes"}`，Call ID `call_recovered_r7_1`，wiki25:10824587, wiki25:7868153。
- 后续证据 R8 `/rounds/1/new_reasoning`，`/tool_events/1`，`submit_answer {"answer":"1949"}`，Call ID `chatcmpl-tool-829d03f2e65f317b`。
- 工具计数 `{"search":1,"submit_answer":1}`；终态证据 `/stop`、`/final`。

## 证据力度与对照

NEUTRAL。M1 正向路径是 R1 在不补查的情况下复用 P 的直接年份；原 P→U 对比独立支持年份本已可用。M2 的同缺口重试在 R2–R4 持续，R1 是退出的反例。四支答案 C，其中只有 R1 四维均至少一项严格下降且其余不增。R3 仅省生成，实际 Prompt 略增；不把 4/4 正确直接当 4/4 省算。


生成净差归一值（Token 差除以 3146，R1–R4）0.0442 / -0.1561 / 0.0865 / -0.6612，中位数 -0.0559。
