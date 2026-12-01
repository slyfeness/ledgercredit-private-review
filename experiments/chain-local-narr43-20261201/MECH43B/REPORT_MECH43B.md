# MECH43B 运行回执

只报告运行与格式计数，不评价判别结果，不按组或版本统计。

13 份方案文件、第一阶段清单中的 257 个文件均核对通过；复制后的方案再次校验通过。离线测试输出 ALL TESTS PASSED。

按用户本条指令使用作业 207439；封存正文中的旧作业号不改。Qwen3.8-27B 双 TP2、MTP=2、CUDA 图上限 512、上下文 98304、思考开启、temperature=0.6、top_p=0.95。

80 条匿名输入，KEY 不进入请求；两步分别整批提交并按输入长度排队，每副本并发上限 12。

## JSON

| 步骤 | 逻辑调用 | 实际尝试 | 首答有效 | 修复后有效 | 重试 | 截断 | 最终有效 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 80 | 80 | 80 | 0 | 0 | 0 | 80 |
| S2 | 80 | 80 | 80 | 0 | 0 | 0 | 80 |

### S1

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

| 最终失败调用 | 原因 |
| --- | --- |
| 无 | — |

### S2

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

| 最终失败调用 | 原因 |
| --- | --- |
| 无 | — |

第二步跳过的链编号：无

## 原文回查

| 请求窗口数 | 链数 |
| --- | --- |
| 0 | 3 |
| 2 | 6 |
| 3 | 4 |
| 4 | 2 |
| 5 | 3 |
| 6 | 5 |
| 7 | 2 |
| 8 | 9 |
| 9 | 4 |
| 10 | 12 |
| 11 | 7 |
| 12 | 8 |
| 13 | 6 |
| 14 | 4 |
| 15 | 3 |
| 16 | 2 |

| 链编号 | 请求去重项数 | 实际截取项数 | 超过16项 | 格式不对 | 无法截取 | 跳过 |
| --- | --- | --- | --- | --- | --- | --- |
| m01 | 12 | 12 | False | 0 | 0 | False |
| m02 | 8 | 8 | False | 0 | 0 | False |
| m03 | 9 | 9 | False | 0 | 0 | False |
| m04 | 10 | 10 | False | 0 | 0 | False |
| m05 | 5 | 5 | False | 0 | 0 | False |
| m06 | 0 | 0 | False | 0 | 0 | False |
| m07 | 6 | 6 | False | 0 | 0 | False |
| m08 | 2 | 2 | False | 0 | 0 | False |
| m09 | 6 | 6 | False | 0 | 0 | False |
| m10 | 11 | 11 | False | 0 | 0 | False |
| m11 | 11 | 11 | False | 0 | 0 | False |
| m12 | 4 | 4 | False | 0 | 0 | False |
| m13 | 8 | 8 | False | 0 | 0 | False |
| m14 | 10 | 10 | False | 0 | 0 | False |
| m15 | 10 | 10 | False | 0 | 0 | False |
| m16 | 10 | 10 | False | 0 | 0 | False |
| m17 | 13 | 13 | False | 0 | 0 | False |
| m18 | 16 | 16 | False | 0 | 0 | False |
| m19 | 9 | 9 | False | 0 | 0 | False |
| m20 | 2 | 2 | False | 0 | 0 | False |
| m21 | 12 | 12 | False | 0 | 0 | False |
| m22 | 8 | 8 | False | 0 | 0 | False |
| m23 | 14 | 14 | False | 0 | 0 | False |
| m24 | 8 | 8 | False | 0 | 0 | False |
| m25 | 2 | 2 | False | 0 | 0 | False |
| m26 | 2 | 2 | False | 0 | 0 | False |
| m27 | 8 | 8 | False | 0 | 0 | False |
| m28 | 6 | 6 | False | 0 | 0 | False |
| m29 | 12 | 12 | False | 0 | 0 | False |
| m30 | 7 | 7 | False | 0 | 0 | False |
| m31 | 13 | 13 | False | 0 | 0 | False |
| m32 | 10 | 10 | False | 0 | 0 | False |
| m33 | 3 | 3 | False | 0 | 0 | False |
| m34 | 2 | 2 | False | 0 | 0 | False |
| m35 | 10 | 10 | False | 0 | 0 | False |
| m36 | 15 | 15 | False | 0 | 0 | False |
| m37 | 14 | 14 | False | 0 | 0 | False |
| m38 | 16 | 16 | False | 0 | 0 | False |
| m39 | 5 | 5 | False | 0 | 0 | False |
| m40 | 8 | 8 | False | 0 | 0 | False |
| m41 | 0 | 0 | False | 0 | 0 | False |
| m42 | 10 | 10 | False | 0 | 0 | False |
| m43 | 3 | 3 | False | 0 | 0 | False |
| m44 | 10 | 10 | False | 0 | 0 | False |
| m45 | 5 | 5 | False | 0 | 0 | False |
| m46 | 2 | 2 | False | 0 | 0 | False |
| m47 | 8 | 8 | False | 0 | 0 | False |
| m48 | 14 | 14 | False | 0 | 0 | False |
| m49 | 11 | 11 | False | 0 | 0 | False |
| m50 | 13 | 13 | False | 0 | 0 | False |
| m51 | 3 | 3 | False | 0 | 0 | False |
| m52 | 10 | 10 | False | 0 | 0 | False |
| m53 | 12 | 12 | False | 0 | 0 | False |
| m54 | 13 | 13 | False | 0 | 0 | False |
| m55 | 15 | 15 | False | 0 | 0 | False |
| m56 | 3 | 3 | False | 0 | 0 | False |
| m57 | 11 | 11 | False | 0 | 0 | False |
| m58 | 9 | 9 | False | 0 | 0 | False |
| m59 | 13 | 13 | False | 0 | 0 | False |
| m60 | 12 | 12 | False | 0 | 0 | False |
| m61 | 15 | 15 | False | 0 | 0 | False |
| m62 | 4 | 4 | False | 0 | 0 | False |
| m63 | 12 | 12 | False | 0 | 0 | False |
| m64 | 0 | 0 | False | 0 | 0 | False |
| m65 | 10 | 10 | False | 0 | 0 | False |
| m66 | 12 | 12 | False | 0 | 0 | False |
| m67 | 7 | 7 | False | 0 | 0 | False |
| m68 | 13 | 13 | False | 0 | 0 | False |
| m69 | 10 | 10 | False | 0 | 0 | False |
| m70 | 9 | 9 | False | 0 | 0 | False |
| m71 | 6 | 6 | False | 0 | 0 | False |
| m72 | 6 | 6 | False | 0 | 0 | False |
| m73 | 11 | 11 | False | 0 | 0 | False |
| m74 | 14 | 14 | False | 0 | 0 | False |
| m75 | 8 | 8 | False | 0 | 0 | False |
| m76 | 12 | 12 | False | 0 | 0 | False |
| m77 | 10 | 10 | False | 0 | 0 | False |
| m78 | 8 | 8 | False | 0 | 0 | False |
| m79 | 11 | 11 | False | 0 | 0 | False |
| m80 | 11 | 11 | False | 0 | 0 | False |

格式不对与无法截取按封存 window() 返回的说明统计，不评价原文内容。

## 耗时和用量

| 步骤 | 墙钟秒 | 单次中位秒 | 单次最长秒 | 输入 token | 输出 token | 思考 token | MTP 接受率 | 两副本 KV 峰值 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 1829.27 | 520.87 | 856.61 | 641204 | 1443962 | 1368299 | 72.84% | 37.14% / 37.00% |
| S2 | 1452.2 | 388.85 | 748.32 | 972307 | 1046260 | 995095 | 69.26% | 34.95% / 34.13% |

token 含全部尝试。思考 token 未由服务提供时以同模型 tokenizer 估算；墙钟从本步首个正式请求发出到最后一个完成。

## GPU

服务步骤 207439.3 已停止。四卡空闲读数：0 / 0 / 0 / 0 MiB，与加载前一致，无 GPU 计算进程；一周四卡作业 207439 保留。
