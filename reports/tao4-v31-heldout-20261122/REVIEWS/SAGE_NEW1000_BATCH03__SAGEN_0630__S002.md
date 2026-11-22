# SAGE_NEW1000_BATCH03__SAGEN_0630__S002 四支复核

[原轨迹的 P、U、Z](../PRESTATE/SAGE_NEW1000_BATCH03__SAGEN_0630__S002.md)

R1–R4 原输入审核未恢复，故实际 G 和切点输入哈希未验证。

原 U＋Z（生成／Prompt／工具／Actor）10339 / 9118 / 2 / 3。工具分类 `{"search":2}`。

| 支 | 账本状态／评分 | 实际成本 | U＋Z−R |
| --- | --- | --- | --- |
| R1 | C · MODEL_SUBMIT_STOP · 仅账本 | 1927 / 68266 / 9 / 9 | 8412 / -59148 / -7 / -6 |
| R2 | C · MODEL_SUBMIT_STOP · 仅账本 | 1223 / 52747 / 6 / 6 | 9116 / -43629 / -4 / -3 |
| R3 | U · MODEL_FINAL_STOP · 仅账本 | 8981 / 337512 / 19 / 20 | 1358 / -328394 / -17 / -17 |
| R4 | N · GENERATION_LENGTH_STOP · 仅账本 | 11298 / 27627 / 5 / 6 | -959 / -18509 / -3 / -3 |

净差中位数 4885.0 / -51388.5 / -5.5 / -4.5。正表示续跑消耗下降。原生成净差可另除以 3146；G 预填已在 Prompt 内，未重复加计。

## 四支证据

### 续跑 1

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0630/S002/R1/trajectory.json`，账本 SHA-256 `dd7616a194d797b541daef2cba3bfd8c6e25997df0d4384c5abff42885f1dc7b`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 2

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0630/S002/R2/trajectory.json`，账本 SHA-256 `a2d0c56ed549645f27eab367411aab0af62920fba63f71b35d46f0a186bdaf7f`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 3

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0630/S002/R3/trajectory.json`，账本 SHA-256 `f8c1386acde31695dafd822459423f72523aae3aa4c9fcee5a861dbd8e29fa92`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

### 续跑 4

源 `/file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/SAGE/branches/SAGE_NEW1000_BATCH03__SAGEN_0630/S002/R4/trajectory.json`，账本 SHA-256 `06db954cf537122a1123dc34267d49ce90782d8f036af6cdcc8aa482737f90ba`。

该路径未能取回通过同一 SHA-256 的原件。日志中的中间判断、Call/Return 和答案正误不作复核裁定。

## 证据力度与对照

固定样本分母保留。仅原文已审，四支账本成本可见但不能作为语义机制、解释质量或反例的原件支持。


生成净差归一值（Token 差除以 3146，R1–R4）2.6739 / 2.8976 / 0.4317 / -0.3048，中位数 1.5528。
