# 论文与固定提交的算法核对

下列差异不替研究者裁决。已有仓库的固定数值样例按对应源码运行，EG 样例按本次论文实现运行。代码行号均以补丁前为准。各库 A = verl/trainer/ppo/core_algos.py，T = verl/trainer/ppo/ray_trainer.py，Actor = verl/workers/actor/dp_actor.py。脚本名见[设置表](SETTINGS_DIFF.md)。

## 1. GRPO

使用 [CW 仓库的基线](https://github.com/zsxmwjz/CW-GRPO/tree/7c149aefbec844f5a374f6d0b3a0e09ac6b92994)，与 [CW 论文式 1、2、7](https://arxiv.org/html/2604.14267v2) 核对。

|原式|代码落点与结果|
|---|---|
|1 交互序列|verl/workers/rollout/sglang_rollout/sglang_rollout.py 1253,1334–1345 生成 response_loss_mask。工具观察不作为策略生成。Actor 426–475 消费 response_mask。|
|2 结果优势|T compute_advantage 247–258 → [A compute_grpo_outcome_advantage 320–384](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/trainer/ppo/core_algos.py#L320-L384)。逐条对 token 奖励求和，同 uid 减均值，除 torch.std 默认样本标准差加 1e−6。单样本均值置 0、标准差置 1。全同分且组大于一时优势为零。标量乘回答掩码。开关在 verl/trainer/config/ppo_trainer.yaml 81。|
|7 裁剪目标|A agg_loss 903–938、compute_policy_loss_vanilla 1019–1108，Actor 455–475。标准裁剪外还有负优势 dual clip 以及脚本中的独立 KL 项。|

终局评分走 verl/workers/reward_manager/naive.py 82–92 或 cw_grpo.py 89–114，verl/utils/reward_score/__init__.py 94–105 分派 searchR1_musique。search_r1_like_qa_em.py 66–128 的 compute_score 取答案段做归一 EM，无答案为零，命中但起始或结束标签多于 10 个仅给四分之一分。没有使用 F1。由此代码可能出现非二值结果，不能把后面的符号分支无条件等同于成功与失败。

## 2. CW-GRPO

[论文式 2–7](https://arxiv.org/html/2604.14267v2) 与 [T 260–305](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/trainer/ppo/ray_trainer.py#L260-L305)、[A 387–459](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/trainer/ppo/core_algos.py#L387-L459) 并列。

|原式|复核|
|---|---|
|1、2|verl/workers/rollout/sglang_rollout/utils.py 112–132 get_round_last_token_mask 从回答掩码的连续区间定轮末。A compute_cw_grpo_advantage 401–429 将 answer_reward 按式 2 标准化，切分同一掩码。|
|式 3 前的二值打分|T extract_judge_reward_tensor 183–195、compute_advantage 260–282 按轮末填入检索效用 u 与推理有效性 v，p=u×v。LLM 被要求输出二值，解析器不额外强制值域。|
|3 成功轮权重|论文对前 T−1 轮作 softmax。C23 传 gamma=100，T283–290 在 gamma≥10 时直接将整个 p 向量除以 max(总和,1e−6)。这里的 gamma 代表 α，不是回报折扣。有限分支才显式选前 T−1 轮。若末轮 p 非零会占分母。|
|4 失败轮权重|论文以 R=0 区分。A433–449 在原优势小于零时用 1/(T−1)，否则取打分权重。二值混合组的负优势对应失败。非二值分数或零方差时不能按结果字段机械等同。|
|5 缩放|A451–459 对前缀轮每个生成 token 乘 (T−1)c，末轮保留原优势。单轮直接保留。返回的 returns 没有跟着重分配。|
|6 守恒|非末轮权重和为一时满足。若全 p=0，论文有限 softmax 同分均匀，代码大 gamma 分支前缀权重全为零，正优势只留在末轮。末轮非零参与分母也可能破坏守恒。没有补均匀回退。|
|7 策略损失|与 §1 同一路径，未变更。|

[Judge 原文 22–93](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/workers/reward_manager/llm_judge.py#L22-L93) 的 JUDGE_PROMPT 字面量经 AST 解码后 5,113 字符，UTF-8 SHA-256 为 fbe2b1d81a477022e6cc5272b7499f01e8ac55ed5d1d20b4e235c44ff6419c7c。[回执](CHECKS/replay.json)另含源文件哈希。关注最新一轮检索与当前问题的关联、新信息以及推理是否有依据并有助于推进。原文件 19–20、96–144 的 llm_judge 使用 gpt-oss-120b，温度 0，用户侧是历史前缀。解析围栏 JSON，最多尝试三次，最终失败回零。未登录或调用 Judge。

[任务构造 cw_grpo.py 116–207](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/verl/workers/reward_manager/cw_grpo.py#L116-L207) 去掉 system 并将工具调用写入内容。设余下 L 条消息。只有 answer_reward>0 时创建 len(range(3,L+2,2)) = floor(L/2) 个任务。典型一条 user、T 条 assistant、T−1 条 tool 的成功轨迹为 T 个任务，含结尾，失败为零。多工具时按实际消息数算。C35 的 128 是线程上限。合成数据记录任务数，实际外部调用为零。

## 3. GiGPO

[论文式 1–9](https://arxiv.org/html/2505.10978v3) 对照 [gigpo/core_gigpo.py](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/gigpo/core_gigpo.py) 下记 I。G5–12,53–62 确认搜索问答每题 **5** 条，γ=.95，ω=1，两级均用 mean_std_norm。

|原式|实现|
|---|---|
|1、2、3|T345–359 调 I138–173 compute_gigpo_outcome_advantage。I174–241 episode_norm_reward 默认 compute_mean_std_cross_steps=True，同题按展开后的步行统计轨迹奖励。轨迹较长时可占更多行，与按每轨一次求矩的写法存在差异。|
|4、6|I72–85 are_similar，243–331 build_step_group。先按题，关闭相似时 to_hashable 完全相等。实际 G11–12 开启相似，覆盖函数默认 .95。按顺序匹配首个代表，SequenceMatcher.ratio() ≥ .9。与严格大于阈值、集合全对匹配或传递闭包均有区别。|
|5|I87–132 compute_step_discounted_returns 按 traj_uid 倒推 r+.95G，恢复原行序。T1111–1116,1203–1208,1232–1235 与 apply_invalid_action_penalty 200–220 另在非法动作行扣 .01，不能直接当成所有前置轮都折扣了该项。|
|7|I334–385 step_norm_reward 组内减均值，样本标准差加 1e−6。单元素步组减自身，分母按 1 加 ε，步优势为零。|
|8|I161–172 轨迹优势加 ω 倍步优势，广播到有效回答。全对但所需步数不同也可能有非零步优势。|
|9|A395–494 聚合和 compute_policy_loss 含 dual clip，Actor366–407 以回答掩码计算并加 KL。检索内容进入后续观察。|

agent_system/environments/env_manager.py 45–80,89–114 与 agent_system/multi_turn_rollout/rollout_loop.py 69–75,180 区分原始观察与包含历史的模型输入。agent_system/environments/env_package/search/third_party/skyrl_gym/envs/search/ 下 env.py 49–55,90 与 utils.py 65–98 使用归一 EM，agent_system/reward_manager/episode.py 72–79 及 verl/trainer/main_ppo.py 145–155 不按长度额外归一。

## 4. DeepRAG-RL

[主仓库 README 112](https://github.com/gxy-gxy/DeepRAG/blob/1665780b7b6317375d56e71c3ddc52d6f706c380/README.md#L112) 指向[强化学习仓库](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/tree/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5)。其 README 3、D40–92、T702,817–846 构成训练路径。实际数据脚本为 scripts/data_process/deeprag.py。这里核查 [附录 C.5](https://arxiv.org/html/2502.01142v2#A3.SS5) 的强化学习部分。

|论文分段|[qa_em.py compute_score_em 85–121](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/blob/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5/verl/utils/reward_score/qa_em.py#L85-L121)|
|---|---|
|正确 1−.1×min(5,n)|verl/trainer/main_ppo.py 25–27,68–80 将 prompt 和 response 一起解码。以最后一个短答案起标记之后、首个闭标记之前的内容做 EM。n 取整个字符串中 `Let's search` 出现次数减一，模板本身有一次。计数有效时公式相同，但文本匹配不核实工具是否执行。没有下界，零次出现且 EM 命中的合成反例得到 1.1。|
|错且格式正确 .1|未命中时只检查两个短答案标签都出现，不检查嵌套、先后和完整协议。|
|格式错误 0|未命中且缺任一标签给零。代码先做 EM，缺标签仍命中的边界不保证给零。|

A111–155 compute_grpo_outcome_advantage 使用同题样本标准差加 1e−6，广播到有效位置。A163–193 compute_policy_loss 按掩码求均值。search_r1/llm_agent/generation.py 145–160、T844–845,880–886 与 Actor238–269 屏蔽观察。该文件 61,405,425,516–526 原来走 BM25，改接 Wiki18 后保留 Context 排版。没有改变打分计数逻辑。

## 5. EG-GRPO

[论文 §3、表 1、附录 D](https://arxiv.org/html/2610.25269v1) 的本地实现见 [CODE/eg_recipe.py](CODE/eg_recipe.py)。[宿主补丁](PATCHES/CW-GRPO.patch) 添加奖励、优势与策略损失分派，[派生入口](PATCHES/EG-GRPO.patch) 单独保留。没有上游 EG 代码可供逐行复核。

|公式|eg_recipe.py 对应位置|
|---|---|
|1–3|沿用宿主多轮采样历史和动作掩码，apply 65–84 校验动作区间数与 T。|
|4、5|EvidenceProvider 6–9 只定义按题取证据清单、归因与结局接口。K 非零且同题固定。未构造真实证据清单。|
|6|first_turns 11–14 消费上游提供的最早支持引文，按引文编号映射到轮次，未支持留空。是否最早由证据提供方负责，未用文本猜测。|
|7|score 31–40 每轮前的状态仅含首次支持轮小于 t 的项目。正确收尾且不再调用工具时由 summary 标志指定专用哨兵。|
|8、9、10|35–41 取首次支持轮等于 t 的项目，步奖励为新增数除以 K。覆盖率先求和，格式罚另计。|
|11|z 16–20、score 47–54 按题标准化 outcome。|
|12|42–46 末轮格式错误或缺答由 malformed 表示，置 −1，仅保留在末轮。向前累加 .95 折扣时跳过该负项。|
|13|48–61 同题依次按精确集合、集合大小、全题所有步分组。前两级最小样本 M1 **论文未给**，本次提议 4，避免仅两三个步就锁定局部统计，未据数据调参。全题级至少 2。标准差自由度和零方差处理未给，本实现取样本标准差，同分置零。|
|14|62、65–84 轨迹优势加 .5 倍裁到 [−5,5] 的步优势。按连续决策段广播，非决策位为零。|
|15、16|policy_loss 101–末尾 以新旧 logprob 差取指数，取裁剪前后收益较小者，每轨有效 token 均值后再按轨平均。ε 用宿主值，原式没有额外 KL。|

reward 87–99 需要预先对齐的 eg_annotation，缺失即拒绝。超时和不可恢复工具失败在 score 中不进统计池，接入层要求更新前先排除这些样本，未做隐式填充。论文的 Qwen-Flash 判分及证据验证未调用。合成 first 数组只测算法，不来自 MuSiQue。

## 固定输入的复核办法

[UNIT_IO](UNIT_IO) 每个目录含 success、failure、mixed 各 8 条。rep 从 0 起，混合组偶数答对。轮次和检索次数、奖励、标签或状态、每轮优势都保存在 trajectories。轮数通常为 2、3、4 循环，DeepRAG 最后一条为 7 轮。每轮一个决策位，观察隔开。GiGPO 的 anchor_group 是簇首次出现的行号，failure 无重复状态。CW mixed 的 rep 0 零贡献，rep 6 末轮非零。DeepRAG 用合成短语控制计数。EG 各项索引从 0 起，轮次从 1 起。

[unit_io.py](CODE/unit_io.py) 和 [upstream.py](CODE/upstream.py) 先比对固定 Git 对象，抽取原函数体，略过注册装饰器与分布式导入。合成容器代替分布式数据对象，Judge 标签为固定输入。此验证覆盖函数路径，未运行完整训练器。[回放结果](CHECKS/replay.json)核对 15 组共 120 条、357 轮的完整 JSON 和有限数值。
