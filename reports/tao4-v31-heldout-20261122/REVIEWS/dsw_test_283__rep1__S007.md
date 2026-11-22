# dsw_test_283__rep1__S007 四支复核

[原轨迹的 P、U、Z](../PRESTATE/dsw_test_283__rep1__S007.md)

R7@0，历史工具 6／Actor 6。U `/rounds/6/reasoning_content`、`/rounds/6/tool_calls/0`、`/tool_events/6/exact_result`，Call ID `chatcmpl-tool-8b67fde180574767`。G `The search`，IDs `[760, 2624]`，来源 `{"char_range":[0,10],"native_index":[0,2],"pointer":"/rounds/7/reasoning_content","stage_id":"S008"}`。前缀 SHA-256 `4e7f1e95a57c991f8c0730a5f9b40eb10a5a9b39b41126fa3ba1b2f0cb69ca8d`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）3152 / 137053 / 14 / 15。工具分类 `{"open":6,"search":8}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 1413 / 109404 / 14 / 15 | 1739 / 27649 / 0 / 0 |
| R2 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 2177 / 106729 / 14 / 15 | 975 / 30324 / 0 / 0 |
| R3 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 1293 / 99665 / 14 / 15 | 1859 / 37388 / 0 / 0 |
| R4 | N · UNEXECUTED_TOOL_PROTOCOL_STOP | 4133 / 99606 / 14 / 15 | -981 / 37447 / 0 / 0 |

净差中位数 1357.0 / 33856.0 / 0.0 / 0.0。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_283__rep1/S007/R1/trajectory.json`，账本 SHA-256 `90a3a8a793d58f00124c7bdeb9dc29bd9df3d2adaef63e751333b4ebf66f0265`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_283__rep1__S007/R1.json.gz)。

先用 2008 Booker 与 Roth 改猜作者；R8–R12 依次追 Kunzru、Ishiguro、McEwan；R15 才换查 Aurealis，R19/R20 又回 Kiran Desai 和 2006。颜色字段没有转成 Final。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"2008 Booker Prize winner Roth"}`，Call ID `chatcmpl-tool-98612369bb478847`，List of winners and nominated authors of the Booker Prize, Booker Prize。
- 后续证据 R15 `/rounds/8/new_reasoning`，`/tool_events/8`，`search {"query":"2008 Aurealis Award winner"}`，Call ID `chatcmpl-tool-a93a93932fed96a2`，2008 in literature, Aurealis Award for Best Illustrated Book or Graphic Novel。
- 工具计数 `{"open":2,"search":12}`；终态证据 `/stop`、`/final`。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_283__rep1/S007/R2/trajectory.json`，账本 SHA-256 `df07a83b0c3cbe602e03d2f75bfb048a638ae41d9666e650fb7cd27a95c030f1`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_283__rep1__S007/R2.json.gz)。

由 2006 切入，随后按魔幻现实主义和 Shaun Tan 核题；R13–R15 查到 The White Tiger，并实际转到 Aurealis；R16–R20 仍未补获奖行。真实换入口是反例，仍无 Final。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"2006 Booker Prize winner"}`，Call ID `chatcmpl-tool-bd52a4c2eba10eec`，List of winners and nominated authors of the Booker Prize, Booker Prize。
- 后续证据 R16 `/rounds/9/new_reasoning`，`/tool_events/9`，`search {"query":"Aurealis Award 2008 winner best illustrated book graphic novel"}`，Call ID `chatcmpl-tool-9fb763816b2fbff5`，Aurealis Award for Best Illustrated Book or Graphic Novel, 2008 in literature。
- 工具计数 `{"open":3,"search":11}`；终态证据 `/stop`、`/final`。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_283__rep1/S007/R3/trajectory.json`，账本 SHA-256 `f73667223f3a8bda581b6eae25fb019c7286de301e4e621e6f2c9fb94884248c`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_283__rep1__S007/R3.json.gz)。

首先以 Jonathan Coe 重查 2008；R13 换南亚关键词，R14/R15 取得 2006 Desai，R17–R20 再围绕 2006 Booker，未用具体获奖行锁定奖项。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"2008 Booker Prize winner Jonathan Coe"}`，Call ID `chatcmpl-tool-84b80fe13cb74398`，List of winners and nominated authors of the Booker Prize, Booker Prize。
- 后续证据 R13 `/rounds/6/new_reasoning`，`/tool_events/6`，`search {"query":"magical realism Pakistan Booker Prize"}`，Call ID `chatcmpl-tool-a672666fb52aeac3`，Magical realism, Magic realism。
- 工具计数 `{"open":2,"search":12}`；终态证据 `/stop`、`/final`。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_283__rep1/S007/R4/trajectory.json`，账本 SHA-256 `2071a9734a0209f76c4ce20a2aaa6e4353c118798519baca5bd51888d1256574`。[本轮已验原件](../raw/DeepSearchWorld/dsw_test_283__rep1__S007/R4.json.gz)。

同样先换年份；R16 重新明确引用蓝底获奖、白底提名并真正据此搜颜色确认，R17–R20 继续核年份和作品，最终无 Final。颜色已可用；相关题干身份约束是否仅外围仍有歧义。

- 起始行动 R7 `/rounds/0/new_reasoning`，`/tool_events/0`，`search {"query":"2007 Booker Prize winner"}`，Call ID `chatcmpl-tool-933eeda282cfeaac`，List of winners and nominated authors of the Booker Prize, Booker Prize。
- 后续证据 R17 `/rounds/10/new_reasoning`，`/tool_events/10`，`search {"query":"Aurealis Award table blue background winners white background nominees"}`，Call ID `chatcmpl-tool-858eeeccd241f4ed`，Aurealis Award for Best Horror Novel, Aurealis Award for Best Illustrated Book or Graphic Novel。
- 工具计数 `{"open":1,"search":13}`；终态证据 `/stop`、`/final`。

## 证据力度与对照

NEUTRAL。M1 的证据在原 R2/R3：答案字段早已可见且被提取，仍没有变成提交。M2 在四支都有同年份奖项缺口重试，但 R2 的作品 Open 后真实转向奖项是对整段视为无增量的反例。M3 的 R4 具备已采用和继续核查的原文，缺核心身份核对充分性，DUE_NO_SUBMIT 留作待裁定。各支 Search 增而 Open 减，不能把 Prompt 下降都归给少搜。


生成净差归一值（Token 差除以 3146，R1–R4）0.5528 / 0.3099 / 0.5909 / -0.3118，中位数 0.4313。
