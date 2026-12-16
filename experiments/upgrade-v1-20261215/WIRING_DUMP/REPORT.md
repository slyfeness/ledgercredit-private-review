# WIRING_DUMP_V1

只导出实际批次和框架记录。使用 Qwen3.5-4B，MuSiQue train 8 题，每题 4 条，导出点在优势计算之后、更新参数之前。Wiki-18 E5 编码使用 GPU，Flat 索引使用 CPU，为 CW 的两组 GPU 分配保留显存。CW 的检索超时配置为 120 秒。

|方法|尝试|导出方式|轨迹数|训练批行数|情况|
|---|---:|---|---:|---:|---|
|GRPO|1|—|—|—|无完整批导出 [记录](GRPO/attempt-1/STATUS.json)|
|GRPO|2|—|—|—|无完整批导出 [记录](GRPO/attempt-2/STATUS.json)|
|CW-GRPO|1|—|—|—|无完整批导出 [记录](CW-GRPO/attempt-1/STATUS.json)|
|CW-GRPO|2|—|—|—|无完整批导出 [记录](CW-GRPO/attempt-2/STATUS.json)|
|GiGPO|1|—|—|—|无完整批导出 [记录](GiGPO/attempt-1/STATUS.json)|
|GiGPO|2|GiGPO|32|128|实际批数据已落盘 [记录](GiGPO/attempt-2/STATUS.json)|
|EG-GRPO|—|—|—|—|缺少经确认的证据提供器。现有奖励接口需要外部证据标注，本轮跳过。|

CW 单副本启动成功。首次 rollout 在拼接工具返回时退出，奖励管理器尚未收到整批。离线重试因单副本的 GPU 子进程暂未释放显存而退出，没有生成可回放的批次。原始 Judge 回复和 CW 逐轮评分因而无数据。

GRPO 首次退出是 FlashInfer 找不到 ninja，重试在真实 rollout 的模板调用中遇到 Message 对象兼容性错误。GiGPO 首次退出是重算 logprob 时显存不足，第二次用较小的 logprob 微批后完成导出。

## 文件口径

导出前保留了原框架的实际 chat 模板、词表和原生判分方式。每条轨迹按框架自身的标识保存，GiGPO 每个活动决策是一行。response 坐标用左闭右开区间。批位置、原 mask、逐 token 优势和原始轮末 mask 按框架实际值保存。仅当 assistant 消息数与连续掩码片段数相等时写位置映射，原分段和原掩码在任何情况下都保留。GiGPO 保留采样时实际输入、原决策文本和环境反馈。CW Judge 记录按该批位置和轮索引保存，输出中的每轮 p 为两个解析分数的乘积。实际进入优势函数的加权张量另存。

条目只保留原生评分和奖励字段。题目金标字段、奖励管理器原始调试打印和训练缓存保留在相应运行环境或内存中。模型或工具文本中的事实原样保存。

## 常驻服务

停止旧步骤到两个副本回复验证通过共 2198 秒。服务 READY 时间为 2026-12-16T01:24:01Z。 [双副本生成回执](LOGS/restored-probe.json) · [事件时间](LOGS/lifecycle.txt)

18 项受保护哈希一致。运行胶水补丁保存在集群，SHA-256 为 864f1c9c2f2a460379d464c387f13c08df750600ebe7aa38b1725689bf480061。 [哈希对照](HASHES.md)
