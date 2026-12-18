# 四种方法独立核对

以下 A–H 按当前运行代码和实际导出更新，文末保留此前判断及其适用时间。[逐项源码与论文表](../ALGO_AUDIT_V2/REPORT.md)保留公式和历史行号。

| 项 | 论文或官方实现 | 本地代码与实测 | 判断与证据 |
|---|---|---|---|
| CW Judge 温度 | [CW 7c149aef 第 136 行](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/workers/reward_manager/llm_judge.py#L130-L137) 指定 `temperature=0.0` | 本地 llm_judge.py 第 132–139 行的请求块与上游第 130–137 行逐字节一致。用户最终决定保留温度 0。CW Judge 继续使用本地 Qwen3.8-27B 开思考，沿用 D 解析及原重试规则。客户端只指定 `temperature=0.0`，不覆盖 top_p、top_k 或其他采样参数。 | 900 份同输入首答对照中，温度 0 与 Qwen 推荐参数组（温度 1.0）的解析率分别为 864/900（96.00%）和 850/900（94.44%），未闭合思考 1 和 4 份，四批评分跨度合计 1,443.73 和 1,542.68 秒。推荐组更慢，未采用。两组调度和缓存条件不同，耗时差不能单独归因于温度。 [核验记录](THREE_9B/CW_TRANSPORT.json) · [对照](THREE_9B/JUDGE_TEMP.md) |
| A 思考 | CW 7c149aef 的搜索脚本未关闭 Qwen3 思考。Judge 评估 latest think | code/judge_trace.py:7–8 在 Judge 消息副本补回起始标签，动作解析仍读原始生成。训练输入实测 CW 后续轮 598/598、EG 620/620 均带开启前缀 | [生成段统计](BATCH_CHECK_4B/THINK.json)。模型自己写得短，未发现模板提前关闭 |
| B 调用格式 | CW 的 SearchTool 提供 search(query_list)，cw_grpo.py:134–144 为 Judge 重建 JSON。EG 附录 A 使用 JSON | Qwen3.5 原生模板的 XML 函数及参数由 sglang_rollout.py:228–234、574、997 的 qwen3_coder 读取 | 接口按模型适配，CW 送 Judge 保留上游 JSON。EG 仍缺 visit，不能声称完全复现 |
| C 历史 | verl-agent 20bd331b 的 SearchEnvironmentManager、SearchMemory、search_projection | history_length=4、max_steps=4，第 4 步最多有 3 次历史。原生动作提取不剥离思考，历史存动作和检索信息 | [上游文件逐字节比对](GI_55536/UPSTREAM.json)。思考内的标签仍可能影响提取 |
| D 提示 | run_search.sh 采用 4,096 + left，单步 512 | 55,536 + error，单次 10,000。超限在发送前拦截 | 用户指定偏离。[配置和分布](GI_55536/PROMPTS.json)。没有原版零截断率的实测证明 |
| E 检索 | CW SearchTool 和 GiGPO env.search.topk 均为 3 | CW 走 tool response。GiGPO 保留 JSON 序列化及 information 包装，search.py:232。共用 Flat 检索 | [转义诊断](GI_PROMPT_DIAG/RETRIEVAL.md)。不改 Unicode 转义 |
| F 结局 | CW 的 search_r1_like_qa_em.py:23–49、66–128 与 GiGPO 的 skyrl_gym/envs/search/utils.py:22–79 | GRPO naive 与 CW 经 searchR1_nq 分派。GiGPO 环境对拼接历史取最后答案，episode 奖励在各步行归一 | 归一化和 EM 核心相同，答案提取范围及格式回退有别。不能互换 |
| G EG | [论文式 5–16 与附录 A、D、F](https://arxiv.org/html/2610.25269v1)，无官方仓库 | eg_recipe.py:16–63、65–113 实现首次支持、折扣 0.95、终点 −1 不反传、三级回退、权重 0.5、裁剪 5 和序列均值，无 KL。eg_edges.py:42–72、91–97 处理无效行和全局分母 | [真实批次和边界](BATCH_CHECK_4B/REPORT.md)。M1=4、样本标准差、eps=0 是实现选择。仅占位证据。实测批次结局 Judge 开思考，[后续两种 Judge 已关](EG_JUDGE_OFF/REPORT.md) |
| H 更新 | CW 原 32 题、mini 8、一次 epoch 为 4 次更新。GiGPO 上游按步行划 mini，不能从轨迹条数唯一推知更新次数 | 本地 GRPO、CW、EG 为 16 题、n=8、mini 8、epoch 1，完整有效批每步 2 次。GiGPO 两步均小于 512 行，每步一次。dp_actor.py:449–475、601 | 前三项按配置与有效批推导。GiGPO 以每卡实际分组记录核对。[两步计时](GI_55536/REPORT.md) |

当前 GiGPO 只补到四卡倍数，折扣后复制，每 16 行一个虚拟组，用实际组数作分母。此前保留固定分母的建议已由用户决定取代。4B 旧 WIRING_DUMP_V1 仅作历史对照。迁移后的检查 B 覆盖 [9B 两步实批](MASK_B/REPORT.md)（227951.2519），含 5 个复制行和 96 个无效行动行，锚点分组错配 0。迁移后的 4B 两步未留逐 token 张量。

## 以下为最初审计快照，配置更新以 A–H 为准

### 四种方法的独立核对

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
