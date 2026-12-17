# 四种方法的独立核对

采用固定提交的更新路径。相同权重下能省一次读取，不足以证明可以换掉 PPO 分母。GiGPO 必须保留随行重算值，详见 [OLD_POLICY.md](OLD_POLICY.md)。

[逐项论文及固定版本源码核对表](https://github.com/slyfeness/ledgercredit-private-review/blob/ffeca6fded7ce77caa4fee967dc202b408838281/experiments/upgrade-v1-20261215/ALGO_AUDIT_V2/REPORT.md) 提供上游、运行行号和历史差异。本页覆盖后续改动，优先于旧表的运行配置。旧 EOS 口径的测速、内存和行为频率不能用作本次基准。

| 依据 | 集群路径或行为 | 核对结论 |
|---|---|---|
| [DeepSeekMath §4.1](https://arxiv.org/html/2402.03300v3) 与 CW 上游 examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_grpo.sh 28–71 | CW-GRPO/verl/workers/reward_manager/naive.py 76–107，verl/trainer/ppo/core_algos.py 320–384、1019–1104 | 使用 CW 仓库的搜索 GRPO 对照。组内样本标准差，生成位置参与，工具返回排除。按所选仓库用 token-mean、low_var_kl 0.001。不能将聚合口径直接等同于原论文的逐序列归一。 |
| [CW §3 式 2–6](https://arxiv.org/html/2604.14267v1) 与 7c149aef 的 cw_grpo.py 82–204 | CW-GRPO/verl/workers/reward_manager/cw_grpo.py、llm_judge.py 98–147，core_algos.py 410–459 | answer_reward>0 才调用 Judge，奇数长度的前缀含末轮。归一分母含末轮 p。成功且正优势时前缀 p 全零则前缀为零，最终轮保留原优势。按优势符号走分支。保留上游代码和 gamma=100。 |
| CW 的 system 工具 schema 与 Qwen3.5 chat template | 运行 sglang_rollout.py 228–234，cw_grpo.py 130–143，code/wire_hook.py 的 LoggedExecutor | Qwen3.5 用 XML 函数和参数格式，SGLang 选 qwen3_coder。Judge 看到的工具序列化沿用 CW 的 JSON。生成起始 think 标签属模板预填，CW 8 条全 40 轮均有结束标签、无起始标签。只在送 Judge 的消息副本还原预填，不改工具解析、采样 ID 或训练掩码。 |
| 上游 SearchTool 165、178，Gi env.search.topk | code/search_master.yaml，verl-agent/verl/trainer/config/ppo_trainer.yaml 307 | 两边检索默认均 3 篇。恢复 CW 超时 30 秒。保留各自的工具返回和 information 包装。GPU Flat 的半精度存储可能改变极接近的排序，不能仅凭 Flat 断言与 CPU 逐位相同。换出入比较同一 GPU 配置。 |
| [GiGPO §3](https://arxiv.org/html/2505.10978v3)，20bd331b 的 env_manager.py 和 search/projection.py 20–89 | verl-agent/agent_system/environments，gigpo/core_gigpo.py 87–167、174–243 | 每一行动步一行。首个 anchor 对应原始问题，其后为最近原始观测。相似度门槛 0.9。R 传播到所有步，cross_steps 默认 True，所有步参与 episode 统计。折扣 0.95、权重 1，无效行动在折扣后减 0.01。 |
| GiGPO examples/gigpo_trainer/run_search.sh 23–26、32–48、60–68 | 运行 rollout_loop.py、env_manager.py 45–115 | 输入 4096，left。4 步最多只有 3 段历史，不触发按 4 段丢弃，但仍可能触发 token 截断。观测历史不带之前的思考。按上游搜索优先规则对完整动作解码，不删思考。 |
| 两套 EM | CW search_r1_like_qa_em.py 23–49、66–128，Gi 搜索环境 Search-R1 计分文件，详见上表 | 归一和 EM 核心一致，整段奖励不等价。CW 训练数据 data_source=searchR1_nq，经 default_compute_score 分派，Gi 的 nq 数据走环境奖励。CW 只从末轮提取，Gi 取拼接历史最后一个答案，格式兜底也不同。不能统一替换成同一个计分器。 |
| [EG-GRPO v1 式 5–16、附录 A/D/F](https://arxiv.org/pdf/2610.25269v1) | CW-GRPO/verl/trainer/ppo/eg_recipe.py 11–20、21–63、65–113 | 没有固定上游实现可对比。首次支持和增量覆盖在 25–46，三级回退 47–63，末步 −1 不传至上一轮，SUMMARY STEP 用独立状态。权重 0.5、折扣 0.95、裁剪 5。按生成步展开，seq-mean-token-mean，无 KL。样本标准差、零方差返回零、无额外 eps 和 M1=4 是当前实现选择。 |
| EG 附录 A、F 与 §3.1 | 现有 eg_placeholder、eg_outcome.py 分别为占位及待接入代码 | 论文有 search 和 visit、证据匹配及结局两个判断。仅 search、有占位证据、迁移本地 Judge 的跑通结果不能作为正式复现。不可恢复工具失败和超时按文中排除，Judge 多次解析失败和单例回退细节未证明是论文规定。 |
 
## 独立复核后与建议不同之处

1. 4B 和 9B 本地目录均无 generation_config.json。tokenizer EOS 是 248046（im_end），文本模型配置 EOS 是 248044（endoftext）。SGLang ModelConfig 读到后者，跳过 tokenizer 初始化时没有自动合入前者。旧 CW 存档 516 轮均越过首个 im_end。GiGPO 历史 13 行末尾在 im_end 后出现的是 −1.0 占位 logprob，不能就此断定真实续写。两侧显式传两枚 ID，保留引擎原始结束 token。
2. 虚拟 micro=16 可保持官方 token 权重。把不满 mini 的分母从固定组数改成实际组数则会放大梯度。官方原脚本用 8 卡，每卡 mini 64 行分 4 组。本地四卡每卡 mini 128 行分 8 组。保留原计算公式。以 [CPU 夹具](CPU_MICRO.json) 验证了不同长度时的缩放，非真实训练结果。
3. adjust_batch 的补齐倍数由三种 micro 尺寸和并行度共同决定。仅复制函数但把三者改成 1，会改变复制行及优势。四卡按上游 16、32、32，逻辑倍数是 128，物理均为 1 则为 4。8 条无更新检查只用于验证引擎，不能据此声称正式训练优势等价。
4. 真实抽样以实际活动行计数，另记补行后进入重算的行。检查 A 比较采样引擎与旧策略。它不验证当前更新分母，也不单独证明 MTP 的完整分布等价。
