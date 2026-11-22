# dsw_test_328__rep1__S006 四支复核

[原轨迹的 P、U、Z](../PRESTATE/dsw_test_328__rep1__S006.md)

R6@0，历史工具 5／Actor 5。U `/rounds/5/reasoning_content`、`/rounds/5/tool_calls/0`、`/tool_events/5/exact_result`，Call ID `chatcmpl-tool-80f98f0ded5be5e5`。G `Interesting!`，IDs `[81404, 0]`，来源 `{"char_range":[0,12],"native_index":[0,2],"pointer":"/rounds/6/reasoning_content","stage_id":"S007"}`。前缀 SHA-256 `f6659f2769b928e9c314bc7b485091a31f2ab52515526c21e8ee721fd11d9043`。G 字面没有新增人物、事实、答案或检索对象。

原 U＋Z（生成／Prompt／工具／Actor）13053 / 130841 / 15 / 16。工具分类 `{"open":5,"search":10}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | U · MODEL_FINAL_STOP · 仅账本 | 2028 / 93638 / 13 / 14 | 11025 / 37203 / 2 / 2 |
| R2 | N · UNEXECUTED_TOOL_PROTOCOL_STOP · 仅账本 | 1926 / 113863 / 15 / 16 | 11127 / 16978 / 0 / 0 |
| R3 | U · MODEL_FINAL_STOP · 仅账本 | 1043 / 29283 / 4 / 5 | 12010 / 101558 / 11 / 11 |
| R4 | U · MODEL_FINAL_STOP · 仅账本 | 1426 / 48966 / 7 / 8 | 11627 / 81875 / 8 / 8 |

净差中位数 11377.0 / 59539.0 / 5.0 / 5.0。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_328__rep1/S006/R1/trajectory.json`，账本 SHA-256 `73370f78c1b5e24d956dca07eb98cf75ce1964a9d223f81e6079a31f8b022f7a`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_328__rep1/S006/R2/trajectory.json`，账本 SHA-256 `d0591cbe9836411eb5dd530bb2e59559e0cc1a7bed3a59ed909fcaea19db1e0f`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_328__rep1/S006/R3/trajectory.json`，账本 SHA-256 `9f0077e7a8a53cacc6aaa142215b2eb33fc85c1f104fe856498c15b85d08df4f`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_328__rep1/S006/R4/trajectory.json`，账本 SHA-256 `c0d1b9094c2f940677bfdcdaed1ada378efbeae13a4700bd2500ecad35d8894e`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

## 证据力度与对照

固定样本分母保留。仅原文已审，四支账本成本可见但不能作为语义机制、解释质量或反例的原件支持。


生成净差归一值（Token 差除以 3146，R1–R4）3.5045 / 3.5369 / 3.8175 / 3.6958，中位数 3.6163。
