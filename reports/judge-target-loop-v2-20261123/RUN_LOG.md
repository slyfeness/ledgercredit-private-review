# v2 标注运行记录

- Slurm 作业 197541，标注 UTC 2026-11-23T13:05:03+00:00 至 2026-11-23T13:14:28+00:00。
- 模型 gpt-oss-120b，v6.1 本地请求适配器，temperature 0，输出上限 6144 token。
- 冻结划分 SHA-256 f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67，测试题 166，入选 ID 全部在训练集。
- Gold SHA-256 c2611b48ab852152b289c4437db0fa988a04be280a4e5a9486d6b5380fdeeb33。仅用于程序在真实 Final 内定位提交实体，实体请求只含该轨迹实际提交内容。
- 170 在训练集，未启用备选。 
- 调用标签的历史只附同轨迹更早查询编号和查询，用于核对策略变化。
- 引文校验对 Unicode、大小写、空白和标点归一化，证据范围限指定 doc_rank 的片段。
- 调用标签的重试在原请求 JSON 末尾追加首次错误原文。其余阶段每个条目一次。
- supported 只计入主条件，因为单条调用只有一个 outcome 和一段证据。
- 采纳的 set 归因要求两轮内实体一致，并有 next_step_changed 或思考引文直接复用了检索引文。第二轮还有新的相关反馈或缺失标注时，保留闭合新增这一条判据。
- 逐轮标签失败时仅保留上次已知状态；失败轮中断连续锁定或循环。严格重复沿用冻结口径。

|阶段|请求数|首次失败|重试数|重试后仍失败|JSON 解析失败|阶段秒数|请求合计秒数|
|---|---:|---:|---:|---:|---:|---:|---:|
|conditions|4|4|0|0|0|149.233|409.496|
|calls|58|13|13|2|0|151.493|2122.051|
|rounds|49|4|0|0|0|396.593|1075.246|
|entity|5|0|0|0|0|16.559|35.617|

## 失败原因

- conditions condition_id_or_type · 4
- calls evidence_quote_wrong_rank: quote not in doc_rank 1 · 2
- calls evidence_quote_wrong_rank: quote not in doc_rank 2 · 1
- calls strategy_none_basis_nonempty · 12
- rounds thought_quote_not_verbatim · 3
- rounds unchanged_thought_quote_nonempty · 1

## 冻结输入与提示词哈希

- 170__rep1 e9e2bcdb506f93d5df1720723d0800bc121d75c953e7651629d661995a18dd63
- 528__rep1 85f84fc48ac2c5056afdb7e2a2bc3a930b365252544501ffd159ff1337b5962b
- 970__rep1 ece60849dd2e909cdc8c4474fc58f449da3dad42df279c55609c9a0c2f41216f
- 20__rep1 cf70e99f0bdba407e588f26cbff80a90b69c8b46e86418d288e797486a86fd2b
- conditions afc06d8f1ae2303b7447ed0322f7d8988802f5a12114bf87ba16303d66ee9028
- calls a3fce9ef882c991bf85ec1e42f9eb8614495fa2c6bd644f82121d178f52f4379
- rounds 844500d0d6f75c0f1de8a410fe1037b37ed3db65d093ed7d380e686e131e4865
- entity 7e3ad6d1b876eec8e82383c6cbfaf2c8e1a05ba62a85cbaad3cee668ec352c99

## 首批条件响应与续跑

- 首批 197539 共四次拆条件，均返回有效 JSON，但类型或编号未通过枚举校验。
- 保留首批原始请求和响应。按已有的反事实理由统一类型与编号，20 的一段引文对齐到题面，528 的请求字段逐字补入。
- 后续作业只发首次调用标签、逐轮状态和同实体请求。拆条件请求没有重发。两批使用相同提示词哈希。
