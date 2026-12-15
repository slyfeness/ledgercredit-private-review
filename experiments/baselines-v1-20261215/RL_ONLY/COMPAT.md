# 四个对比方法的版本要求

仅从上一版保留当前四个方法的版本要求。表中的模型兼容性描述针对旧版可选检查的 Qwen3.5-4B。新初始模型尚未选择。CPU 接口不依赖分布式训练器，未新建训练环境或检验 GPU 引擎。

|训练路径|上游要求与可核验的兼容性|最小待决项，本轮未执行|
|---|---|---|
|GRPO、CW、EG|[requirements_sglang.txt 14–20](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/requirements_sglang.txt#L14-L20) 是 SGLang 0.5.2，transformers 未钉版本。[setup.py 41,52–56](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/setup.py#L41-L56) 另一入口指定 0.5.5、torch 2.8.0，vLLM 可选范围 .8.5 至 .11.0。两个旧 SGLang 目录均未发现对应模型文件。无法据此证明引擎能载入，当前也无法导入完整栈。sglang_rollout.py 233–257,547 按特殊 token 选解析器，不能仅凭识别外层标记确认能解 XML 参数。|隔离验证支持该模型和工具协议的 SGLang 与 torch 组合，并先做工具往返。CW 另缺上游 Judge 服务。EG 缺批准的证据及结果提供方，需验证宿主采样参数传递和分布式掩码。|
|GiGPO|[requirements.txt 19–20](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/requirements.txt#L19-L20) 锁 4.51.1，vLLM 0.8.4 仅注释。[setup.py 41,52](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/setup.py#L41-L52) 上限 4.57.3 和 0.11.0。相应 AutoConfig 与 vLLM 注册表没有该模型原生入口。搜索环境读取文本 search / answer 标记，不走 Qwen 原生工具接口。|需另行批准兼容的 Transformers 与推理引擎并验证 veRL 接口，保持原标记协议。|

四个方法均不单独执行 SFT。以配置中的共享模型目录为强化学习起点。既有公开脚本的版本要求不会因为跳过 SFT 而改变。原版静态检查依据见[注册表](../CHECKS/registries.json)。
