# 兼容性和本轮可复核范围

五种方法均已完成 CPU 数值样例和接线验证，原始依赖与 Qwen3.5-4B 的完整训练兼容性尚未通过。本轮没有申请 GPU、启动训练、加载策略权重或启动检索服务。

## 集群和数据

- B = /file_storage01/home/weiyu/lanyi，工作区 W = B/projects/ledger-grpo-pilot/baselines-v1-20261215。W/src 放固定源码，W/integrated 放适配层，W/private 放受限训练文件，W/deliver 仅放交付物。
- [CPU 环境回执](CHECKS/compat.json) 记录本地 B/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a。Python 3.11.16、torch 2.10.0、transformers 5.5.1、vLLM 0.19.1，未装 SGLang、Ray、Hydra、OmegaConf、TensorDict。228825 查现有环境，228829 新环境首次导入缺 torch，228832 在 W/env 内用 frozen.pth 只读复用 B/envs/successful_phase05_20261007/lib/python3.11/site-packages 后通过。未升级或覆盖现有包，未安装三套互斥训练栈。
- [compat.py](CODE/compat.py) 强制 CUDA 不可见、只访问本地文件、禁用远程自定义代码。AutoConfig 得到 Qwen3_5Config、模型类型 qwen3_5、架构 Qwen3_5ForConditionalGeneration。分词器能渲染非工具与合成工具轮，出现 tool_call、function=search、parameter=query_list 和 tool_response。实际模板哈希见回执。没有加载网络参数，未验证推理引擎能否生成、解析及回填这些调用。
- [转换记录](CHECKS/train.json) 对 B/data/musique_ans_v1.0/musique_ans_v1.0_train.jsonl 先校验 SHA-256 为 83a75b1e11e4e9bb8f8308e72ac40ca617ae4431b3a0d955b61cab259248490a。只从这个文件投影 id、question、answer、answer_aliases，不解析分解或段落字段。仅程序将训练答案及别名放入奖励目标，不展示样例。共 19,938 行、19,938 个唯一 ID。B/projects/新实验/reports/MUSIQUE_GRPO_QWEN35_4B_20261211/DATA_READY.json 第 14–19、68–70 行的既有全量切分核对给出 train 与 dev 的 ID、规范题面交集均为 0，因而 dev 子集 100 题也排除。本轮没有重读 dev 或 test。
- 作业 228833 生成 W/private/{CW-GRPO,verl-agent,Search-R1-for-DeepRAG}/train.parquet，三份分别和内存表逐项一致，GRPO、CW、EG 共享首份。由 [prepare_train.py](CODE/prepare_train.py) 直接调用前两库 process_single_row、第三库 make_prefix，保留 DeepRAG 上游补问号逻辑。未把答案、分解、任何评测数据或 parquet 上传。
- 检索使用 B/data/searchr1_wiki18_e5。e5-base-v2、64,559,075,373 字节的 e5_Flat.index 和 14,393,573,105 字节的 wiki-18.jsonl 已核实路径和大小。未读整库或把索引载入 GPU。[接线记录](CHECKS/overlay.json)列出的检索命令参数只是配置，未执行。后端使用 CW examples/sglang_multiturn/search_r1_like/local_dense_retriever/retrieval_server.py 320–373,376–416，queries、topk=3、return_scores，客户端地址为环回端口 8000 的 /retrieve。CW、GRPO、EG 沿用 examples/sglang_multiturn/config/tool_config/search_tool_config.yaml 1–8。Gi 的 tools/search.py 48 将单个 query 包成 queries 数组。DeepRAG 的 generation.py 61 将原 BM25 实例替换为 [Wiki18](CODE/wiki18.py)，空查询不发请求。通过合成后端调用原 retrieve_endpoint、Gi 输出格式器与 DeepRAG 的 batch_bm25_search 验证形状、顺序和返回格式。没有实测真实命中或吞吐。上游服务绑定全部网卡，未来启用前需核查隔离和端口。

## 旧依赖条件与阻塞

|训练路径|上游要求与可核验的兼容性|最小待决项，本轮未执行|
|---|---|---|
|GRPO、CW、EG|[requirements_sglang.txt 14–20](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/requirements_sglang.txt#L14-L20) 是 SGLang 0.5.2，transformers 未钉版本。[setup.py 41,52–56](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/setup.py#L41-L56) 另一入口指定 0.5.5、torch 2.8.0，vLLM 可选范围 .8.5 至 .11.0。两个旧 SGLang 目录均未发现对应模型文件。无法据此证明引擎能载入，当前也无法导入完整栈。sglang_rollout.py 233–257,547 按特殊 token 选解析器，不能仅凭识别外层标记确认能解 XML 参数。|隔离验证支持该模型和工具协议的 SGLang 与 torch 组合，并先做工具往返。CW 另缺上游 Judge 服务。EG 缺批准的证据及结果提供方，需验证宿主采样参数传递和分布式掩码。|
|GiGPO|[requirements.txt 19–20](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/requirements.txt#L19-L20) 锁 4.51.1，vLLM 0.8.4 仅注释。[setup.py 41,52](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/setup.py#L41-L52) 上限 4.57.3 和 0.11.0。相应 AutoConfig 与 vLLM 注册表没有该模型原生入口。搜索环境读取文本 search / answer 标记，不走 Qwen 原生工具接口。|需另行批准兼容的 Transformers 与推理引擎并验证 veRL 接口，保持原标记协议。|
|DeepRAG-RL|[requirements.txt 12–13](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/blob/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5/requirements.txt#L12-L13) 要求 transformers <4.48、vLLM ≤0.6.3。[README 52–54](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/blob/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5/README.md#L52-L54) 示例 torch 2.4.0。旧注册表缺失该架构。原有自定义文本协议保留，generation.py 23–26 还有 BEIR 的模块导入。|需单独评估旧 vLLM 调用迁移、BEIR 导入与 FSDP，不能只换权重路径。|

[静态注册表证据](CHECKS/registries.json)附版本 URL 与 SHA-256。对 Transformers AutoConfig、vLLM registry 源码及 SGLang 模型目录名查找 qwen3_5、qwen3.5、qwen35。SGLang 摘要按文件名排序、用 LF 连接后计算，只能说明文件名层面的证据。228826 从集群直连 github.com，HTTP 200、证书校验成功，公开仓库匿名下载。集群直连 raw.githubusercontent.com 遇到 TLS 重置后已停止该下载，版本注册表改由 Windows 直连上游公开文件进行只读核查，未走代理。

## 资源估算和安全边界

模型索引标明 tensor 共 9,319,737,856 字节，约 8.68 GiB。按每参数 2 字节粗估约 46.6 亿参数等效量。若权重、梯度各 2 字节，主副本 4 字节，Adam 两个矩各 4 字节，合计约 69.4 GiB。理想全切分下仅这部分开销如下。

|入口|脚本或论文配置|每卡示意值|
|---|---|---|
|GRPO、CW|4 卡 P67、C69|17.36 GiB|
|GiGPO|8 卡 G68|8.68 GiB|
|DeepRAG-RL|8 卡 D80，生成 TP4|8.68 GiB|
|EG|[附录 D](https://arxiv.org/html/2610.25269v1#A4) 16 张 H800|4.34 GiB|

实际还涉及激活、通信缓冲、参考策略、生成副本和 KV。各完整 BF16 副本另约 8.68 GiB。若 FAISS 索引全量驻卡，索引文件本身约 60.1 GiB，另有编码器。卸载和索引分片会改变分布。未测最少卡数，不把上述数值当作可训练保证。

训练入口头部有 CPU_INTEGRATION_ONLY 保护，未提供验证集也不会落回原验证路径。DeepRAG D39 会调用 ray stop，qa_em.py 98–104 会打印目标，CW search_r1_like_qa_em.py 107–116 也有抽样打印。原始训练入口、真实评分和跟踪服务均未运行。真实训练前必须先解决日志保密、验证数据授权及作业隔离。未改这些上游算法。

## 作业证据

[Slurm 明细](CHECKS/slurm.psv)依次为作业号、名称、状态、耗时、退出码、分配资源。均为 4 CPU、18G，无 GPU 资源。228828、228840、228846、228848、228857 为新增功能前的失败测试。228841 纠正了 GiGPO 全对但步回报不同仍可有非零优势的错误测试预期。228850 发现第二次构建会通过旧链接写到本轮新建的源码副本，已按对应 Git blob 还原，改成原子替换并回归。228856 修正测试器提取类方法的范围。228851、228853 与最终 228859 复核固定源码、补丁和数值。最终 15 项单测通过，15 组输出回放一致。[逐项记录](CHECKS/tests.txt)只含合成测试状态。
