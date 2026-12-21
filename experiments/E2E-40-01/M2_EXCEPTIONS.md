## 工程异常 · M2 文档号和思考标记

按冻结后处理，10 条轨迹中有 526 条证据的文档号没有逐字出现在该 Stage 的文档列表。下列检查只对照编号，不推断文档内容，不回填。按 stage_chain.doc_key 去掉命名空间和 @ 后缀后，在本行对应一个编号的有 477 条，对应多个的有 10 条，文档号为空 10 条，其他不匹配 29 条。逐条见 [文档编号原值和候选清单](COST/M2_EXCEPTIONS.json)。

| 题目 | 不匹配条数 |
| --- | --- |
| [BCPNEW20_03](READ/BCPNEW20_03.md) | 6 |
| [BCPNEW20_04](READ/BCPNEW20_04.md) | 10 |
| [BCPNEW20_07](READ/BCPNEW20_07.md) | 22 |
| [BCPNEW20_11](READ/BCPNEW20_11.md) | 217 |
| [BCPNEW20_13](READ/BCPNEW20_13.md) | 20 |
| [BCPNEW20_14](READ/BCPNEW20_14.md) | 23 |
| [BCPNEW20_15](READ/BCPNEW20_15.md) | 96 |
| [BCPNEW20_18](READ/BCPNEW20_18.md) | 57 |
| [BCPNEW20_19](READ/BCPNEW20_19.md) | 13 |
| [BCPNEW20_20](READ/BCPNEW20_20.md) | 62 |

以下请求满足冻结有效请求条件，同时触发思考标记检查。正文按服务返回保存，未改动或重发。

| 请求 | 结束标记下标（从0计） | 正文含标签 | 停止原因 |
| --- | --- | --- | --- |
| new20c_03/S02_c4 | [1023, 13569] | True | stop |
| new20c_19/S18_c4 | [1023, 3780] | True | stop |
