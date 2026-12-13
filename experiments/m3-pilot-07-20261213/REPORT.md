# M3-Pilot-07 执行记录

9 条冻结输入各执行一次整轨迹请求，共 9 次。首个请求发出至最后一个响应返回用时 412.35 秒。重试 0 次，接口异常 0 次，截断 0 次，空正文 0 次。

## 输入与对照

- [Pilot-05 原始对照](https://github.com/slyfeness/ledgercredit-private-review/tree/7ee9054f8b9c1431a6533e910f720249eaabb7c0/experiments/m3-pilot-05-20261213/RAW/)直接复用，未重新请求。[原输出](https://github.com/slyfeness/ledgercredit-private-review/tree/7ee9054f8b9c1431a6533e910f720249eaabb7c0/experiments/m3-pilot-05-20261213/OUTPUTS/)和[原映射](https://github.com/slyfeness/ledgercredit-private-review/tree/7ee9054f8b9c1431a6533e910f720249eaabb7c0/experiments/m3-pilot-05-20261213/MAPPED_OUTPUTS/)保留在基线固定提交。
- [指令](RUN_CODEX.md) · [实际系统提示词](PROMPT_M3.md) · [差异](PROMPT_DIFF.md) · [输入](INPUTS/) · [输入核验](INPUT_AUDIT.md) · [配置](CONFIG.json) · [请求摘要](REQUEST_SEAL.json)
- 完整系统消息逐字节取自本次指令分隔行之间，包含空行。输出两张表的表头与基线一致。新系统消息 SHA-256 为 7b35715a4dc568e20badde0ddd7909b896e6fd3953286fb590efded9a6b2ea22。9 条 user 消息、固定请求字段、对应副本、位置索引与映射代码已核验。每条 max_tokens 按 98304 减实际模板输入长度重算。
- Qwen3.8-27B，vLLM 0.19.1，双 TP2，无 MTP，每副本并发 3，前缀缓存开启，按搜索步数降序排队。温度 0.6，top_p 0.95，无请求 seed，思考开启，预算 8192。沿用原缓存盐和结束串。
- [完整请求与响应](RAW/) · [原始正文](OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [逐条成本](COST.json) · [结构核对](STRUCTURE.json)

## 运行与预算

UTC 起止时间为 2026-12-13T15:42:10.428+00:00 至 2026-12-13T15:49:02.774+00:00。启动至服务可用用时 124.26 秒，在线准备另用 0.47 秒。两项均未计入正式请求墙钟。

|输入 Token|思考 Token|正文 Token|总生成 Token|估计触及思考预算|结束标记异常|
|---:|---:|---:|---:|---:|---:|
|32362|66932|11396|78337|6/9|0|

输入与总生成取服务 usage。思考和正文独立重分词，控制标记与分词边界会使二者之和与总生成不同。按上一轮口径，考虑模板起始换行，首个思考结束标记偏移为 8191 或 8192 计触边。触边与输出截断分别统计。

## 解析及定位

两张表头齐全 9/9。未解析表行 0 行，表外非标题行 0 行。事件表 63 行中有 2 行无法唯一定位，状态表 41 行中有 10 行无法唯一定位。

直接调用基线 [mapping.py](mapping.py) 的 tables 函数，沿用 [LOCATIONS.json](LOCATIONS.json)。行为位置和历史来源分开存放。无法唯一定位的记录保留原始位置、行号、候选和原因，unit 置空。表中两项定位列为无法唯一定位行数 / 表行数。只做工程核验，不判定语义正误。

|轨迹|副本|输入|思考|正文|总生成|秒|触边|终止原因|事件定位|状态定位|未解析|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
|[new20c_01](OUTPUTS/new20c_01.md)|1|2727|8191|994|9187|198.78|1|stop|0/6|0/3|0|
|[new20c_02](OUTPUTS/new20c_02.md)|0|2496|3481|825|4308|92.46|0|stop|0/5|0/6|0|
|[new20c_05](OUTPUTS/new20c_05.md)|0|2738|7246|848|8096|181.54|0|stop|0/7|0/6|0|
|[new20c_06](OUTPUTS/new20c_06.md)|0|4469|8191|1153|9346|209.66|1|stop|0/4|4/5|0|
|[new20c_09](OUTPUTS/new20c_09.md)|1|3445|8189|1747|9940|224.10|1|stop|0/10|0/6|0|
|[new20c_13](OUTPUTS/new20c_13.md)|0|4319|8191|1901|10094|225.93|1|stop|1/9|5/8|0|
|[new20c_15](OUTPUTS/new20c_15.md)|1|2780|7059|504|7557|163.72|0|stop|0/3|1/1|0|
|[new20c_18](OUTPUTS/new20c_18.md)|1|4562|8191|2136|10329|233.04|1|stop|1/11|0/4|0|
|[new20c_19](OUTPUTS/new20c_19.md)|1|4826|8193|1288|9480|213.50|1|stop|0/8|0/2|0|

## 异常索引

|文件行号|表|原始位置|原因|
|---|---|---|---|
|[new20c_06 L12](MAPPED_OUTPUTS/new20c_06.json)|states|S1 第3、4列|multiple_units|
|[new20c_06 L13](MAPPED_OUTPUTS/new20c_06.json)|states|S8 第3、4列|multiple_units|
|[new20c_06 L14](MAPPED_OUTPUTS/new20c_06.json)|states|S5 第3、4列|multiple_units|
|[new20c_06 L16](MAPPED_OUTPUTS/new20c_06.json)|states|S16 第3、4列|multiple_units|
|[new20c_13 L15](MAPPED_OUTPUTS/new20c_13.json)|events|S19 第4列|no_following_generation|
|[new20c_13 L21](MAPPED_OUTPUTS/new20c_13.json)|states|S1 第3列、S1 第4列|multiple_units|
|[new20c_13 L22](MAPPED_OUTPUTS/new20c_13.json)|states|S15 第3列、S15 第4列|multiple_units|
|[new20c_13 L23](MAPPED_OUTPUTS/new20c_13.json)|states|S15 第3列、S15 第4列|multiple_units|
|[new20c_13 L26](MAPPED_OUTPUTS/new20c_13.json)|states|S19 第3列、S19 第4列|no_following_generation|
|[new20c_13 L27](MAPPED_OUTPUTS/new20c_13.json)|states|S17 第3列、S17 第4列|multiple_units|
|[new20c_15 L15](MAPPED_OUTPUTS/new20c_15.json)|states|无|no_explicit_unit|
|[new20c_18 L14](MAPPED_OUTPUTS/new20c_18.json)|events|S1 第3列出现机会；S3–S18 未合理处理；S18/F 未核验即断言|multiple_units, stage_without_column|

## 资源

本次服务步骤 214928.585 已结束。四张卡显存回到 4, 4, 4, 4 MiB。常驻作业保留。[停服核验](GPU_IDLE.json) · [文件清单](SHA256SUMS)
