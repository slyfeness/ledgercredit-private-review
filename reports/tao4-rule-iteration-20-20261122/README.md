# 原 20 题的 Stage 审阅规则迭代

两轮都复核同一批 20 个 Stage、20 个不同题目、80 支已封存的续跑。模型为 Qwen/Qwen3.5-9B。第二轮原文自查没有发现需要再改规则的缺口，最终采用 V3。

- [最终通用审阅规则 V3](RULES_V3.md) · [用户提供的 V2](RULES_V2_USER.md) · [各轮规则改动及自查](ITERATION_LOG.md)
- [四库机制归纳、支持规模、反例与训练候选](FINAL_MECHANISMS.md)
- [逐支成本 CSV](ALIGNED_COST_20_X4.csv) · [原 U、原 Z、新续跑及费用中位数](CASE_ACCOUNTING_20.jsonl) · [7 份正式答复补评](SUPPLEMENTAL_SCORES.md)
- [切点、原问与引导定位](SCOPE_AND_BOUNDARIES.jsonl) · [100 份原文路径与 SHA-256](RAW_EVIDENCE_MANIFEST.jsonl) · [发布目录 SHA-256](SHA256SUMS.txt) · [机械验收](VALIDATION.md)

所有成本以同一切点计算 U＋Z−R。正数为节省。生成 Token、Prompt Token、实际工具调用量、Actor 请求分别统计。引导为原后继的两个 Token，已包含在 Prompt。C 为正确，W 为错误（含正式拒答），N 为未提交。补评后的 80 支有 20 C、11 W、49 N。

## 最终 20 份逐题记录

每行的证据目录有原轨迹、完整新轨迹四份和原 Stage 映射。JSON.gz 是逐文件无损压缩，下载后可本地解压核对。

| 数据集 | 原题与被删 Stage | 原状态 → 四支状态 | 完整原文 |
|---|---|---|---|
| BrowseComp-Plus | [1032__rep1/S019](ROUND_02/1032__rep1__S019.md) | N → N / N / N / N | [五份轨迹与映射](raw/BrowseCompPlus/1032__rep1__S019/) |
| BrowseComp-Plus | [1098__rep1/S017](ROUND_02/1098__rep1__S017.md) | N → N / N / N / N | [五份轨迹与映射](raw/BrowseCompPlus/1098__rep1__S017/) |
| BrowseComp-Plus | [429__rep1/S007](ROUND_02/429__rep1__S007.md) | N → N / N / N / N | [五份轨迹与映射](raw/BrowseCompPlus/429__rep1__S007/) |
| BrowseComp-Plus | [694__rep1/S015](ROUND_02/694__rep1__S015.md) | N → N / N / N / N | [五份轨迹与映射](raw/BrowseCompPlus/694__rep1__S015/) |
| BrowseComp-Plus | [930__rep1/S002](ROUND_02/930__rep1__S002.md) | N → N / N / N / W | [五份轨迹与映射](raw/BrowseCompPlus/930__rep1__S002/) |
| DeepSearchWorld | [dsw_test_105__rep1/S014](ROUND_02/dsw_test_105__rep1__S014.md) | N → N / N / N / N | [五份轨迹与映射](raw/DeepSearchWorld/dsw_test_105__rep1__S014/) |
| DeepSearchWorld | [dsw_test_134__rep1/S012](ROUND_02/dsw_test_134__rep1__S012.md) | W → N / N / N / W | [五份轨迹与映射](raw/DeepSearchWorld/dsw_test_134__rep1__S012/) |
| DeepSearchWorld | [dsw_test_186__rep1/S010](ROUND_02/dsw_test_186__rep1__S010.md) | C → N / N / N / N | [五份轨迹与映射](raw/DeepSearchWorld/dsw_test_186__rep1__S010/) |
| DeepSearchWorld | [dsw_test_242__rep1/S008](ROUND_02/dsw_test_242__rep1__S008.md) | N → C / C / C / C | [五份轨迹与映射](raw/DeepSearchWorld/dsw_test_242__rep1__S008/) |
| DeepSearchWorld | [dsw_test_265__rep1/S015](ROUND_02/dsw_test_265__rep1__S015.md) | N → N / N / N / N | [五份轨迹与映射](raw/DeepSearchWorld/dsw_test_265__rep1__S015/) |
| SAGE | [SAGE_EXISTING_BATCH02__SAGEE_0835/S001](ROUND_02/SAGE_EXISTING_BATCH02__SAGEE_0835__S001.md) | N → N / N / N / W | [五份轨迹与映射](raw/SAGE/SAGE_EXISTING_BATCH02__SAGEE_0835__S001/) |
| SAGE | [SAGE_NEW1000_BATCH03__SAGEN_0289/S001](ROUND_02/SAGE_NEW1000_BATCH03__SAGEN_0289__S001.md) | C → C / C / C / C | [五份轨迹与映射](raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0289__S001/) |
| SAGE | [SAGE_NEW1000_BATCH03__SAGEN_0376/S010](ROUND_02/SAGE_NEW1000_BATCH03__SAGEN_0376__S010.md) | C → C / C / C / C | [五份轨迹与映射](raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0376__S010/) |
| SAGE | [SAGE_NEW1000_BATCH03__SAGEN_0793/S007](ROUND_02/SAGE_NEW1000_BATCH03__SAGEN_0793__S007.md) | C → C / C / C / C | [五份轨迹与映射](raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0793__S007/) |
| SAGE | [SAGE_NEW1000_BATCH03__SAGEN_0908/S010](ROUND_02/SAGE_NEW1000_BATCH03__SAGEN_0908__S010.md) | N → N / N / N / C | [五份轨迹与映射](raw/SAGE/SAGE_NEW1000_BATCH03__SAGEN_0908__S010/) |
| SciCode | [35__step2/S005](ROUND_02/35__step2__S005.md) | C → C / C / C / W | [五份轨迹与映射](raw/SciCode/35__step2__S005/) |
| SciCode | [50__step4/S004](ROUND_02/50__step4__S004.md) | N → W / W / W / W | [五份轨迹与映射](raw/SciCode/50__step4__S004/) |
| SciCode | [73__step4/S004](ROUND_02/73__step4__S004.md) | W → W / W / N / W | [五份轨迹与映射](raw/SciCode/73__step4__S004/) |
| SciCode | [77__step6/S012](ROUND_02/77__step6__S012.md) | N → N / N / N / N | [五份轨迹与映射](raw/SciCode/77__step6__S012/) |
| SciCode | [80__step7/S003](ROUND_02/80__step7__S003.md) | N → N / N / N / N | [五份轨迹与映射](raw/SciCode/80__step7__S003/) |
