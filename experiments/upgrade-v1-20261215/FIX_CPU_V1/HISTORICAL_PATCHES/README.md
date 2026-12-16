# 原始运行补丁

两份补丁从当次实际使用的远端文件按原字节复制。它们保留为历史证据。CPU 修补从原 UPGRADE_V1 隔离树应用 [PATCHES](../PATCHES)，避免叠加这两份历史补丁中的观察钩子和退出逻辑。

| 文件 | 当时用途 | SHA-256 |
|---|---|---|
| [SPEED_RUNTIME.patch](SPEED_RUNTIME.patch) | 第 3 步测速 | `5f1b7b855120f5d473705a667d7b3bbeb5609a544a1ba347773a2d5b515f7b60` |
| [WIRING_RUNTIME.patch](WIRING_RUNTIME.patch) | 更新前数据导出 | `864f1c9c2f2a460379d464c387f13c08df750600ebe7aa38b1725689bf480061` |

## 测速补丁

| 文件 | 改动 |
|---|---|
| CW-GRPO `ray_trainer.py` | 每步测量点收集现有 batch、指标、分段时间和步号。 |
| CW-GRPO `fsdp_workers.py` | 对进入与退出 SGLang rollout 的两处调用分别记时。 |
| verl-agent `ray_trainer.py` | 与 CW 侧相同，在每步测量点收集指标。 |
| verl-agent `fsdp_vllm.py` | 分别对旧权重同步接口和新版参数更新接口记时。 |
| verl-agent `vllm_rollout_spmd.py` | 为 Qwen3.5 混合缓存启用 vLLM 0.19.1 所需的 chunked prefill。 |
| verl-agent `worker.py` | 测速 c/d 环境中，确认是 CUDA 且非 HIP 时清理残留的 ROCm 可见设备变量。 |

## 导出补丁

| 文件 | 改动 |
|---|---|
| 两套框架的 `worker.py` | CUDA worker 清除会干扰设备识别的 ROCm 可见设备变量。 |
| CW-GRPO `ray_trainer.py` | CW 离线模式在奖励处理前保存 batch 并返回。在线模式安装 Judge 观察钩子。各在线导出模式在优化器更新前保存结果并返回。 |
| verl-agent `ray_trainer.py` | 传递题目元数据给生成批次，采集真实 GiGPO 分组字段，在优化器更新前保存并返回。 |
| verl-agent `rollout_loop.py` | 逐步记录题号、轮号、实际观测、动作和下一观测的锚点。 |
| verl-agent `vllm_rollout_spmd.py` | 使用 Qwen3.5 所需的 chunked prefill 配置。 |
| CW-GRPO `schemas.py` | 当次排障先把 Pydantic 消息映射成字典，再从纯文本输入排除不能作为多模态张量累加的逐 token 字段。完整的 token 对照与修补见本轮报告。 |
