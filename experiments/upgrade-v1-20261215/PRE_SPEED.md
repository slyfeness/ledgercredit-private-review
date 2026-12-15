# 第 3 步测速前检查

本轮只做 CPU 合成验证。CW 启动脚本拒绝缺少 Judge 地址的环境，检索服务可直接接收 GiGPO 的单个 query，独立 Judge 测速入口会从逐任务日志核算请求和回落。

|检查|结果|
|---|---|
|CW 启动脚本|未设置、空字符串或全空白均在任何初始化之前报错退出，退出码 78。显式填写时通过地址检查，随后仍由原 CPU 防启动保护以 64 退出。没有探测端口或访问服务。|
|GiGPO 单查询|冻结客户端 call_search_api 发送单个 query。旧服务要求 queries，返回 422。补丁将输入包装为单元素列表，保留 topk、评分和返回嵌套。原生 _passages2string 成功读取两篇合成文档。|
|服务端兼容|两条 queries 按顺序返回。关闭评分时，单条和批量均使用不带评分的文档组。缺字段、非字符串 query、两种字段同时出现均返回 422，不调用检索后端。|
|算法保护|[哈希](HASHES.md) 18 项一致，含 [search 的 17 个文件](ENV/search.sha256)。本次改动前后 llm_judge.py 全文件 SHA-256 一致，见[核验记录](ENV/pre-speed.json)。|

## 测速使用的入口

- 以本轮升级目录为根，在 `work/CW-GRPO/examples/sglang_multiturn/search_r1_like/` 使用已打补丁的 `run_qwen3-8b_search_multiturn_cw-grpo.sh` 和 `local_dense_retriever/retrieval_server.py`。服务启动参数沿用原配置。历史接口清单中的绝对路径仍指向旧版，不能直接用来启动升级版。
- [检索协议补丁](PATCHES/CW-GRPO-13-query.patch)只处理服务端。GiGPO 的独立依赖层补齐 gym 0.26.2 及 gym-notices 0.1.0。共享环境与原生客户端不变。
- [测试程序](CODE/test_pre_speed.py)使用 FastAPI TestClient、实际检索端点和合成后端。没有对真实索引、网络、模型或 GPU 做性能验证。早期作业 228996、228997 用于复现问题，228999 的 CW 两项通过，跨环境加载时缺少 gym。分环境复核作业见[记录](ENV/jobs.psv)。

## Judge 日志测试

|样例来源|任务总数|含重试的请求|请求失败|解析失败|解析成功|最终回落为零|
|---|---:|---:|---:|---:|---:|---:|
|合成响应|6|14|5|6|3|3|

包含正常得零、首次成功、重试成功、请求连续失败、解析连续失败和两类失败交替出现。额外测试覆盖漏记、重复 ID 以及独立批次成功得零。正式数据等获准测速后填入 [SPEED.md](SPEED.md)，并附当轮日志统计。
