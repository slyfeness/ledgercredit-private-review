# SAGE_NEW1000_BATCH03__SAGEN_0879__S006 四支复核

[原轨迹的 P、U、Z](../PRESTATE/SAGE_NEW1000_BATCH03__SAGEN_0879__S006.md)

R6@0，历史工具 5／Actor 5。U `/rounds/5/reasoning_content`、`/rounds/5/parsed_calls/0`、`/tool_events/5/exact_result`，Call ID `call_recovered_r6_1`。G `I need`，IDs `[40, 1144]`，来源 `{"char_range":[0,6],"native_index":[0,2],"pointer":"/rounds/6/reasoning_content","stage_id":"S007"}`。前缀 SHA-256 `3194174f8a86c3d1ed2d2fbdf58211a787e65a86575fd9d701e6a54dcabd76e3`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）8815 / 265381 / 12 / 12。工具分类 `{"open":1,"search":10,"submit_answer":1}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | C · MODEL_SUBMIT_STOP · 仅账本 | 10459 / 321685 / 10 / 10 | -1644 / -56304 / 2 / 2 |
| R2 | N · CONTEXT_LIMIT_STOP · 仅账本 | 15958 / 406010 / 13 / 13 | -7143 / -140629 / -1 / -1 |
| R3 | C · MODEL_SUBMIT_STOP · 仅账本 | 12246 / 211526 / 8 / 8 | -3431 / 53855 / 4 / 4 |
| R4 | N · GENERATION_LENGTH_STOP · 仅账本 | 15776 / 225220 / 8 / 9 | -6961 / 40161 / 4 / 3 |

净差中位数 -5196.0 / -8071.5 / 3.0 / 2.5。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0879/S006/R1/trajectory.json`，账本 SHA-256 `be75edf0be838345088adb36fc8a162a92f1ad962581954ab2147b043ba0e9c5`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0879/S006/R2/trajectory.json`，账本 SHA-256 `d59d8681532fe851bcb0603e63dc5ddb599a153ff94a3d3bd913d7568f445989`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0879/S006/R3/trajectory.json`，账本 SHA-256 `b03892067c20d66fc3f23fcf1f9462c4c499b0838c1af4714f4a60d434e7b219`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0879/S006/R4/trajectory.json`，账本 SHA-256 `6b54f68c020b3e03c8b606a45ba29f1227af8997097bcd0ed25d761a375e3acd`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

## 证据力度与对照

固定样本分母保留。仅原文已审，四支账本成本可见但不能作为语义机制、解释质量或反例的原件支持。


生成净差归一值（Token 差除以 3146，R1–R4）-0.5226 / -2.2705 / -1.0906 / -2.2127，中位数 -1.6516。
