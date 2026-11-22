# Stage 审阅规则 V3.1 与新题检验

本轮在 Qwen3.5-9B 的四库已封存续跑上检验。首批旧20题中只改写4题；其余保持 [上一轮冻结提交](https://github.com/slyfeness/ledgercredit-private-review/blob/aaa4bd33e805a3c61411e72f48f54df7a25c5538/reports/tao4-rule-iteration-20-20261122/README.md) 的内容。

- [V3.1 规则全文](RULES_V3.1_FROZEN.md)，SHA-256 `cb9fd37bb419f4ab28a8a348e704d1e5595e309535b7aec1992385c8d8d641d1`
- [抽样口径](SAMPLING_METHOD.md) · [冻结候选池审计](SAMPLING_FRAME_AUDIT.json) · [实际覆盖账本](SAMPLE_COVERAGE.jsonl)
- [四条机制、旧4题改写、训练信号与未提交现象](FINAL_MECHANISMS_V31.md)
- [oracle_anchored 字段与 Gold 隔离](ORACLE_ANCHORED.md) · [实际输入核对](INPUT_PROTOCOL_VERIFICATION.jsonl)
- [Stage 逐题复核](REVIEWS/) · [原轨迹先读记录](PRESTATE/) · [四路径成本](CASE_ACCOUNTING.jsonl) · [BrowseComp-Plus 主答案补评](BCP_SEMANTIC_RATINGS.md)
- [规则边界与需要补证的问题](V31_NEW_TEST_LIMITS.md) · [完整性校验](SHA256SUMS.txt)

**当前覆盖受误删限制。** 20题规划中，17个 Stage 已固定，10组的原轨迹、切点和四支续跑均完整，已按原文复核40支。两个 SciCode 随机组另有8条真实续跑原件但缺冻结原轨迹，不能用于原新机制比较；3个 SciCode 原文筛选席位未锁定。5个已锁定的 BrowseComp-Plus／DSW／SAGE Stage 的20条续跑原件缺失。原样保留随机清单，缺失不当作反例。

本次取证和回收只读实验源。汇总单列 [文件恢复记录](RESTORE_RECORD.md)、[待找快照和目录](RECOVERY_ADMIN_REQUEST.md) 与 [证据索引](RAW_EVIDENCE_INDEX.jsonl)。
