# 397B v1 运行回执

作业 `204800` 使用 4×A800 80GB 与 vLLM 0.19.1，TP4、64K 上下文、GPTQ Int4，保持原计划的思考生成配置。94 个权重分片读盘耗时 5070.35 秒。服务于 13:56:18 UTC 通过 `/v1/models` 就绪检测。

预热及首批正式推理均在 TP3 的 GDN prefill 路径触发 Triton NVIDIA launcher 异常 `TypeError: function takes exactly 27 arguments (31 given)`。推理监控的生成 token 和成功请求均为 0。等待连接关闭时引擎已退出，最终结束了残留的 HTTP 进程，让原作业执行服务恢复。未修改冻结配置、模型权重或共享 Python 环境。

本轮未获得可评分的 397B 链。报告保留工程失败记录，角色和机制指标留空。27B v1、DeepSeek v1 与 v1.1 继续使用各自已有结果。
