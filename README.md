> 最新实验：[narr v2 + mech v1 完整结果](experiments/chain-local-narr2-mech1-20261130/README.md)。

> 最新补充：[Stage v1 双模型与 narr v1／R4 完整结果](sync/narr-v1-r4-20261130/README.md)。

# LedgerCredit 完整项目审查归档（2026-11-30）

本分支汇总已有代码、提示词、规则、报告、人工理想链、逐步账本以及各阶段模型生成链。
先读 [链条索引](CHAIN_INDEX.md) 和 [每份生成结果目录](GENERATED_CHAIN_CATALOG.md)，再读 experiments/ 下各版本的报告与代码。
最新 r4.6 的 60 条逐轨迹双遍对照见 experiments/chain-local-e2e-v136-r46-20261130/FULL_FOR_CLAUDE/。
model_outputs/ 保留生成 JSON、原始生成正文/思考（存在时）及用量。未上传请求正文、服务凭证和运维日志。

JSON 账本仅剔除调用请求封套，语义字段保留；Markdown 链原样保留。MANIFEST.json 同时给出来源和上传内容 SHA-256。
EXCLUSIONS.json 记录大输入归档及禁止读取的封存评审目录。模型权重、训练数据集、缓存、密钥、SSH 配置和服务回执不属于 Git 交付物。
这次只整理既有文件，没有运行新实验，也没有评价链条质量。保留旧版本失败与中止的报告，不能将归档等同于通过验收。
公开代码入口：https://github.com/slyfeness/redundancy-mechanism-analysis/tree/release/ledgercredit-20261130

project/ 另存当前工作区的算法、训练框架、配置和单测源码。公开历史基线在公开仓库保留。
