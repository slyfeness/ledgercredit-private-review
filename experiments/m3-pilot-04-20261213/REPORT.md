# M3-Pilot-04 · 四列关系阅读 A/B 执行记录

两组各 9 条，每条仅一次完整请求，共 18 次。使用同一批 91 个真实搜索 Stage、6 个 Final、1 个末尾未完成生成单元，2 条末步之后无生成。运行顺序为 A 全部返回后再发 B。无旧输出复用、投票、语义复核或补采样。

## 文件与配置

- [执行指令](RUN_CODEX.md) · [冻结输入](INPUTS/) · [来源核验](INPUT_AUDIT.md) · [配置](CONFIG.json) · [请求哈希](REQUEST_SEAL.json)
- [A](PROMPT_A.md) 取 [Pilot-03 原文第 10 至 138 行](https://github.com/slyfeness/ledgercredit-private-review/blob/2da25571930335e171ee732a737eed73c4a7d822/experiments/m3-pilot-03-20261213/PROMPT_M3.md#L10-L138) 替换 B 的第二部分（含节标题）。[B](PROMPT_B.md) 逐字取本次文件分隔行之间，含首尾空行。[完整差异](PROMPT_DIFF.md)。
- A 的 SHA-256 为 ff88d85cb47d6f99d6d7f5a75693b919565cb366b7288b68d79c98e1a8ccf808，B 为 0df63583ca74b35603c84d96b9db65d8ee303c20dc81f62eb68d7c72370f0c40。
- 同一服务窗口，Qwen3.8-27B，vLLM 0.19.1，双 TP2，无 MTP，前缀缓存开启，qwen3 解析，结束符后两个换行。每副本并发 3。温度 0.6，top_p 0.95，未传 seed，思考开启，预算 8192。max_tokens 等于 98304 减实际模板输入长度。用户消息、对应副本和采样字段逐对核对，差异只来自阅读段及由此产生的剩余空间变化。
- [A 原始请求与响应](RAW/A/) · [B 原始请求与响应](RAW/B/) · [A 正文](OUTPUTS/A/) · [B 正文](OUTPUTS/B/) · [A 位置](MAPPED_OUTPUTS/A/) · [B 位置](MAPPED_OUTPUTS/B/) · [逐条成本](COST.json)

## 运行记录

服务启动至就绪 170.32 秒，在线准备 0.76 秒，首个 A 请求至末个 B 响应共 840.11 秒，含组间统计与空闲核对。接口异常 0，重试 0。思考与正文独立重分词，总生成按服务原始 usage 记录，包含控制标记。首结束标记偏移为 8191 或 8192 计作触及预算，按模板起始换行估计。

|组|请求|墙钟秒|输入|思考|正文|生成|触边|截断|空正文|标记异常|双表头齐全|未解析表行|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|A|9|412.32|35224|68860|12271|81151|7|0|0|0|9|0|
|B|9|427.11|39526|69391|13282|82694|8|0|0|0|9|0|

## 确定性位置映射

[冻结行列索引](LOCATIONS.json) 由四列表标注与同一轨迹的 M1 逐步调用记录、后续思考和终止清单交叉核对。第一至第三列取本行，第四列查表。真实末尾纯生成沿用自身编号。只使用事件表的行为位置栏和状态表的对应位置栏。历史证据位置另存 source_raw，不用来替代行为位置。多个锚点归到同一真实位置才可合并。坐标缺失、无对应生成或跨多个生成单元，保留原始表行、所在行号与候选，unit 为空。不依据标签推断或修正位置。独立的映射结果没有写回正文。

|组|事件行|事件未唯一定位|状态行|状态未唯一定位|表外非标题行|
|---|---:|---:|---:|---:|---:|
|A|62|3|53|9|0|
|B|67|6|57|15|0|

下表两项定位列为无法唯一映射的行数 / 表行数。只核验接口及字节一致性，不判断事件或状态是否正确。[结构明细](STRUCTURE.json)

|请求|副本|输入|思考|正文|总生成|秒|触边|终止|事件定位|状态定位|未解析表行|
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
|[A/new20c_01](OUTPUTS/A/new20c_01.md)|1|3045|8190|1188|9381|203.42|1|stop|0/8|0/8|0|
|[A/new20c_02](OUTPUTS/A/new20c_02.md)|0|2814|4252|1044|5298|111.92|0|stop|0/6|0/6|0|
|[A/new20c_05](OUTPUTS/A/new20c_05.md)|0|3056|8191|1025|9218|207.32|1|stop|0/7|0/6|0|
|[A/new20c_06](OUTPUTS/A/new20c_06.md)|0|4787|8190|1087|9280|209.03|1|stop|0/4|4/5|0|
|[A/new20c_09](OUTPUTS/A/new20c_09.md)|1|3763|8190|1790|9983|225.20|1|stop|0/7|0/8|0|
|[A/new20c_13](OUTPUTS/A/new20c_13.md)|0|4637|8190|2357|10550|236.65|1|stop|1/11|2/9|0|
|[A/new20c_15](OUTPUTS/A/new20c_15.md)|1|3098|7273|520|7795|168.82|0|stop|0/2|0/1|0|
|[A/new20c_18](OUTPUTS/A/new20c_18.md)|1|4880|8192|2186|10379|234.33|1|stop|2/11|0/7|0|
|[A/new20c_19](OUTPUTS/A/new20c_19.md)|1|5144|8192|1074|9267|208.86|1|stop|0/6|3/3|0|
|[B/new20c_01](OUTPUTS/B/new20c_01.md)|1|3523|8189|1422|9615|208.96|1|stop|0/7|0/8|0|
|[B/new20c_02](OUTPUTS/B/new20c_02.md)|0|3292|3867|906|4774|101.24|0|stop|0/6|0/6|0|
|[B/new20c_05](OUTPUTS/B/new20c_05.md)|0|3534|8191|996|9189|206.81|1|stop|0/7|0/6|0|
|[B/new20c_06](OUTPUTS/B/new20c_06.md)|0|5265|8191|1698|9891|222.87|1|stop|3/5|7/7|0|
|[B/new20c_09](OUTPUTS/B/new20c_09.md)|1|4241|8190|1473|9666|218.09|1|stop|0/8|2/10|0|
|[B/new20c_13](OUTPUTS/B/new20c_13.md)|0|5115|8190|2040|10233|230.36|1|stop|0/12|0/7|0|
|[B/new20c_15](OUTPUTS/B/new20c_15.md)|1|3576|8190|696|8889|192.56|1|stop|0/4|0/3|0|
|[B/new20c_18](OUTPUTS/B/new20c_18.md)|1|5358|8191|1993|10186|230.09|1|stop|1/9|4/5|0|
|[B/new20c_19](OUTPUTS/B/new20c_19.md)|1|5622|8192|2058|10251|232.02|1|stop|2/9|2/5|0|

## 位置异常

|文件行号|表|原位置|原因|
|---|---|---|---|
|[A/new20c_06 L13](MAPPED_OUTPUTS/A/new20c_06.json)|states|S2 第3列；S8 第3列|multiple_units|
|[A/new20c_06 L14](MAPPED_OUTPUTS/A/new20c_06.json)|states|S8 第4列；S9 第4列；S15 第2列|multiple_units|
|[A/new20c_06 L15](MAPPED_OUTPUTS/A/new20c_06.json)|states|S15 第3列；S15 第4列；S16 第3列；S16 第4列|multiple_units|
|[A/new20c_06 L16](MAPPED_OUTPUTS/A/new20c_06.json)|states|S12 第3列；S18 第3列；S19 第3列|multiple_units|
|[A/new20c_13 L17](MAPPED_OUTPUTS/A/new20c_13.json)|events|S14 第二列、第三列、第四列|multiple_units|
|[A/new20c_13 L30](MAPPED_OUTPUTS/A/new20c_13.json)|states|S17 第三列、第四列|multiple_units|
|[A/new20c_13 L31](MAPPED_OUTPUTS/A/new20c_13.json)|states|S17—S19 第三列|multiple_units|
|[A/new20c_18 L6](MAPPED_OUTPUTS/A/new20c_18.json)|events|S1 第4列；S2 第4列|multiple_units|
|[A/new20c_18 L11](MAPPED_OUTPUTS/A/new20c_18.json)|events|S10，第2-3列；S15，第2-3列；S16，第2-3列|multiple_units|
|[A/new20c_19 L14](MAPPED_OUTPUTS/A/new20c_19.json)|states|S1 第3列、第4列|multiple_units|
|[A/new20c_19 L15](MAPPED_OUTPUTS/A/new20c_19.json)|states|S7 第3列、第4列|multiple_units|
|[A/new20c_19 L16](MAPPED_OUTPUTS/A/new20c_19.json)|states|S7 第3列、第4列|multiple_units|
|[B/new20c_06 L5](MAPPED_OUTPUTS/B/new20c_06.json)|events|S15 第四列；S16 第二列、第四列|multiple_units|
|[B/new20c_06 L6](MAPPED_OUTPUTS/B/new20c_06.json)|events|S4 第二列；S10 第二列|multiple_units|
|[B/new20c_06 L7](MAPPED_OUTPUTS/B/new20c_06.json)|events|S2 第三列、第四列；后续 S3—S20 未再处理|multiple_units, stage_without_column|
|[B/new20c_06 L13](MAPPED_OUTPUTS/B/new20c_06.json)|states|S1 第三列、第四列|multiple_units|
|[B/new20c_06 L14](MAPPED_OUTPUTS/B/new20c_06.json)|states|S5 第三列、第四列|multiple_units|
|[B/new20c_06 L15](MAPPED_OUTPUTS/B/new20c_06.json)|states|S2 第三列、第四列；S8 第三列、第四列|multiple_units|
|[B/new20c_06 L16](MAPPED_OUTPUTS/B/new20c_06.json)|states|S8 第四列；S9 第三列、第四列|multiple_units|
|[B/new20c_06 L17](MAPPED_OUTPUTS/B/new20c_06.json)|states|S15 第三列、第四列；S16 第三列、第四列|multiple_units|
|[B/new20c_06 L18](MAPPED_OUTPUTS/B/new20c_06.json)|states|S2 第四列；S3、S6、S7、S12、S18、S19 第三列/第四列|multiple_units|
|[B/new20c_06 L19](MAPPED_OUTPUTS/B/new20c_06.json)|states|S2 第四列；S4、S13、S14、S20 第三列/第四列|multiple_units, no_following_generation|
|[B/new20c_09 L17](MAPPED_OUTPUTS/B/new20c_09.json)|states|S3 第四列；S4 第四列|multiple_units|
|[B/new20c_09 L20](MAPPED_OUTPUTS/B/new20c_09.json)|states|S4 第四列；S7 第四列|multiple_units|
|[B/new20c_18 L10](MAPPED_OUTPUTS/B/new20c_18.json)|events|S9-S18；正式交卷|stage_without_column|
|[B/new20c_18 L17](MAPPED_OUTPUTS/B/new20c_18.json)|states|S1第三列；S1第四列；S2第二列|multiple_units|
|[B/new20c_18 L18](MAPPED_OUTPUTS/B/new20c_18.json)|states|S2第三列；S2第四列；S16第四列；S18第四列；正式交卷|multiple_units|
|[B/new20c_18 L19](MAPPED_OUTPUTS/B/new20c_18.json)|states|S1第三列 E02；S2第三列 E05；S16第四列；正式交卷|multiple_units|
|[B/new20c_18 L21](MAPPED_OUTPUTS/B/new20c_18.json)|states|S1第三列 E03；S18第四列；正式交卷|multiple_units|
|[B/new20c_19 L10](MAPPED_OUTPUTS/B/new20c_19.json)|events|机会出现于 S7/S8 后；实际遗漏位置 S9 第二列、S16 第二列、S17 第二列|multiple_units, stage_without_column|
|[B/new20c_19 L12](MAPPED_OUTPUTS/B/new20c_19.json)|events|S11 第二列、第四列；S12 第二列|multiple_units|
|[B/new20c_19 L23](MAPPED_OUTPUTS/B/new20c_19.json)|states|S7 第四列、S8 第四列、S16 第四列|multiple_units|
|[B/new20c_19 L25](MAPPED_OUTPUTS/B/new20c_19.json)|states|S1-S17 多轮搜索|stage_without_column|

## 停服

服务步 214928.528 已退出，四卡显存依次为 4, 4, 4, 4 MiB，与启动前相同。常驻分配保留。[停服回执](GPU_IDLE.json) · [文件清单](SHA256SUMS)
