# Qwen3.5 接口升级与 CPU 验证

选择路线 A。保留两个固定训练框架和现有 EG 接口，升级依赖与调用接口。两个训练主入口均可在 CPU 上导入，保护清单 18 项字节一致，12 组固定样例的 1,485 个数字全部一致。没有启动训练、采样、检索或 Judge 服务。

## 1. 支持版本

下表以正式发布版源码中首次出现稠密模型类 Qwen3_5ForConditionalGeneration 为准。排除 RC、夜版和仅有 MoE 的情况。模型注册、训练器导入和 GPU 实跑分别核验。

|项目|相邻旧版|首个公开稳定版证据|本次|
|---|---|---|---|
|Transformers|[5.1.0 的自动模型表](https://github.com/huggingface/transformers/blob/v5.1.0/src/transformers/models/auto/modeling_auto.py)未注册|[5.2.0 建模文件第 1822 行](https://github.com/huggingface/transformers/blob/v5.2.0/src/transformers/models/qwen3_5/modeling_qwen3_5.py#L1822)及[模型表](https://github.com/huggingface/transformers/blob/v5.2.0/src/transformers/models/auto/modeling_auto.py)|5.5.1，两个环境均通过实际类映射|
|vLLM|[0.16.0 注册表](https://github.com/vllm-project/vllm/blob/v0.16.0/vllm/model_executor/models/registry.py)未注册|[0.17.0 注册表第 496–498 行](https://github.com/vllm-project/vllm/blob/v0.17.0/vllm/model_executor/models/registry.py#L496-L498)|GiGPO 使用 [0.19.1](https://github.com/vllm-project/vllm/blob/v0.19.1/vllm/model_executor/models/registry.py#L515)|
|SGLang|[0.5.8.post1 发布包](https://pypi.org/project/sglang/0.5.8.post1/#files)的 srt/models 下没有该类|[0.5.9 模型定义及注册](https://github.com/sgl-project/sglang/blob/v0.5.9/python/sglang/srt/models/qwen3_5.py#L1023)|CW 系采用 [0.5.10.post1](https://github.com/sgl-project/sglang/blob/v0.5.10.post1/python/sglang/srt/models/qwen3_5.py#L1312)，从 0.5.9 固定的 Transformers 4 系过渡到 5 系|

SGLang 两个相邻 wheel 的 SHA-256 分别为 `3fe5ddf6d8b47b234bb192737eb52c94e76282bf910b1185e020f88ec7367e6e` 和 `8a936c4d25fea605f44254e533cff2144c73ceffbc1f8738aba393461bbb64d1`。本地取包对照 PyPI 摘要后查找类名。集群依赖通过直连 TLS 获取，未下载权重。

## 2. 路线选择

|路线|CW 系|GiGPO|
|---|---|---|
|A 固定提交补接口|[CW 固定提交](https://github.com/zsxmwjz/CW-GRPO/tree/7c149aefbec844f5a374f6d0b3a0e09ac6b92994)上 5 个 Python 文件（含检索服务）及 3 个入口脚本。复用 [AMEND1 后的 EG 接入](https://github.com/slyfeness/ledgercredit-private-review/tree/2248b77062d6e081b7b5250ef12977775a33cc97/experiments/baselines-v1-20261215/RL_ONLY)，没有再改算法。|[固定提交](https://github.com/langfengQ/verl-agent/tree/20bd331bdbc9026a5668e11362178e10ab7400c8)上 3 个 Python 文件及 1 个入口脚本。搜索目录回到固定上游原文，旧版把 query 改成 queries 的补丁不套用。升级版检索服务接收原生单查询协议。|
|B 向新框架移植|[dab44b3](https://github.com/zsxmwjz/CW-GRPO/commit/dab44b30d72f1e57a3b18b03fa3fe71d5d0f5f4f)确为 7 文件 +546/−1，涉及主入口、核心算法、指标、训练器和 3 个奖励管理文件。[verl 0.8.0](https://github.com/verl-project/verl/blob/v0.8.0/verl/models/transformers/monkey_patch.py#L495)有 Qwen3.5 分支，但需要重新接入 CW 和 EG。|查询到 [verl-agent 的默认分支](https://github.com/langfengQ/verl-agent/commit/20bd331bdbc9026a5668e11362178e10ab7400c8)仍是固定提交。换用其他宿主至少需迁移 GiGPO、搜索环境、轨迹收集、奖励和惩罚调用，未找到可直接替换的已验证版本。|

对照[新上游核心代码](https://github.com/verl-project/verl/blob/v0.8.0/verl/trainer/ppo/core_algos.py)与 [CW 的原代码](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/trainer/ppo/core_algos.py)，按函数定义至末行取字节，GRPO 优势均为 343fabd42b…，agg_loss 从 4993129cdf… 变为 52fd3c3fdc…，vanilla 损失从 2b56b4b424… 变为 9f919f3c96…。新上游缺 CW 优势与 extract_judge_reward_tensor。直接切换不满足冻结条件。路线 B 仅做源码对照，未执行迁移。

## 3. 训练与推理边界

- 本地 4B 和 9B 的配置均为 24 层线性注意力、8 层全注意力。两环境均使用本地 AutoConfig、AutoTokenizer，检查模型类、分词模板、索引中的全部分片和文件尺寸。未读取权重张量。[CW 记录](ENV/cw-models.json) · [GiGPO 记录](ENV/gi-models.json)
- [Transformers 5.5.1 的文本线性注意力](https://github.com/huggingface/transformers/blob/v5.5.1/src/transformers/models/qwen3_5/modeling_qwen3_5.py#L453-L519)卷积调用中 seq_idx 为 None，递推没有传入跨样本的累计边界。文件内视觉注意力的变长参数无法证明文本递推会重置。四个脚本都关闭去填充拼接，保留批内独立序列和原掩码。只允许 SP=1、非融合前向，保留原 FSDP 分片、非重入梯度检查点与原损失掩码。显存和速度须经 GPU 验证。
- 两侧 actor 和 ref 使用 ImageTextToText 的 Qwen3.5 类，改用 SDPA，避开旧版对 FlashAttention 2 的强制依赖。CW 的 [SGLang 更新函数](https://github.com/sgl-project/sglang/blob/v0.5.10.post1/python/sglang/srt/weight_sync/utils.py#L14-L20)仍接受 engine、params_batch、device_mesh_key、device_mesh。GiGPO 同步路径保留 vLLM 的 [进程内执行器](https://github.com/vllm-project/vllm/blob/v0.19.1/vllm/v1/engine/llm_engine.py#L131)和 [driver_worker](https://github.com/vllm-project/vllm/blob/v0.19.1/vllm/v1/executor/uniproc_executor.py#L29)，尚未进行跨卡权重同步。
- 旧分词表选择逻辑可能先选用共享外层标记的其他解析器。检查真实模板的 function 和 parameter 结构后显式选择 [qwen3_coder](https://github.com/sgl-project/sglang/blob/v0.5.10.post1/python/sglang/srt/function_call/function_call_parser.py#L64)。用补丁选择函数和真实 FunctionCallParser 解析同一条合成 XML，两个分词模板均得到 search 和完全相同的 query_list 数组。[输入输出](ENV/tool.json)
- CW Judge 只开放 CW_JUDGE_MODEL、CW_JUDGE_URL 两个运行时配置项，未发送真实请求。启动脚本现已要求显式设置 CW_JUDGE_URL。EG 的证据和结果提供方仍待确认。本次未执行 SFT，四方法沿用相同的初始模型入口并禁用自动续训。

## 4. CPU 验收

|检查|结果|记录|
|---|---|---|
|两套 main_ppo|分别导入 main 和 run_ppo，并确认入口来自对应升级副本|[CW](ENV/cw-entry.json) · [GiGPO](ENV/gi-entry.json)|
|FSDP 和推理接口|模块列表分别记录，未启动分布式执行|[CW](ENV/cw-imports.json) · [GiGPO](ENV/gi-imports.json)|
|接口补丁|22 份补丁逐份应用后与实际运行副本一致，Python 语法和 shell 语法均通过|[说明](PATCHES/README.md) · [重放摘要](ENV/patch-check.json)|
|算法与单测|18 项相同，其中搜索目录含 17 个文件。GRPO、CW-GRPO、EG-GRPO、GiGPO 各 3 组，每组 8 条，合计 96 条合成轨迹、276 轮。逐字段核对完整结构，1,485 个数包含输入和输出，零容差|[哈希](HASHES.md) · [CW 三方法](UNIT_IO_RERUN/cw.json) · [GiGPO](UNIT_IO_RERUN/gi.json)|

### 依赖取舍

首选的 torch 2.10.0、Transformers 5.5.1、vLLM 0.19.1 组合在 GiGPO 侧通过入口、rollout 和权重同步模块导入。CW 侧最初在 torch 2.10.0 上通过训练入口和数值检查，但 CPU 作业 228963 在额外导入 SGLang 采样模块时暴露出二进制不兼容。sglang-kernel 0.4.1 的 common_ops.abi3.so 找不到符号 `_ZN3c104cuda29c10_cuda_check_implementationEiPKcS2_ib`。

根据 [SGLang 发布依赖](https://pypi.org/project/sglang/0.5.10.post1/)，单独在 CW 隔离目录优先加载 torch 2.9.1、torchvision 0.24.1、torchaudio 2.9.1 和 Triton 3.5.1。保留可识别 Qwen3.5 的 Transformers 5.5.1，区别于 SGLang 元数据固定的 5.3.0。该组合的结论限于实际执行的 CPU 检查。完整依赖见[环境说明](ENV/README.md)。[作业记录](ENV/jobs.psv)包含排查期间的失败作业，最终各项结果以对应 JSON 的作业号为准。

调整后，作业 228979 的四个目标模块全部导入成功，包括此前失败的 SGLang 采样模块。作业 228980 在同一环境复跑 CW 系三种方法的 9 个样例和 4B、9B 配置、分词器、工具调用解析。GiGPO 侧的三个样例与入口分别见 228949、228944。两个环境的导入及复验均禁用 GPU 可见性。

## 5. 测速前补充

[三个检查和合成日志](PRE_SPEED.md) · [运行时计数口径](SPEED.md) · [验证代码](CODE/test_pre_speed.py)

## 6. 下一阶段

[测速状态](SPEED.md)仍为未启动。此次只证明上述 CPU 检查通过，未评估训练速度、GPU 显存、实际采样、梯度更新或 logprob 一致性。
