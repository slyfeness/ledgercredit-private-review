# 训练测速尚未启动

本提交只交付 CPU 调研和验证。尚未指定本轮 GPU 来源。没有训练步、权重加载、采样、检索、Judge 调用或训练速度实测值。CPU 作业时间不能用于推算训练速度。

收到明确指定的 GPU 来源后，测速范围为 CW 仓库 GRPO 和 verl-agent GiGPO，分别用本地 Qwen3.5-4B 和 9B，各两步，以第二步为准。每步 16 题，每题采样 8 次。CW 的 Judge 耗时另测。EG 的证据开销须单列为估算值。

## 第 3 步的 CW Judge 统计

测速时，CW 另计的 Judge 环节使用 [judge_audit.run_batch](CODE/judge_audit.py)，逐个接收原 CW 程序生成的消息前缀。调用前必须先设置并导出 CW_JUDGE_URL 和本地模型对应的 CW_JUDGE_MODEL，再导入 CW 模块。每批使用新的日志路径，沿用原来的并发和重试。回执同时保留任务总数、含重试的请求总数、请求失败、解析失败、最终回落为零和成功解析数。未运行或服务不可用时填写未测。

```python
from judge_audit import run_batch
results, counters = run_batch(prefixes, log_path, workers=max_llm_judge_workers)
```

在 CPU 侧按预期前缀数从日志重新统计。每份日志只由一个进程写，线程并发写入受锁保护。重复 ID、缺行、计数不平或意外返回结构会报错。不要把缺日志记成零失败。

```bash
python CODE/judge_audit.py "$LOG_PATH" "$EXPECTED_TASKS"
```

|字段|计数口径|
|---|---|
|tasks|CW 前缀任务总数|
|requests|进入原 Judge 重试循环的尝试总数，含重试。OpenAI SDK 内部的 HTTP 重试不另计|
|request_failed|尝试中未到达解析函数的次数，含请求异常和未能取出响应正文|
|parse_failed|已进入解析函数但未得到有效结果的次数，含格式错误和缺字段|
|fallback_zero|所有尝试都失败并走最终零分返回的任务数。成功解析出的零分单独视为解析成功|
|parsed|成功解析的任务数|

`requests = request_failed + parse_failed + parsed`，`tasks = parsed + fallback_zero`。回落计数是按任务统计，不能加进失败尝试总数。

计数器只在独立的 Judge 耗时测量中短时启用线程级 Python 调用观察，测量包含该开销。原程序的普通控制台日志缺少成功计数和可区分正常零分的回落记录，不能据此倒算历史请求。结构化日志只保存任务序号、耗时及计数，不记录输入、模型作答或凭据。
