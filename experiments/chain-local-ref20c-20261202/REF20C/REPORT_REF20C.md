# REF20C 运行回执

判别质量由 Claude 计分和判断；程序记录只说明流程，不代表判得对不对。

41 项方案、方案副本及 20 条输入哈希均通过。离线测试输出 `ALL TESTS PASSED`。开思考自检通过。
原样参考链 20 条均与 REF20 逐字节一致。

第一步 40 次，合并后 247 个候选，第二步 66 次。两批墙钟分别为 1311.32 秒和 3574.38 秒。两步最长输入分别为 60,683 和 60,926 token。

| 组别 | 调用 | 首次有效 | 修复后有效 | 重试 | 截断 | 最终失败 | 墙钟秒 | 输入 token | 输出 token | 其中思考 token | 最长单次秒 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s1-raw | 20 | 19/20 (95.0%) | 0 | 1 | 0 | 0 | 1270.20 | 593152 | 367251 | 328200 | 1270.19 |
| s1-chain | 20 | 20/20 (100.0%) | 0 | 0 | 0 | 0 | 1311.30 | 100679 | 311765 | 274255 | 1296.78 |
| s2-raw | 33 | 24/33 (72.7%) | 0 | 13 | 0 | 0 | 3445.24 | 1631850 | 931893 | 858839 | 3445.23 |
| s2-chain | 33 | 23/33 (69.7%) | 0 | 13 | 0 | 0 | 2491.63 | 297290 | 931392 | 862677 | 2076.97 |

同阶段两组共同排队，每组墙钟从该组首个请求发出计到最后一个返回。思考 token 缺服务端分项时用同模型分词器估算。

- s1-raw 重试原因及次数 `{"json:JSONDecodeError_after_repair": 1}`。
- s1-raw 最终失败及原因 `[]`。
- s1-chain 重试原因及次数 `{}`。
- s1-chain 最终失败及原因 `[]`。
- s2-raw 重试原因及次数 `{"json:JSONDecodeError_after_repair": 13}`。
- s2-raw 最终失败及原因 `[]`。
- s2-chain 重试原因及次数 `{"json:JSONDecodeError_after_repair": 12, "json:no_object": 1}`。
- s2-chain 最终失败及原因 `[]`。

## 第一步候选与日志条数

| 请求编号 | 候选条数 | log 条数 |
| --- | --- | --- |
| new20c_01__s1-chain | 5 | 0 |
| new20c_01__s1-raw | 8 | 0 |
| new20c_02__s1-chain | 0 | 0 |
| new20c_02__s1-raw | 0 | 0 |
| new20c_03__s1-chain | 9 | 0 |
| new20c_03__s1-raw | 14 | 0 |
| new20c_04__s1-chain | 4 | 0 |
| new20c_04__s1-raw | 9 | 0 |
| new20c_05__s1-chain | 3 | 0 |
| new20c_05__s1-raw | 2 | 0 |
| new20c_06__s1-chain | 18 | 0 |
| new20c_06__s1-raw | 14 | 0 |
| new20c_07__s1-chain | 4 | 0 |
| new20c_07__s1-raw | 8 | 0 |
| new20c_08__s1-chain | 12 | 0 |
| new20c_08__s1-raw | 14 | 0 |
| new20c_09__s1-chain | 16 | 0 |
| new20c_09__s1-raw | 17 | 0 |
| new20c_10__s1-chain | 9 | 0 |
| new20c_10__s1-raw | 7 | 0 |
| new20c_11__s1-chain | 0 | 0 |
| new20c_11__s1-raw | 1 | 0 |
| new20c_12__s1-chain | 0 | 0 |
| new20c_12__s1-raw | 0 | 0 |
| new20c_13__s1-chain | 23 | 0 |
| new20c_13__s1-raw | 32 | 0 |
| new20c_14__s1-chain | 4 | 0 |
| new20c_14__s1-raw | 4 | 0 |
| new20c_15__s1-chain | 4 | 0 |
| new20c_15__s1-raw | 4 | 0 |
| new20c_16__s1-chain | 31 | 0 |
| new20c_16__s1-raw | 9 | 0 |
| new20c_17__s1-chain | 3 | 0 |
| new20c_17__s1-raw | 6 | 0 |
| new20c_18__s1-chain | 25 | 0 |
| new20c_18__s1-raw | 33 | 0 |
| new20c_19__s1-chain | 29 | 0 |
| new20c_19__s1-raw | 33 | 0 |
| new20c_20__s1-chain | 4 | 0 |
| new20c_20__s1-raw | 7 | 0 |

## 合并后候选条数

| 轨迹 | 候选条数 |
| --- | --- |
| new20c_01 | 6 |
| new20c_02 | 0 |
| new20c_03 | 9 |
| new20c_04 | 5 |
| new20c_05 | 2 |
| new20c_06 | 22 |
| new20c_07 | 7 |
| new20c_08 | 17 |
| new20c_09 | 19 |
| new20c_10 | 10 |
| new20c_11 | 1 |
| new20c_12 | 0 |
| new20c_13 | 32 |
| new20c_14 | 4 |
| new20c_15 | 3 |
| new20c_16 | 30 |
| new20c_17 | 5 |
| new20c_18 | 32 |
| new20c_19 | 38 |
| new20c_20 | 5 |

## 第二步事件与日志条数

| 轨迹与组 | 事件条数 | log 条数 |
| --- | --- | --- |
| new20c_01__s2-chain | 8 | 0 |
| new20c_01__s2-raw | 8 | 0 |
| new20c_03__s2-chain | 9 | 0 |
| new20c_03__s2-raw | 9 | 0 |
| new20c_04__s2-chain | 6 | 0 |
| new20c_04__s2-raw | 6 | 0 |
| new20c_05__s2-chain | 2 | 0 |
| new20c_05__s2-raw | 2 | 0 |
| new20c_06__s2-chain | 23 | 0 |
| new20c_06__s2-raw | 25 | 0 |
| new20c_07__s2-chain | 7 | 0 |
| new20c_07__s2-raw | 7 | 0 |
| new20c_08__s2-chain | 17 | 0 |
| new20c_08__s2-raw | 18 | 0 |
| new20c_09__s2-chain | 25 | 0 |
| new20c_09__s2-raw | 23 | 0 |
| new20c_10__s2-chain | 10 | 0 |
| new20c_10__s2-raw | 10 | 0 |
| new20c_11__s2-chain | 1 | 0 |
| new20c_11__s2-raw | 1 | 0 |
| new20c_13__s2-chain | 32 | 0 |
| new20c_13__s2-raw | 33 | 0 |
| new20c_14__s2-chain | 4 | 0 |
| new20c_14__s2-raw | 4 | 0 |
| new20c_15__s2-chain | 3 | 0 |
| new20c_15__s2-raw | 3 | 0 |
| new20c_16__s2-chain | 32 | 0 |
| new20c_16__s2-raw | 32 | 0 |
| new20c_17__s2-chain | 6 | 0 |
| new20c_17__s2-raw | 7 | 0 |
| new20c_18__s2-chain | 32 | 0 |
| new20c_18__s2-raw | 33 | 0 |
| new20c_19__s2-chain | 41 | 0 |
| new20c_19__s2-raw | 40 | 0 |
| new20c_20__s2-chain | 5 | 0 |
| new20c_20__s2-raw | 5 | 0 |

服务步骤 `207439.15` 已停止。四卡读数 0、0、0、0 MiB，与加载前一致。保留作业 207439。
