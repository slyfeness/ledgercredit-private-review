# 取消思考预算的核验

九条实际请求逐条与 Pilot-07 固定请求比对，均只删除 thinking_token_budget。请求体没有该字段，没有提供替代上限。服务启用思考并保留原解析器和结束序列。每条 max_tokens 等于 98304 减原模板输入 Token 数。另移除了客户端 1800 秒读取超时，以免先于上下文用尽而中断。服务启动参数不变。

## 安装环境

- vLLM 0.19.1 的 entrypoints/openai/chat_completion/protocol.py 第 183、519 行将预算默认设为 None 并传给 SamplingParams。sampling_params.py 第 288、313、354 行保留 None。v1/engine/input_processor.py 第 102 行只在预算非空时检查相应配置。
- v1/sample/logits_processor/builtin.py 第 494–503 行对非空预算创建追踪状态，无预算则移除该槽的状态。第 524–550 行无状态时原样返回 logits，只有受控的 in_end 状态会强制写入结束序列。
- 服务保留 reasoning_config 和 qwen3 解析器，用 /tokenize 在两个本地副本分别核对模板结尾为 [248068, 198] 及结束序列为 [248069, 271]。单独指定起止标记不会给无预算请求创建计数器。reasoning/qwen3_reasoning_parser.py 第 75–94 行处理响应中的思考边界。关闭 MTP，开启前缀缓存，未注入其他停止词。
- 模板默认 reasoning_effort 为 xhigh，生成前缀为 <code>&lt;think&gt;</code> 后接换行。保持原模板，不额外设置 effort。chat_template.jinja、模型配置与 tokenizer 配置未发现思考长度字段。启动沿用 --generation-config vllm，模型 generation_config.json 无额外生成长度限制，EOS 列表为 [248046, 248044]，不含思考结束标记 248069。

## 离线与现场复核

[CPU 自检](budget_probe.py)对每份基线请求分别构造带预算及删除预算的真实协议类、采样参数与预算处理器。先验证旧请求建立 8192 计数，再在同一槽加入新请求，9/9 的请求与采样预算均为 None，状态数为零，处理器未改动测试 logits。未加载模型，未发送推理请求。源码和模板指纹见[审计明细](BUDGET_PROBE.json)。

正式推理中有 7/9 条首个结束标记的零基偏移超过 8192。仅当无强制预算、生成序列中出现单一结束标记并且正文无额外思考标签时，将其记录为可确认的自主结束。原始结束原因与偏移逐条见 [COST.json](COST.json)。限制仅为总上下文，不保证模型一定生成正文。

|轨迹|输入|剩余生成空间|结束标记偏移|自主结束|终止原因|耗尽上下文|正文截断|正文缺失|
|---|---:|---:|---|---|---|---|---|---|
|new20c_06|4469|93835|[17182]|True|stop|False|False|False|
|new20c_13|4319|93985|[20369]|True|stop|False|False|False|
|new20c_18|4562|93742|[19006]|True|stop|False|False|False|
|new20c_19|4826|93478|[20700]|True|stop|False|False|False|
|new20c_09|3445|94859|[12901]|True|stop|False|False|False|
|new20c_05|2738|95566|[13140]|True|stop|False|False|False|
|new20c_01|2727|95577|[13369]|True|stop|False|False|False|
|new20c_02|2496|95808|[2436]|True|stop|False|False|False|
|new20c_15|2780|95524|[8045]|True|stop|False|False|False|
