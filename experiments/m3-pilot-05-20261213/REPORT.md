# M3-Pilot-05 执行记录

9 条冻结输入各执行一次整轨迹请求，共 9 次。首个请求发出至最后一个响应返回用时 421.57 秒。重试 0 次，接口异常 0 次，截断 0 次，空正文 0 次。

## 输入与对照

- [Pilot-04 B 组原始对照](https://github.com/slyfeness/ledgercredit-private-review/tree/d95df1fec1586f743e4b65787d850aa544cadbf2/experiments/m3-pilot-04-20261213/RAW/B/)直接复用，未重新请求。[原输出](https://github.com/slyfeness/ledgercredit-private-review/tree/d95df1fec1586f743e4b65787d850aa544cadbf2/experiments/m3-pilot-04-20261213/OUTPUTS/B/)和[原映射](https://github.com/slyfeness/ledgercredit-private-review/tree/d95df1fec1586f743e4b65787d850aa544cadbf2/experiments/m3-pilot-04-20261213/MAPPED_OUTPUTS/B/)保留在基线固定提交。
- [指令](RUN_CODEX.md) · [实际系统提示词](PROMPT_M3.md) · [差异](PROMPT_DIFF.md) · [输入](INPUTS/) · [输入核验](INPUT_AUDIT.md) · [配置](CONFIG.json) · [请求摘要](REQUEST_SEAL.json)
- 第三部分以外的提示词逐字一致。新系统消息 SHA-256 为 b1dfeb9d41bfcaf3206f226513a63870e8e1cfc2f5e7b773d6d7d00e63d65551。9 条 user 消息、固定请求字段、对应副本、位置索引与映射代码已核验。每条 max_tokens 按 98304 减实际模板输入长度重算。
- Qwen3.8-27B，vLLM 0.19.1，双 TP2，无 MTP，每副本并发 3，前缀缓存开启，按搜索步数降序排队。温度 0.6，top_p 0.95，无请求 seed，思考开启，预算 8192。沿用原缓存盐和结束串。
- [完整请求与响应](RAW/) · [原始正文](OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [逐条成本](COST.json) · [结构核对](STRUCTURE.json)

## 运行与预算

UTC 起止时间为 2026-12-13T14:54:26.762+00:00 至 2026-12-13T15:01:28.334+00:00。启动至服务可用用时 134.28 秒，在线准备另用 0.51 秒。两项均未计入正式请求墙钟。

|输入 Token|思考 Token|正文 Token|总生成 Token|估计触及思考预算|结束标记异常|
|---:|---:|---:|---:|---:|---:|
|48913|63013|12468|75495|6/9|0|

输入与总生成取服务 usage。思考和正文独立重分词，控制标记与分词边界会使二者之和与总生成不同。按上一轮口径，考虑模板起始换行，首个思考结束标记偏移为 8191 或 8192 计触边。触边与输出截断分别统计。

## 解析及定位

两张表头齐全 9/9。未解析表行 0 行，表外非标题行 0 行。事件表 59 行中有 1 行无法唯一定位，状态表 60 行中有 20 行无法唯一定位。

直接调用基线 [mapping.py](mapping.py) 的 tables 函数，沿用 [LOCATIONS.json](LOCATIONS.json)。行为位置和历史来源分开存放。无法唯一定位的记录保留原始位置、行号、候选和原因，unit 置空。表中两项定位列为无法唯一定位行数 / 表行数。只做工程核验，不判定语义正误。

|轨迹|副本|输入|思考|正文|总生成|秒|触边|终止原因|事件定位|状态定位|未解析|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
|[new20c_01](OUTPUTS/new20c_01.md)|1|4566|8190|1679|9872|211.94|1|stop|0/9|0/8|0|
|[new20c_02](OUTPUTS/new20c_02.md)|0|4335|2790|863|3654|81.13|0|stop|0/6|0/6|0|
|[new20c_05](OUTPUTS/new20c_05.md)|0|4577|6800|866|7667|173.82|0|stop|0/6|0/6|0|
|[new20c_06](OUTPUTS/new20c_06.md)|0|6308|8191|1228|9421|213.59|1|stop|0/4|3/6|0|
|[new20c_09](OUTPUTS/new20c_09.md)|1|5284|8191|1961|10154|231.51|1|stop|0/9|5/9|0|
|[new20c_13](OUTPUTS/new20c_13.md)|0|6158|8191|2800|10993|247.97|1|stop|1/12|5/13|0|
|[new20c_15](OUTPUTS/new20c_15.md)|1|4619|4276|375|4650|101.13|0|stop|0/1|1/1|0|
|[new20c_18](OUTPUTS/new20c_18.md)|1|6401|8191|1667|9861|224.37|1|stop|0/7|6/6|0|
|[new20c_19](OUTPUTS/new20c_19.md)|1|6665|8193|1029|9223|209.55|1|stop|0/5|0/5|0|

## 异常索引

|文件行号|表|原始位置|原因|
|---|---|---|---|
|[new20c_06 L12](MAPPED_OUTPUTS/new20c_06.json)|states|S1 第三列、S1 第四列|multiple_units|
|[new20c_06 L13](MAPPED_OUTPUTS/new20c_06.json)|states|S8 第三列、S8 第四列|multiple_units|
|[new20c_06 L17](MAPPED_OUTPUTS/new20c_06.json)|states|S2 第四列、S11 第四列、S12 第二列|multiple_units|
|[new20c_09 L21](MAPPED_OUTPUTS/new20c_09.json)|states|S1 第三列、第四列|multiple_units|
|[new20c_09 L23](MAPPED_OUTPUTS/new20c_09.json)|states|S2 第三列、第四列|multiple_units|
|[new20c_09 L24](MAPPED_OUTPUTS/new20c_09.json)|states|S3 第三列、第四列|multiple_units|
|[new20c_09 L25](MAPPED_OUTPUTS/new20c_09.json)|states|S4 第三列、第四列|multiple_units|
|[new20c_09 L26](MAPPED_OUTPUTS/new20c_09.json)|states|S5 第三列、第四列|multiple_units|
|[new20c_13 L17](MAPPED_OUTPUTS/new20c_13.json)|events|S14 第二列、第四列|multiple_units|
|[new20c_13 L24](MAPPED_OUTPUTS/new20c_13.json)|states|S1 第三列、第四列|multiple_units|
|[new20c_13 L26](MAPPED_OUTPUTS/new20c_13.json)|states|S15 第三列、S16 第三列|multiple_units|
|[new20c_13 L28](MAPPED_OUTPUTS/new20c_13.json)|states|S4 第三列、第四列|multiple_units|
|[new20c_13 L29](MAPPED_OUTPUTS/new20c_13.json)|states|S17-S19 第三列、第四列|multiple_units, no_following_generation|
|[new20c_13 L30](MAPPED_OUTPUTS/new20c_13.json)|states|S2 第三列、S16 第三列|multiple_units|
|[new20c_15 L13](MAPPED_OUTPUTS/new20c_15.json)|states|S1 第三列；S1 第四列|multiple_units|
|[new20c_18 L15](MAPPED_OUTPUTS/new20c_18.json)|states|S1 第三列、第四列|multiple_units|
|[new20c_18 L16](MAPPED_OUTPUTS/new20c_18.json)|states|S1-S2 第三列|multiple_units|
|[new20c_18 L17](MAPPED_OUTPUTS/new20c_18.json)|states|S1-S18 第三列|multiple_units|
|[new20c_18 L18](MAPPED_OUTPUTS/new20c_18.json)|states|S1 第三列 E03；F|multiple_units|
|[new20c_18 L19](MAPPED_OUTPUTS/new20c_18.json)|states|S1-S2 第三列；S17 第三列；F|multiple_units|
|[new20c_18 L20](MAPPED_OUTPUTS/new20c_18.json)|states|S1-S18 第三列；S18 第四列；F|multiple_units|

## 资源

本次服务步骤 214928.551 已结束。四张卡显存回到 4, 4, 4, 4 MiB。常驻作业保留。[停服核验](GPU_IDLE.json) · [文件清单](SHA256SUMS)
