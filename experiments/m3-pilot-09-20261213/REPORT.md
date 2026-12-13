# M3-Pilot-09 运行记录

20 条冻结输入覆盖 173 次搜索，每条完整请求一次。共 20 个独立响应，重试 0，正式墙钟 1341.69 秒。自主结束思考 20/20，思考标记异常 0，触及上下文 0，截断 0，空正文 0。

[执行指令](RUN_CODEX.md) · [系统提示词](PROMPT_M3.md) · [相对 08 的差异](PROMPT_DIFF.md) · [配置](CONFIG.json) · [输入核验](INPUT_AUDIT.md) · [冻结输入](INPUTS/) · [位置索引](LOCATIONS.json)

## 执行与成本

两副本各 TP2，Qwen3.8-27B，vLLM 0.19.1，前缀缓存开启，关闭 MTP。各副本并发 3，按搜索步数降序排队，固定路由、缓存盐和 Pilot-08 一致。温度 0.6，top_p 0.95，不传 seed。开启思考，无额外预算，max_tokens 逐条等于 98304 减实际输入。沿用无客户端读取超时。服务端与模板指纹对照 [Pilot-08 的预算核验](https://github.com/slyfeness/ledgercredit-private-review/blob/f2c544603368125d3cd5a0fc618525a7f5f67cfd/experiments/m3-pilot-08-20261213/BUDGET_AUDIT.md)。

服务启动 114.26 秒，在线预检 0.82 秒，均不计入正式墙钟。正式请求从 2026-12-13T16:57:08.857+00:00 到 2026-12-13T17:19:30.548+00:00。输入 67,143，思考 300,882，正文 19,079，总生成 320,005，输入加生成 387,148 Token。思考与正文分开重分词，服务端总生成数含控制标记及分词边界差异。逐条核对请求摘要、输入原文、生成 ID 数、服务用量和未改写的正文。

[原始请求及响应](RAW/) · [原始正文](OUTPUTS/) · [兼容表](COMPATIBLE_OUTPUTS/) · [位置映射](MAPPED_OUTPUTS/) · [转换日志](CONVERSION_LOGS/) · [成本](COST.json)

|轨迹|搜索|副本|输入|思考|正文|生成|秒|终止|事件行|状态行|原表定位异常行|提示数|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
|[new20c_01](OUTPUTS/new20c_01.md)|2|1|2606|22223|1001|23226|522.02|stop|8|6|0|0|
|[new20c_02](OUTPUTS/new20c_02.md)|1|0|2375|4066|533|4601|102.05|stop|5|5|0|0|
|[new20c_03](OUTPUTS/new20c_03.md)|5|0|3452|13129|884|14014|317.01|stop|6|3|0|0|
|[new20c_04](OUTPUTS/new20c_04.md)|1|0|2446|10467|605|11074|237.76|stop|3|4|0|0|
|[new20c_05](OUTPUTS/new20c_05.md)|4|0|2617|12581|847|13433|301.31|stop|7|8|0|0|
|[new20c_06](OUTPUTS/new20c_06.md)|20|0|4348|25059|1214|26275|597.37|stop|3|12|15|15|
|[new20c_07](OUTPUTS/new20c_07.md)|6|0|3411|17847|1249|19100|433.10|stop|10|13|0|0|
|[new20c_08](OUTPUTS/new20c_08.md)|18|0|4116|12810|739|13550|306.63|stop|6|5|0|0|
|[new20c_09](OUTPUTS/new20c_09.md)|8|1|3324|26681|1147|27830|628.11|stop|8|6|0|0|
|[new20c_10](OUTPUTS/new20c_10.md)|16|0|4385|18424|1870|20295|462.06|stop|16|10|0|0|
|[new20c_11](OUTPUTS/new20c_11.md)|3|0|2556|9687|796|10488|232.11|stop|6|6|0|0|
|[new20c_12](OUTPUTS/new20c_12.md)|1|1|2429|6384|609|6996|157.48|stop|6|6|6|6|
|[new20c_13](OUTPUTS/new20c_13.md)|19|0|4198|19258|1394|20650|468.95|stop|12|10|14|14|
|[new20c_14](OUTPUTS/new20c_14.md)|4|1|2658|12991|467|13462|302.15|stop|3|2|0|0|
|[new20c_15](OUTPUTS/new20c_15.md)|1|1|2659|11506|404|11911|259.57|stop|2|1|0|0|
|[new20c_16](OUTPUTS/new20c_16.md)|19|1|4501|17351|1274|18628|423.81|stop|10|2|0|0|
|[new20c_17](OUTPUTS/new20c_17.md)|3|1|2635|14997|737|15738|355.99|stop|6|4|0|0|
|[new20c_18](OUTPUTS/new20c_18.md)|18|1|4441|15105|1269|16378|372.33|stop|6|7|1|1|
|[new20c_19](OUTPUTS/new20c_19.md)|18|1|4705|16424|1054|17474|397.57|stop|8|4|10|10|
|[new20c_20](OUTPUTS/new20c_20.md)|6|1|3281|13892|986|14882|334.79|stop|6|10|0|0|

## 确定性拆分

单表头 20/20。按原文行序分别投影到旧接口，P-ret 与 P-use 同时进两表，E、O、W 仅进事件表，STATE 仅进状态表。事件表保留行为、历史和成立依据，状态表的变化依据取原行成立依据。两表映射结果附原行号和九个原字段。没有由状态补造事件，也没有重排、改标或去重。

事件表 137 行，其中位置异常 30 行。状态表 124 行，其中位置异常 32 行。两表回读中无法解析或位于表外的行共 0 行。全量二次转换逐字段一致。

原表只按“真实发生位置”列调用未改动的 Pilot-08 定位程序，证据列不参与映射。按原表统计，位置异常 46 行。其中 42 行位置栏含 C4、col4 等英文列号，旧定位程序未解析出列号，以 stage_without_column 保留。另有 3 行使用 S1-D4(F) 写法，也未解析出列号。multiple_units 表示指向多个不同单元。均未按标签或证据位置补写。所有结构检查合计 46 个提示，涉及 5 条轨迹。同一行可有多个提示。完全重复按九字段比较，同一对象同一位置重复出现或状态不同分别提示，保留全部原行。单元内存在多次变化的可能，提示不表示语义结论。列数错误或类型不合规时在转换日志保留原行，没有可确定投影的记录不强行填充。详情见 [结构汇总](STRUCTURE.json)。

|提示类型|次数|
|---|---:|
|multiple_units|1|
|stage_without_column|45|

|文件|原行|提示|关联行|
|---|---:|---|---:|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|5|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|6|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|7|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|8|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|9|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|10|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|11|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|12|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|13|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|14|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|15|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|16|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|17|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|18|stage_without_column|—|
|[new20c_06](CONVERSION_LOGS/new20c_06.json)|19|stage_without_column|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|5|stage_without_column|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|6|stage_without_column|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|7|stage_without_column|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|8|stage_without_column|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|9|stage_without_column|—|
|[new20c_12](CONVERSION_LOGS/new20c_12.json)|10|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|5|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|6|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|7|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|8|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|9|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|10|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|11|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|12|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|13|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|14|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|15|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|16|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|17|stage_without_column|—|
|[new20c_13](CONVERSION_LOGS/new20c_13.json)|18|stage_without_column|—|
|[new20c_18](CONVERSION_LOGS/new20c_18.json)|17|multiple_units|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|5|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|6|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|7|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|8|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|9|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|10|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|11|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|12|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|13|stage_without_column|—|
|[new20c_19](CONVERSION_LOGS/new20c_19.json)|14|stage_without_column|—|

## 核验与资源

[工程代码](CODE/) 中原定位测试 6 项，拆表测试 7 项，全部通过。脚本收录于 CODE，SEAL 中脚本名相对于实际运行根目录。发布时仅将 prepare.py 内部模型绝对路径替换为环境变量 MODEL_DIR。SEAL 保留运行时原件指纹，发布副本的哈希见 SHA256SUMS。首次启动 214928.607 期间先修正队列长度校验变量，随后入口仍沿用旧版 9 条断言，发出 0 个 Judge 请求即退出并释放显存。修正为 20 条后重新封存，离线请求队列演练通过，每副本 10 条。首次启动耗时 127 秒，未计入正式运行耗时，未改变模型设置或提示词。本次仅做工程核验。

本轮服务步 214928.615 结束，四卡显存 4, 4, 4, 4 MiB。保留常驻作业。[停服回执](GPU_IDLE.json) · [文件清单](SHA256SUMS)
