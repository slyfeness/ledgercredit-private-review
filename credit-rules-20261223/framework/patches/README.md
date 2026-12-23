# 接口补丁

按各仓库文件名前缀、序号顺序应用。01–10、13–14 从固定上游 Git blob 开始，11 从 [四方法接口版](https://github.com/slyfeness/ledgercredit-private-review/tree/2248b77062d6e081b7b5250ef12977775a33cc97/experiments/baselines-v1-20261215)生成的四个入口开始。使用 `git apply --unidiff-zero`。所有修改都落在独立副本。每个补丁都[实际重放并核对](../ENV/patch-check.json)。零上下文补丁仅适用于固定的来源版本。

|文件前缀和序号|原因及改动|
|---|---|
|CW 01、Gi 01|Transformers 5.5.1 不再导出 AutoModelForVision2Seq。两个 FSDP 加载入口改用 AutoModelForImageTextToText，保留原局部标识符。|
|CW 02、03|模型工具模块在顶层和导出辅助函数中还有两处独立的旧类导入，分别替换。|
|CW 04、Gi 04|混合注意力的样本边界不能靠旧去填充补丁保证。仅对 qwen3_5 使用原生前向，拒绝不兼容的拼接、融合前向或 SP>1。|
|CW 05、Gi 05|两个旧加载器默认选择 FlashAttention 2。Qwen3.5 改走 PyTorch SDPA，其他模型保留原选择。|
|CW 06|只在原客户端配置处读取 CW_JUDGE_MODEL 和 CW_JUDGE_URL，保留原模型名作缺省值，地址缺省为本地回环。Judge 提示与解析函数校验见[哈希表](../HASHES.md)。|
|CW 07|外层工具标记不能区分 JSON 和 XML。用模板内的函数与参数标记选择 SGLang 原生 qwen3_coder。|
|CW 08、09|get_open_port 和 get_local_ip_auto 在新版本均位于 utils.network。08 移除旧路径，09 从新路径导入两者。|
|CW 10|旧启动函数覆盖了新引擎的环境初始化，还强查旧分发名 sgl-kernel。取消覆盖，保留新版 sglang-kernel 的官方版本校验。|
|Gi 06|vLLM 0.19.1 的 LoRAModel 已移到 lora_model.py。即使不开 LoRA，同步模块也会在导入时加载该符号。|
|Gi 07|使用有填充的 SDPA 路径时，无需强制导入外置 FlashAttention 2 的去填充助手。|
|CW 11 三份、Gi 11 一份|原脚本明确开启跨样本去填充。对这四份 Qwen3.5 接口分别关闭该选项，保留原有 CPU 防启动保护和禁用续训设置。|
|CW 12|在 CW 11 调整后的 CW-GRPO 启动脚本首行检查 CW_JUDGE_URL，缺失或纯空白返回 78。保留 CPU 防启动检查。|
|CW 13|实际 FastAPI 请求模型只允许 queries。服务端把单个 query 包装成单元素数组，同时出现两种字段则返回 422。|
|CW 14|检索后端在不返回评分时只返回文档组。服务端直接返回该批文档，避免按两项解包。|

以上共 22 份补丁。更新包不复制上游仓库，也不把历史业务代码改动作为升级补丁重复应用。GiGPO 的 search 目录逐文件对照 20bd331b，禁止在其上再应用旧的单查询改批量查询转换。
