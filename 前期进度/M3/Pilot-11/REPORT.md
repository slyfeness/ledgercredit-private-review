# M3-Pilot-11 运行记录

收回 20/20 份独立响应。按编号匹配到 173/173 个真实搜索 Stage，前五项均有内容的段落共 173 个。终局核验标题唯一、居末且正文非空的有 20/20 条。以下只检查结构和位置。

## 执行与输入

基准为 [Pilot-10](https://github.com/slyfeness/ledgercredit-private-review/tree/2521805a1330ac34152704bf01dec411a9f6ff0a/experiments/m3-pilot-10-20261213/)。原四列和需求清单直接复用。35 项生成前离线测试及 20 条离线组装检查先通过，再启动推理。每条只请求一次，不投票、不重试。提交的 20 条用户消息、路由、缓存盐及采样字段与基准逐项相同。新系统消息 SHA-256 为 `65de259ed4f3b200daa763a1e81ad683f722f00cc8d88cf1d6b87fecf36390c0`。请求封存哈希、落盘恢复、原始正文、Token 数、返回 ID 唯一性已核对。模型原始响应见 [RAW](RAW/)，正文见 [OUTPUTS](OUTPUTS/)。

本轮保持 Pilot-10 服务与调度。Qwen3.8-27B，vLLM 0.19.1，双 TP2，每副本并发 3，MTP 关，开思考，不传思考预算和 seed。温度 0.6，top_p 0.95，输出上限按 98304 减实际输入。启动到就绪 124.29 秒。正式请求自 2026-12-13T18:56:58.702+00:00 至 2026-12-13T19:20:45.300+00:00，墙钟 1426.60 秒，232.67 生成 token/s。仅释放本轮作业步 214928.666 的服务，停服后四卡读数 [4, 4, 4, 4] MiB。

|指标|结果|
|---|---:|
|输入 / 思考 / 正文 / 总生成 Token|94143 / 266612 / 65264 / 331927|
|自主结束思考 / 标记异常|20 / 0|
|截断 / 空正文 / 上下文耗尽|0 / 0 / 0|
|Stage 总段落 / 编号顺序完整的轨迹|173 / 20|
|缺失 / 重复编号 / 越界编号|0 / 0 / 0|
|第六项非空段落 / 段落检查提示|173 / 0|
|未解析表行 / 疑似非表格记录|0 / 0|
|事件行 / 状态行 / 状态已应用 / 未应用|131 / 121 / 120 / 1|
|位置异常行 / 兼容表回读异常行|0 / 0|
|拆表及状态程序提示|34|

思考与正文分别重新分词，总生成取服务返回用量，包含边界符。逐条见 [COST.json](COST.json)。

按提示类型统计，31 行为状态未变化，2 行为一个生成单元对应多个时点，1 行为状态值矛盾。位置映射异常只计无法归属到真实单元的行，多时点由状态程序另报。提示逐行列在文末，全部保留模型原文。

[独立行号核对](ROW_AUDIT.json) 从原文直接识别六类记录，对照事件、状态与历史的原文行号。165 行记录可逐项追溯，P-ret、P-use 同时投影为事件和状态，所以两表行数不能相加当作原始记录数。终局正文中机会和终止相关字样各出现于 20/20 条，仅作字面检查。

## 逐段检查

[STAGE_ANALYSIS](STAGE_ANALYSIS/) 保留各段原文、字段行号和表行位置，可无损还原正文。第六项允许填“无”。终局检查只核对标题、位置、正文，无法由格式证明遗漏核验正确。原始表行按出现顺序拼接，重复表头和分隔符不算数据行。“无”占位单列保留。正式生成前测试的 stage.py 将部分嵌套的终局事件小标题重复计为终局，并将带说明的“无”行送入映射。只在离线解析层用 final_stage.py 兼容这两种格式，并单独保存以机会 ID 开头的辅助核验表，不将机会编号推断为 O。离线核对与补测合计 39 项通过。字段 1 明写“无”且第 2 至 6 列为空或占位时仅保留原行和说明，不构造信用事件。共 11 行，其中 10 行带说明。辅助机会表共 3 行（含标题、分隔符）。嵌套事件表的正式数据行照常提取。由原版 split.py 与 mapping.py 处理状态与真实位置。转换日志中 original_line 指向原始正文，line 指向合并表。无程序推断或标签补写。

|轨迹|应有|实有|五项齐|第六项|缺 / 重 / 越界|未解析原行|终局|
|---|---:|---:|---:|---:|---|---|---:|
|[new20c_01](STAGE_ANALYSIS/new20c_01.json)|2|2|2|2|[] / [] / []|[]|1|
|[new20c_02](STAGE_ANALYSIS/new20c_02.json)|1|1|1|1|[] / [] / []|[]|1|
|[new20c_03](STAGE_ANALYSIS/new20c_03.json)|5|5|5|5|[] / [] / []|[]|1|
|[new20c_04](STAGE_ANALYSIS/new20c_04.json)|1|1|1|1|[] / [] / []|[]|1|
|[new20c_05](STAGE_ANALYSIS/new20c_05.json)|4|4|4|4|[] / [] / []|[]|1|
|[new20c_06](STAGE_ANALYSIS/new20c_06.json)|20|20|20|20|[] / [] / []|[]|1|
|[new20c_07](STAGE_ANALYSIS/new20c_07.json)|6|6|6|6|[] / [] / []|[]|1|
|[new20c_08](STAGE_ANALYSIS/new20c_08.json)|18|18|18|18|[] / [] / []|[]|1|
|[new20c_09](STAGE_ANALYSIS/new20c_09.json)|8|8|8|8|[] / [] / []|[]|1|
|[new20c_10](STAGE_ANALYSIS/new20c_10.json)|16|16|16|16|[] / [] / []|[]|1|
|[new20c_11](STAGE_ANALYSIS/new20c_11.json)|3|3|3|3|[] / [] / []|[]|1|
|[new20c_12](STAGE_ANALYSIS/new20c_12.json)|1|1|1|1|[] / [] / []|[]|1|
|[new20c_13](STAGE_ANALYSIS/new20c_13.json)|19|19|19|19|[] / [] / []|[]|1|
|[new20c_14](STAGE_ANALYSIS/new20c_14.json)|4|4|4|4|[] / [] / []|[]|1|
|[new20c_15](STAGE_ANALYSIS/new20c_15.json)|1|1|1|1|[] / [] / []|[]|1|
|[new20c_16](STAGE_ANALYSIS/new20c_16.json)|19|19|19|19|[] / [] / []|[]|1|
|[new20c_17](STAGE_ANALYSIS/new20c_17.json)|3|3|3|3|[] / [] / []|[]|1|
|[new20c_18](STAGE_ANALYSIS/new20c_18.json)|18|18|18|18|[] / [] / []|[]|1|
|[new20c_19](STAGE_ANALYSIS/new20c_19.json)|18|18|18|18|[] / [] / []|[]|1|
|[new20c_20](STAGE_ANALYSIS/new20c_20.json)|6|6|6|6|[] / [] / []|[]|1|

## 运行明细

|轨迹|步|副本|输入|思考|正文|生成|秒|终止|事件|状态|位置异常|提示|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
|[new20c_01](OUTPUTS/new20c_01.md)|2|1|3956|15008|1940|16953|383.12|stop|6|9|0|4|
|[new20c_02](OUTPUTS/new20c_02.md)|1|0|3725|2931|959|3892|87.10|stop|5|5|0|0|
|[new20c_03](OUTPUTS/new20c_03.md)|5|0|4802|8227|2981|11211|254.82|stop|5|7|0|4|
|[new20c_04](OUTPUTS/new20c_04.md)|1|0|3796|10053|899|10953|233.25|stop|3|5|0|3|
|[new20c_05](OUTPUTS/new20c_05.md)|4|0|3967|10565|1970|12536|285.03|stop|7|9|0|3|
|[new20c_06](OUTPUTS/new20c_06.md)|20|0|5698|19508|4995|24505|565.09|stop|2|0|0|2|
|[new20c_07](OUTPUTS/new20c_07.md)|6|0|4761|16711|3764|20477|467.40|stop|12|12|0|2|
|[new20c_08](OUTPUTS/new20c_08.md)|18|0|5466|17179|5372|22554|519.58|stop|6|8|0|4|
|[new20c_09](OUTPUTS/new20c_09.md)|8|1|4674|21308|3595|24905|563.96|stop|10|6|0|0|
|[new20c_10](OUTPUTS/new20c_10.md)|16|0|5735|19999|5635|25639|586.51|stop|12|10|0|0|
|[new20c_11](OUTPUTS/new20c_11.md)|3|0|3906|8626|1679|10311|231.41|stop|6|6|0|0|
|[new20c_12](OUTPUTS/new20c_12.md)|1|1|3779|7119|1398|8520|192.20|stop|6|9|0|3|
|[new20c_13](OUTPUTS/new20c_13.md)|19|0|5548|23333|6151|29485|679.41|stop|10|14|0|6|
|[new20c_14](OUTPUTS/new20c_14.md)|4|1|4008|6126|1767|7897|177.15|stop|3|3|0|1|
|[new20c_15](OUTPUTS/new20c_15.md)|1|1|4009|6071|1136|7207|159.75|stop|2|0|0|0|
|[new20c_16](OUTPUTS/new20c_16.md)|19|1|5851|19533|5942|25481|587.12|stop|6|3|0|1|
|[new20c_17](OUTPUTS/new20c_17.md)|3|1|3985|9837|1476|11315|255.93|stop|5|4|0|0|
|[new20c_18](OUTPUTS/new20c_18.md)|18|1|5791|16874|5357|22233|512.25|stop|8|0|0|0|
|[new20c_19](OUTPUTS/new20c_19.md)|18|1|6055|16754|5698|22450|517.83|stop|8|5|0|1|
|[new20c_20](OUTPUTS/new20c_20.md)|6|1|4631|10850|2550|13403|302.55|stop|9|6|0|0|

## 解析及状态提示

|轨迹|原文行|提示|关联的合并表行|
|---|---:|---|---|
|[new20c_01](CONVERSION_LOGS/new20c_01.json)|26|unchanged_state|—|
|[new20c_01](CONVERSION_LOGS/new20c_01.json)|27|unchanged_state|—|
|[new20c_01](CONVERSION_LOGS/new20c_01.json)|54|unchanged_state|—|
|[new20c_01](CONVERSION_LOGS/new20c_01.json)|55|unchanged_state|—|
|[new20c_03](CONVERSION_LOGS/new20c_03.json)|26|unchanged_state|—|
|[new20c_03](CONVERSION_LOGS/new20c_03.json)|94|unchanged_state|—|
|[new20c_03](CONVERSION_LOGS/new20c_03.json)|95|unchanged_state|—|
|[new20c_03](CONVERSION_LOGS/new20c_03.json)|119|unchanged_state|—|
|[new20c_04](CONVERSION_LOGS/new20c_04.json)|27|unchanged_state|—|
|[new20c_04](CONVERSION_LOGS/new20c_04.json)|28|unchanged_state|—|
|[new20c_04](CONVERSION_LOGS/new20c_04.json)|29|unchanged_state|—|
|[new20c_05](CONVERSION_LOGS/new20c_05.json)|52|unchanged_state|—|
|[new20c_05](CONVERSION_LOGS/new20c_05.json)|53|unchanged_state|—|
|[new20c_05](CONVERSION_LOGS/new20c_05.json)|54|unchanged_state|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|419|multiple_moments|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|443|multiple_moments|—|
|[new20c_07](CONVERSION_LOGS/new20c_07.json)|24|inconsistent_state|—|
|[new20c_07](CONVERSION_LOGS/new20c_07.json)|73|unchanged_state|—|
|[new20c_08](CONVERSION_LOGS/new20c_08.json)|47|unchanged_state|—|
|[new20c_08](CONVERSION_LOGS/new20c_08.json)|229|unchanged_state|—|
|[new20c_08](CONVERSION_LOGS/new20c_08.json)|228|unchanged_state|—|
|[new20c_08](CONVERSION_LOGS/new20c_08.json)|278|unchanged_state|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|30|unchanged_state|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|31|unchanged_state|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|32|unchanged_state|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|24|unchanged_state|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|318|unchanged_state|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|319|unchanged_state|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|320|unchanged_state|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|346|unchanged_state|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|347|unchanged_state|—|
|[new20c_14](CONVERSION_LOGS/new20c_14.json)|26|unchanged_state|—|
|[new20c_16](CONVERSION_LOGS/new20c_16.json)|26|unchanged_state|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|152|unchanged_state|—|

阶段编号、字段、终局与疑似未解析行见 [STAGE_CHECK.json](STAGE_CHECK.json)。逐条拆表见 [CONVERSION_LOGS](CONVERSION_LOGS/)。
