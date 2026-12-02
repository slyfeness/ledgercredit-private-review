# REF20 运行回执

候选发现的质量由 Claude 计分和判断；程序记录只说明流程，不代表找得对不对。

33 项方案、方案副本及 20 条输入哈希均通过。离线测试输出 `ALL TESTS PASSED`。开、关思考请求自检均通过。

| 思考模式 | 调用 | 首次有效 | 修复后有效 | 重试 | 截断 | 最终失败 | 墙钟秒 | 输出 token | 其中思考 token | 最长单次秒 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| nothink | 40 | 35/40 (87.5%) | 0 | 6 | 0 | 0 | 777.71 | 18712 | 0 | 53.10 |
| think | 40 | 40/40 (100.0%) | 0 | 0 | 0 | 0 | 924.39 | 542061 | 507151 | 675.15 |

两种模式共同排队。各模式墙钟按同模式首个发出至末个返回计算，两段时间重叠。思考 token 缺服务端分项时用同模型分词器估算。

- nothink 重试原因及次数 `{"json:JSONDecodeError_after_repair": 6}`。
- nothink 最终失败及原因 `[]`。
- think 重试原因及次数 `{}`。
- think 最终失败及原因 `[]`。

| 请求编号 | 候选条数 | log 条数 |
| --- | ---: | ---: |
| new20c_01__read__nothink | 1 | 0 |
| new20c_01__read__think | 4 | 0 |
| new20c_01__scan__nothink | 2 | 0 |
| new20c_01__scan__think | 6 | 0 |
| new20c_02__read__nothink | 0 | 0 |
| new20c_02__read__think | 0 | 0 |
| new20c_02__scan__nothink | 0 | 0 |
| new20c_02__scan__think | 0 | 0 |
| new20c_03__read__nothink | 5 | 0 |
| new20c_03__read__think | 4 | 0 |
| new20c_03__scan__nothink | 1 | 0 |
| new20c_03__scan__think | 8 | 0 |
| new20c_04__read__nothink | 0 | 0 |
| new20c_04__read__think | 3 | 0 |
| new20c_04__scan__nothink | 2 | 0 |
| new20c_04__scan__think | 5 | 0 |
| new20c_05__read__nothink | 0 | 0 |
| new20c_05__read__think | 1 | 0 |
| new20c_05__scan__nothink | 1 | 0 |
| new20c_05__scan__think | 4 | 0 |
| new20c_06__read__nothink | 5 | 0 |
| new20c_06__read__think | 15 | 0 |
| new20c_06__scan__nothink | 7 | 0 |
| new20c_06__scan__think | 15 | 0 |
| new20c_07__read__nothink | 0 | 0 |
| new20c_07__read__think | 2 | 0 |
| new20c_07__scan__nothink | 2 | 0 |
| new20c_07__scan__think | 5 | 0 |
| new20c_08__read__nothink | 4 | 0 |
| new20c_08__read__think | 9 | 0 |
| new20c_08__scan__nothink | 1 | 0 |
| new20c_08__scan__think | 14 | 0 |
| new20c_09__read__nothink | 6 | 0 |
| new20c_09__read__think | 9 | 0 |
| new20c_09__scan__nothink | 4 | 0 |
| new20c_09__scan__think | 14 | 0 |
| new20c_10__read__nothink | 2 | 0 |
| new20c_10__read__think | 6 | 0 |
| new20c_10__scan__nothink | 10 | 0 |
| new20c_10__scan__think | 7 | 0 |
| new20c_11__read__nothink | 0 | 0 |
| new20c_11__read__think | 0 | 0 |
| new20c_11__scan__nothink | 0 | 0 |
| new20c_11__scan__think | 0 | 0 |
| new20c_12__read__nothink | 0 | 0 |
| new20c_12__read__think | 0 | 0 |
| new20c_12__scan__nothink | 0 | 0 |
| new20c_12__scan__think | 0 | 0 |
| new20c_13__read__nothink | 3 | 0 |
| new20c_13__read__think | 9 | 0 |
| new20c_13__scan__nothink | 4 | 0 |
| new20c_13__scan__think | 17 | 0 |
| new20c_14__read__nothink | 2 | 0 |
| new20c_14__read__think | 2 | 0 |
| new20c_14__scan__nothink | 1 | 0 |
| new20c_14__scan__think | 4 | 0 |
| new20c_15__read__nothink | 1 | 0 |
| new20c_15__read__think | 4 | 0 |
| new20c_15__scan__nothink | 2 | 0 |
| new20c_15__scan__think | 4 | 0 |
| new20c_16__read__nothink | 5 | 0 |
| new20c_16__read__think | 20 | 0 |
| new20c_16__scan__nothink | 8 | 0 |
| new20c_16__scan__think | 16 | 0 |
| new20c_17__read__nothink | 0 | 0 |
| new20c_17__read__think | 3 | 0 |
| new20c_17__scan__nothink | 0 | 1 |
| new20c_17__scan__think | 5 | 0 |
| new20c_18__read__nothink | 5 | 0 |
| new20c_18__read__think | 9 | 0 |
| new20c_18__scan__nothink | 6 | 0 |
| new20c_18__scan__think | 13 | 0 |
| new20c_19__read__nothink | 4 | 0 |
| new20c_19__read__think | 11 | 0 |
| new20c_19__scan__nothink | 9 | 0 |
| new20c_19__scan__think | 24 | 0 |
| new20c_20__read__nothink | 3 | 0 |
| new20c_20__read__think | 3 | 0 |
| new20c_20__scan__nothink | 3 | 0 |
| new20c_20__scan__think | 4 | 0 |

服务步骤 `207439.9` 已停止，四卡读数为 0、0、0、0 MiB，与加载前一致。保留作业 207439。
