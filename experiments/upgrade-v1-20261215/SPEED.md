# UPGRADE_V1 四卡测速

四套方案中，0 套完成两步。GiGPO 9B 保留了第 1 步预热数据，当前没有可用于预算的第 2 步实测。

在作业 227951 的 gpu46 上复用四张 A800 80 GB。采用 MuSiQue 官方训练切分的同一批 32 道可作答题，Wiki-18 E5，第二步作为测速值。

## 两步实测

|方案|尝试|步数|第 1 步秒|第 2 步秒|采样秒|旧策略秒|参考模型秒|优势秒|参数更新秒|权重同步秒|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|a CW GRPO 4B|1|0|未测|未测|未测|未测|未测|未测|未测|未测|
|a CW GRPO 4B|2|0|未测|未测|未测|未测|未测|未测|未测|未测|
|b CW GRPO 9B|1|0|未测|未测|未测|未测|未测|未测|未测|未测|
|b CW GRPO 9B|2|0|未测|未测|未测|未测|未测|未测|未测|未测|
|c GiGPO 4B|1|0|未测|未测|未测|未测|未测|未测|未测|未测|
|c GiGPO 4B|2|0|未测|未测|未测|未测|未测|未测|未测|未测|
|d GiGPO 9B|1|0|未测|未测|未测|未测|未测|未测|未测|未测|
|d GiGPO 9B|2|1|797.61|未测|未测|未测|未测|未测|未测|未测|

采样计时包含框架内的权重同步。每张卡的权重同步调用记录保存在日志中。只有可归属到第 2 步时才计入表。

## 显存、轨迹和 logprob

|方案|尝试|各卡峰值 MiB|平均轮数|平均生成 token|工具成功率|非零奖励|答复 token 上 Δlogp 均值 / P95 / 最大|
|---|---:|---|---:|---:|---:|---:|---|
|a|1|1=10287, 2=9695, 3=9695, 7=9695|未测|未测|未测|未测|未测|
|a|2|1=10287, 2=9695, 3=9695, 7=9695|未测|未测|未测|未测|未测|
|b|1|1=10287, 2=9695, 3=9695, 7=9695|未测|未测|未测|未测|未测|
|b|2|1=10287, 2=9695, 3=9695, 7=9695|未测|未测|未测|未测|未测|
|c|1|1=10287, 2=9695, 3=9695, 7=9695|未测|未测|未测|未测|未测|
|c|2|1=21996, 2=21494, 3=21494, 7=21400|未测|未测|未测|未测|未测|
|d|1|1=69880, 2=69912, 3=69912, 7=69816|未测|未测|未测|未测|未测|
|d|2|1=81106, 2=81120, 3=81120, 7=81030|未测|未测|未测|未测|未测|

## 配置和错误

关闭了验证运行、检查点保存和 WandB。使用同一模型初始权重。检索是 Wiki-18 Flat 与 E5，四卡分片，预加载已有的 Arrow 文档缓存。在 `/retrieve` 串行调用 FAISS GPU 后端。配置、卸载选项及完整时序见各次尝试的记录。

- a-1 退出码 1。OSError: validate_socket_filename failed: AF_UNIX path length cannot exceed 107 bytes: /file_storage01/home/weiyu/lanyi/t/up227951-a1/ray/session_2026-12-16_00-04-34_117863_983627/sockets/plasma_store [尝试记录](LOGS/a-1.json)
- a-2 退出码 1。OSError: validate_socket_filename failed: AF_UNIX path length cannot exceed 107 bytes: /file_storage01/home/weiyu/lanyi/t/up227951-a2/ray/session_2026-12-16_00-05-01_751400_983854/sockets/plasma_store [尝试记录](LOGS/a-2.json)
- b-1 退出码 1。OSError: validate_socket_filename failed: AF_UNIX path length cannot exceed 107 bytes: /file_storage01/home/weiyu/lanyi/t/up227951-b1/ray/session_2026-12-16_00-05-21_293340_983908/sockets/plasma_store [尝试记录](LOGS/b-1.json)
- b-2 退出码 1。OSError: validate_socket_filename failed: AF_UNIX path length cannot exceed 107 bytes: /file_storage01/home/weiyu/lanyi/t/up227951-b2/ray/session_2026-12-16_00-05-40_736490_983970/sockets/plasma_store [尝试记录](LOGS/b-2.json)
- c-1 退出码 1。ValueError: Please don't set ROCR_VISIBLE_DEVICES when HIP/CUDA_VISIBLE_DEVICES is set. [尝试记录](LOGS/c-1.json)
- c-2 退出码 1。Assertion failed, Chunked prefill is required for mamba cache mode 'align'. [type=assertion_error, input_value=ArgsKwargs((), {'model_co... 'shutdown_timeout': 0}), input_type=ArgsKwargs] [尝试记录](LOGS/c-2.json)
- d-1 退出码 134。(TaskRunner pid=1010669) OSError: AF_UNIX path too long [尝试记录](LOGS/d-1.json)
- d-2 退出码 1。The actor is dead because its worker process has died. Worker exit type: SYSTEM_ERROR Worker exit detail: Worker unexpectedly exits with a connection error code 2. End of file. There are some potential root causes. (1) The process is killed by SIGKILL by OOM killer due to high memory usage. (2) ray stop --force is called. (3) The worker is crashed unexpectedly due to SIGSEGV or other unexpected errors. [尝试记录](LOGS/d-2.json)

运行中有三个兼容性处理。GiGPO 使用较短的 Ray 套接字路径。在 CUDA A800 的 worker 里清理继承的 ROCm 可见性变量。9B 的 Qwen3.5 vLLM 启用混合注意力缓存所需的分块预填充。完整运行补丁保存在集群测速目录，SHA-256 为 5f1b7b855120f5d473705a667d7b3bbeb5609a544a1ba347773a2d5b515f7b60。

## GiGPO 9B 第 1 步

|墙钟秒|采样秒|旧策略秒|参考模型秒|优势秒|参数更新秒|轨迹数|平均轮数|平均生成 token|非零奖励|答复 token 最大 Δlogp|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|797.61|183.11|124.56|59.04|2.79|427.87|128|3.23|1250.34|0.23|16.44|

第 2 步采样时，Triton 的 vLLM 槽位映射发生 Bus error，Ray 报 worker 退出。第 1 步为预热记录。两步测速未达成，不能用该值估算稳态训练预算。 [失败堆栈](LOGS/d-2-worker.txt)

## Judge 恢复

- 2026-12-15T23:59:27Z JUDGE_STOP_REQUESTED
- 2026-12-15T23:59:29Z JUDGE_OLD_STEP_ENDED
- 2026-12-16T00:36:12Z BENCHMARK_STEP_EXIT=0
- 2026-12-16T00:36:12Z JUDGE_RESTORE_REQUESTED
- 2026-12-16T00:40:09Z JUDGE_REPLIES_VERIFIED

启动脚本记录两个副本 READY 的时间为 2026-12-16T00:39:22+00:00，距停服请求 2395 秒。

停机到两个副本回复验证通过共 2442 秒。 [双副本回执](LOGS/restored-probe.json)

## CW Judge 和 EG 估算

CW Judge 计时及 EG 估算暂无实测依据。
a 套在训练初始化阶段退出，未生成供 CW Judge 使用的轨迹。请求总数、请求失败、解析失败和回落为零均填写未测。

[所有日志](LOGS) · [测速前检查](PRE_SPEED.md) · [哈希对照](HASHES.md)
