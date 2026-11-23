# 单轨迹账本标注运行记录

- 轨迹 170__rep1。Slurm 作业 197586。
- 标注 UTC 2026-11-23T14:05:51+00:00 至 2026-11-23T14:22:04+00:00，墙钟 972.756 秒，请求耗时合计 972.611 秒。
- 本地 Judge gpt-oss-120b，temperature 0，reasoning_effort high，M3 v2 的 seed 与 12,288 token 输出上限。
- 仅 170，已核对冻结训练划分，测试划分含 166 个 ID。
- 编号从 1 开始。7 个搜索 Stage 与 native Actor round 1–7、bcp-adoption-probe 的 v6.1 Unit 1–7 一一对应。第 8 轮是正式答案，不另作搜索 Stage。
- 冻结支持事件 k1、k2 都是 Unit 5，即本次 Stage 5。断言和支持判定读取已有产物，严格重复沿用冻结函数。
- 固定搜索库无独立标题字段，原返回中 35 条标题缺失记为 null。正文直接截取 actor 已看到的片段前 800 字。
- 标准答案字段未进入请求。本次冻结断言表需遮蔽的标准答案字符串出现次数 0。
- B 读完整账本。逐步截止位置由提示词规定，输入只携带 A 的 intent、new_info、reaction、reaction_quote 和硬事实。

|Judge 请求|解析失败|重试|传输失败|最终无可解析输出|
|---:|---:|---:|---:|---:|
|8|0|0|0|0|

A 引文原样匹配 3/7 条，空或缺失 0 条，超过 20 词 0 条。仅记录引文匹配。

## 冻结来源哈希

- trajectory_sha256 e9e2bcdb506f93d5df1720723d0800bc121d75c953e7651629d661995a18dd63
- split_sha256 f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67
- support_sha256 b148208eca85c044cc72f40ecabaea3458f29fe3b0712780ad86069a59b085c2
- assertion_table_sha256 9b2eb0b736f24465eadb9298a05e824c5cd97f51ad2e0af7516d816c0457bab0
- prompt_A 69f41585cbd7562bf52e584a9604f0f88cd78cad2dee4a6a229df1daa340b394
- prompt_B cbe4e99213481679eaaa89c4e97e16884094ceaf9cb33474787900654aa81d87
