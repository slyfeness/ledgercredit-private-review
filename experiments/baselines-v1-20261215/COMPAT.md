# 五个入口的兼容性与验证范围

AMEND1 只在 CPU 上准备接口。示例配置中的模型路径是占位符，未加载模型、运行 Judge、启动检索服务或开始训练。数据格式检查只用同一批 5 条合成题。

## 当前 CPU 环境

复用 BASELINES_V1 的独立入口 `/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/baselines-v1-20261215/env/bin/python`。此前 228829 首次导入缺 torch，228832 只读复用现有包后通过。原检查记录列出 Python 3.11.16、torch 2.10.0、transformers 5.5.1、vLLM 0.19.1，缺 SGLang、Ray、Hydra、OmegaConf、TensorDict。AMEND1 未安装或升级训练栈。当前用例只加载必要函数，不依赖完整训练栈。

可选的 Qwen3.5-4B config 和 tokenizer 检查已在[原版 228832](https://github.com/slyfeness/ledgercredit-private-review/blob/31a3512e7b167d3524d884ce0c869a92bd15f495/experiments/baselines-v1-20261215/CHECKS/compat.json)完成，类型为 qwen3_5，原始模型配置为 Qwen3_5ForConditionalGeneration。下表的“该模型”仅指这次历史兼容性检查的对象。当前版本没有绑定它。

## 旧依赖条件与阻塞

|训练路径|上游要求与可核验的兼容性|最小待决项，本轮未执行|
|---|---|---|
|GRPO、CW、EG|[requirements_sglang.txt 14–20](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/requirements_sglang.txt#L14-L20) 是 SGLang 0.5.2，transformers 未钉版本。[setup.py 41,52–56](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/setup.py#L41-L56) 另一入口指定 0.5.5、torch 2.8.0，vLLM 可选范围 .8.5 至 .11.0。两个旧 SGLang 目录均未发现对应模型文件。无法据此证明引擎能载入，当前也无法导入完整栈。sglang_rollout.py 233–257,547 按特殊 token 选解析器，不能仅凭识别外层标记确认能解 XML 参数。|隔离验证支持该模型和工具协议的 SGLang 与 torch 组合，并先做工具往返。CW 另缺上游 Judge 服务。EG 缺批准的证据及结果提供方，需验证宿主采样参数传递和分布式掩码。|
|GiGPO|[requirements.txt 19–20](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/requirements.txt#L19-L20) 锁 4.51.1，vLLM 0.8.4 仅注释。[setup.py 41,52](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/setup.py#L41-L52) 上限 4.57.3 和 0.11.0。相应 AutoConfig 与 vLLM 注册表没有该模型原生入口。搜索环境读取文本 search / answer 标记，不走 Qwen 原生工具接口。|需另行批准兼容的 Transformers 与推理引擎并验证 veRL 接口，保持原标记协议。|
|DeepRAG-RL|[requirements.txt 12–13](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/blob/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5/requirements.txt#L12-L13) 要求 transformers <4.48、vLLM ≤0.6.3。[README 52–54](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/blob/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5/README.md#L52-L54) 示例 torch 2.4.0。旧注册表缺失该架构。原有自定义文本协议保留，generation.py 23–26 还有 BEIR 的模块导入。|需单独评估旧 vLLM 调用迁移、BEIR 导入与 FSDP，不能只换权重路径。|


[历史注册表证据](CHECKS/registries.json)包含各版本源文件和哈希。换模型后需重新对照实际架构、工具协议、模板和引擎支持。接口检查只验证配置、路径和合成模板，不能保证任意模型被上游引擎支持。

## 资源估算

原版示例按 9,319,737,856 字节权重索引和每参数 16 字节训练状态粗估。下表仅作历史示意，未给新模型预设卡数。P、C、G、D 见[行号索引](SETTINGS_DIFF.md)。

|入口|脚本或论文配置|每卡示意值|
|---|---|---|
|GRPO、CW|4 卡 P67、C69|17.36 GiB|
|GiGPO|8 卡 G68|8.68 GiB|
|DeepRAG-RL|8 卡 D80，生成 TP4|8.68 GiB|
|EG|[附录 D](https://arxiv.org/html/2610.25269v1#A4) 16 张 H800|4.34 GiB|


更换模型后可用参数量 × 每参数的权重、梯度和优化器字节数估算完全切分前的静态占用。分片后还要加入激活、通信、策略副本、KV 和检索资源。未实测显存，也未实测最低卡数。

训练入口头部有 CPU_INTEGRATION_ONLY 保护，未提供验证集也不会落回原验证路径。DeepRAG D39 会调用 ray stop，qa_em.py 98–104 会打印目标，CW search_r1_like_qa_em.py 107–116 也有抽样打印。原始训练入口、真实评分和跟踪服务均未运行。真实训练前必须先解决日志保密、验证数据授权及作业隔离。未改这些上游算法。

[作业回执](CHECKS/slurm.psv)保留 CPU 调度记录。[配置与命令](INTERFACE.md)列明数据入口、模板覆盖、服务路由和未启用的 EG 清单接口。
