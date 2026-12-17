# ALGO_AUDIT_V2

确认 GiGPO 已有接线批次中至少两次把思考里的标签抽成动作。CW 4B 的另一个完整诊断批复放确认，43 个未知工具调用中有 34 个来自思考段。CW 4B、9B 默认日志确认 reasoning parser 关闭，其 58 个未知调用缺逐次来源。另发现 CW 上游的硬权重分母和全零处理与论文公式存在可影响更新的边界差异，EG-GRPO 目前只具备占位证据通路。

## 核对口径

逐条核对了四篇论文原文、两份固定上游 Git 对象及 GPU 实际使用的集群树。下表中的实际路径相对于 /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/upgrade-v1-20261215/gpu-go2-fix2/，CW 与 Gi 的上游路径相对于各自的仓库根目录。术语 R 表示整条轨迹的结局分。所有速度数据仍是两步工程测试。12-15 统一设置为正式训练每步 16 题、每题 8 条、总计 100 步，本次没有启动 100 步训练。

论文 HTML 在祝融无代理直连均返回 HTTP 200，抓取 URL 与内容摘要见 [PAPER_ACCESS.tsv](PAPER_ACCESS.tsv) 和 [PAPER_SHA256.txt](PAPER_SHA256.txt)。EG-GRPO 按论文和本地重实现核对，论文未提供官方仓库。EG 论文使用的两个 Qwen3 型号明确是 Thinking-2507，不能把四篇原论文概括成全部关闭思考。 [DeepSeekMath](https://arxiv.org/html/2402.03300v3) · [CW-GRPO](https://arxiv.org/html/2604.14267v1) · [GiGPO](https://arxiv.org/html/2505.10978v3) · [EG-GRPO](https://arxiv.org/html/2610.25269v1)

## GRPO

| 论文原文定位 | 上游仓库文件和行号 | 实际运行文件和行号 | 一致性与训练影响 |
| --- | --- | --- | --- |
| DeepSeekMath §4.1.2，末尾结局分；CW 论文 §3.1 搜索 EM | CW 7c149aef，verl/workers/reward_manager/naive.py:76–107，verl/utils/reward_score/search_r1_like_qa_em.py:23–49、66–128 | work/CW-GRPO/verl/workers/reward_manager/naive.py:76–107、verl/utils/reward_score/search_r1_like_qa_em.py:23–49、66–128 | DeepSeekMath 的学习型数学评分替换为搜索基线的规则 EM。末条消息最后一对完整小写 answer 标签，答案去冠词、标点、空白差和大小写后比别名，放在最后有效响应 token。无标签为 0；答对但任一类 answer 标签超过 10 个时分数降到 0.25。没有 GiGPO 的 −0.01 无效动作罚分。思考含完整标签仍可能影响 EM。 |
| DeepSeekMath §4.1.2，组均值及标准差 | CW 的 verl/trainer/ppo/core_algos.py:320–384 | work/CW-GRPO/verl/trainer/ppo/core_algos.py:320–384 | 先对每条的 token 奖励求和，按 uid 分组。样本 std 使用 PyTorch 默认 correction=1，加 1e−6。单样本均值 0、std 1，保留约 R。多样本同分组中心化后为 0。论文未指定这些边界。 |
| DeepSeekMath §4.1.2 和式 (3)，生成 token 优势广播 | CW 的 verl/trainer/ppo/ray_trainer.py:246–261，verl/workers/rollout/sglang_rollout/sglang_rollout.py | work/CW-GRPO/verl/trainer/ppo/ray_trainer.py:249–262、1143–1154；verl/workers/rollout/schemas.py 的 add_assistant_message 与 add_tool_response | 优势只铺到有效采样 token。实际 Qwen3.5 入口按每次引擎返回的原生 ID 记录 assistant；工具返回及轮次边界的模板 token 不计 loss。相邻作者轮的界线由角色和采样记录决定。 |
| DeepSeekMath 式 (3)–(4)，CW §4.3.2 | CW 的 verl/trainer/ppo/core_algos.py:903–938、1019–1104、1569–1608；搜索 GRPO 启动脚本:37–43 | work/CW-GRPO/verl/trainer/ppo/core_algos.py:903–938、1022–1108、1572–1609；verl/workers/actor/dp_actor.py:475–536 | 当前 clip=0.2、负优势 dual-clip=3，概率比的 log 差先限幅；熵系数 0，KL 在 actor loss 中用 low_var_kl、系数 0.001，训练用 token-mean。DeepSeekMath 式 (3) 按输出长度归一再求轨迹平均，且其 §4.2 的 KL 为 0.04。双 clip 和聚合并非论文原式，当前为锁定的 Search-R1/CW 基线做法。 |
| DeepSeekMath §4.2，CW §4.3、表 1 | CW 的 examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_grpo.sh:20–71；默认继承见 verl/trainer/config | cases/CW-GRPO-base-4B/attempt-1/RESOLVED_CONFIG.yaml:7–9、42–66、105、168–217、309–310、538；code/configure.py | 搜索脚本用 lr=1e−6、warmup ratio=0.285、PPO epoch=1、grad clip=1，保留。原 CW 搜索脚本 32×4、200 步，DeepSeekMath 论文则是另一套数学训练配置。重放为 16×8、2 步，对应正式训练 16×8、100 步。mini-batch 配置 8，4 卡归一后每卡 16 条轨迹，每整批 2 次 actor optimizer step，见 fsdp_workers.py:235–253。 |
| CW §4.3 的多轮搜索环境 | CW 的上述 GRPO 启动脚本:50–61 | cases/CW-GRPO-base-4B/attempt-1/RESOLVED_CONFIG.yaml:168–220，work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py 的 rollout 循环 | 温度 1、top_p 1、top_k −1、presence 0、frequency 0、repetition 1。最多 10 个 assistant 轮。沿用搜索和答案协议，input role 的模板来自本地 Qwen3.5，完整多轮历史受 65,536 上下文约束。到长度或 EOS/停止且无合法工具、超轮数时结束。每次最多生成 10,000，工具响应配置上限 256。这些与论文模型、模板和长度不同，直接影响采样轨迹。 |

## CW-GRPO

| 论文原文定位 | 上游仓库文件和行号 | 实际运行文件和行号 | 一致性与训练影响 |
| --- | --- | --- | --- |
| §3.1、式 (2)，结局 EM | CW 的 verl/workers/reward_manager/cw_grpo.py:82–114；search_r1_like_qa_em.py:23–49、66–128 | work/CW-GRPO/verl/workers/reward_manager/cw_grpo.py:82–114；verl/utils/reward_score/search_r1_like_qa_em.py:23–49、66–128 | 与仓库同一评分。取最后一条消息的最后一对完整 answer 标签，正规化比别名，写最后有效响应 token。答对但标签数超过 10 时 R=0.25，没有 Gi 的独立动作罚分。 |
| 式 (2)，组内标准化 | CW 的 verl/trainer/ppo/core_algos.py:320–384、402–404 | work/CW-GRPO/verl/trainer/ppo/core_algos.py:320–384、402–404 | 用同一 GRPO 归一化。样本 std（correction=1）、eps 1e−6、单样本均值 0 / std 1。仓库保留。 |
| §3.3，p = 检索新颖有效 × 推理正确 | CW 的 verl/workers/reward_manager/cw_grpo.py:116–204；llm_judge.py:26–147 | work/CW-GRPO/verl/workers/reward_manager/cw_grpo.py:116–204；llm_judge.py:26–147 | R>0 时才提交 Judge，成功含 0.25。每个任务用交替消息的前缀切片，Python range(3, len(messages)+2, 2) 可包含最后答案前缀；失败跳过请求，保留零结果。正常空 Judge、格式出错重试失败或执行异常也可落 0。实际更换本地 Qwen3.8-27B，论文用 GPT-oss-120B，p 本身可能不同。 |
| 式 (3)–(6)，前缀归一、末轮保持 | CW 的 verl/trainer/ppo/ray_trainer.py:271–290；core_algos.py:410–459 | work/CW-GRPO/verl/trainer/ppo/ray_trainer.py:274–305；core_algos.py:410–459 | 有限 sharpness 分支只在前缀 softmax。实际 gamma=100 走硬权重，把整条检索 × 推理张量求和，分母含末轮 p（若非零）。最后一轮自身 A=原 A，前缀只消费自己 p。末轮 p 非零可让前缀总权重低于 1。论文式 (3) 分母只含前缀。成功且前缀全为零时，正 A 的前缀全为零（分母下限 1e−6），论文有限 α 的均匀结果在 α→∞ 时仍均匀。负 A 的前缀则均匀保留原 A。 |
| 式 (4)–(5)，失败轨迹均匀 | CW 的 core_algos.py:438–459 | work/CW-GRPO/verl/trainer/ppo/core_algos.py:438–459 和 ray_trainer.py:266–305 | 本地分支按归一化 A 的符号而非显式按 R=0/1。二值 EM 的非退化组中通常方向一致。格式惩罚产生 0.25，成功轨迹也可能是负 A；同分组 A=0 后权重不影响更新。 |
| 式 (5)、(7)，轮次掩码和目标 | CW 的 core_algos.py:410–459、903–938、1019–1104；ray_trainer.py:181–205；搜索 CW 启动脚本:42–45 | work/CW-GRPO/verl/trainer/ppo/core_algos.py:410–459、903–938、1022–1108；ray_trainer.py:181–205、274–307；verl/workers/actor/dp_actor.py:475–536 | 连续 response_mask=1 定义 assistant token 段；工具返回不进 loss。round_last_token_mask 将 p 落在轮末，再广播。当前 PPO clip 0.2、负优势 dual clip 3、low_var_kl 0.001、熵 0、token-mean。与固定仓库一致，论文式 (7) 未列实现中的双 clip 和数值限幅。 |
| §4.3 和表 1 | CW 的 examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_cw-grpo.sh:20–73 | code/configure.py；think10k-cpu/evidence/CONFIG/CW-GRPO.argv（运行器上一级）；work/CW-GRPO/verl/workers/fsdp_workers.py:235–253 | 32×4 改 16×8、正式 100 步为 12-15 统一决定。mini 8、PPO epoch=1、lr 1e−6、warmup .285、grad clip 1 保留。4 卡每卡 mini 16 条，2 卡旁置 Judge 时每卡 mini 32 条，两种硬件的全局 mini 都为 64，128 条为两次 actor 更新。正式测速只跑两步。 |
| §4.3 的采样、工具和最大轮数 | 同上脚本:52–65，原 SGLang rollout 的 function parser 入口 :938 | work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py:228–235、570–577、976–1027；code/search_tool.yaml | 温度 1 / top_p 1 / top_k −1 / presence、frequency 0 / repetition 1；历史为多轮完整消息，模板切到本地 Qwen3.5，最多 10 assistant 轮、单次 10,000、总上限 65,536。原生 stop、长度及无能执行的工具后停止。默认两批实跑日志均显示 reasoning_parser=None，原独立 Python 工具 parser 接收整体 assistant 文本；STANDING_FIX 后只送思考结束后的正文，详见证据表。 |

## GiGPO

| 论文原文定位 | 上游仓库文件和行号 | 实际运行文件和行号 | 一致性与训练影响 |
| --- | --- | --- | --- |
| §3–4.1，搜索结局和 episode 分 | Gi 的 agent_system/environments/env_package/search/third_party/skyrl_gym/envs/search/env.py:49–67、89–95，utils.py:22–96；agent_system/reward_manager/episode.py:50–79 | work/verl-agent 下同路径，同范围 | 搜索步骤奖励 0；抽取有效 answer 结束，EM 对正规化后的别名给 1，否则 0。EpisodeRewardManager 没开长度归一，在每个活跃 step 的最后有效响应 token 写同一个 R。随后可对无效步扣分，写入后的 tensor 不保证各步相同。 |
| 式 (2)–(3)，episode 相对优势 | Gi 的 gigpo/core_gigpo.py:174–240 | work/verl-agent/gigpo/core_gigpo.py:174–240 | 同一 query uid 池中的所有步行均参与均值和样本 std。调用使用默认 compute_mean_std_cross_steps=True。128 行接线批中，此口径重算最终优势最大差为 0，每轨只取首行的口径最大差为 2.24880；相同 R 在未扣罚时给各步同一 episode A，扣罚后各行自身的减均值计算可能不同。mean_std_norm 开启，样本 std、eps 1e−6，episode 单样本均值 0/std 1。 |
| 式 (4)–(8)，锚点、折扣和两级聚合 | Gi 的 agent_system/environments/env_manager.py:45–110、rollout_loop.py:75、180；gigpo/core_gigpo.py:72–170、243–321、355–384 | work/verl-agent 下同路径，同范围；cases/GiGPO-4B/attempt-1/RESOLVED_CONFIG.yaml:230–250 | anchor_obs 是当前行动之前的一次环境观测，首步为初始观测，后续为上一次返回。送模型的 text 另拼历史，读取上限 4 步。按题内对锚点聚组；实际 similarity=true、SequenceMatcher≥0.90，按先到代表做贪心归组，允许合并非完全相同文本。γ=.95，ω=1，step 样本 std+1e−6，单例 step 用自身均值得 0。论文式 (4) 用同一环境状态，近似分组是原脚本设置，可改变 step 归一化池。 |
| §4.2、附录 D，动作产生和惩罚 | Gi 的 search/projection.py:20–89，verl/trainer/ppo/ray_trainer.py:200–224 | work/verl-agent/agent_system/environments/env_package/search/projection.py:20–89，verl/trainer/ppo/ray_trainer.py:200–224、1112–1117、1219–1226 | 原 parser 先裁第一个结束块，优先找首个完整 search，其次 answer；有效性计数看原输入全文。无效步在该行最后响应 token 减 .01；同一行的 step_rewards 也减 .01，此时折扣 G 已算完，因此这笔罚分不向前折扣回传。程序复放发现思考干扰，已按 STANDING_FIX 在解析入口修复，parser 和罚分函数保持逐字节一致。 |
| 式 (8)–(9)，mask 和损失 | Gi 的 verl/trainer/ppo/core_algos.py:395–493、615–645；agent_system/multi_turn_rollout/rollout_loop.py:348–386 | work/verl-agent/verl/trainer/ppo/core_algos.py:395–493、615–645；verl/workers/actor/dp_actor.py 的 update_policy；rollout_loop.py:348–386 | 一行是一段当前生成，之前的信息为输入观测。step A 与 episode A 依响应 mask 广播，工具返回不计 loss。clip=.2，负优势 dual clip 3，low_var_kl=.001，熵 0，token-mean。式 (9) 表达对动作/步平均，代码沿用原仓库 token 口径。 |
| §5.1/5.3、附录 E.1，搜索脚本配置 | Gi 的 examples/gigpo_trainer/run_search.sh:6–7、21–72 | cases/GiGPO-4B/attempt-1/RESOLVED_CONFIG.yaml:10、45–80、107–141、246–248、256、297–308；work/verl-agent/verl/workers/fsdp_workers.py:150–160 | 官方搜索脚本 256×group 5，现已实核 train_batch_size=16、env.rollout.n=8，回执 128 条轨迹。vLLM 内部 n=1，环境层扩为 8。mini 512 step 行、4 卡每卡 128；该 352 行批若均分每卡 88 行，为 1 个实际 mini，微批 1 时固定 accumulation 分母仍按配置 128。原脚本 mini 沿用，batch 缩小改变了每个更新可见样本数。PPO epoch 1、grad clip 1、lr 1e−6、warmup .1。正式共享 100 步，本次两步。 |
| §5.1/5.3 和附录 E，观测提示及停止 | 同上脚本:43–62，agent_system/environments/env_manager.py:45–110 | cases/GiGPO-4B/attempt-1/RESOLVED_CONFIG.yaml:107–141、297–308；work/verl-agent/agent_system/multi_turn_rollout/rollout_loop.py:132–172、348–388 | 温度 1、top_p 1、top_k −1，未设置 presence/frequency，repetition 默认 1。保持 4 步和 history=4，搜索模板拼入近期观测与动作，外层改用 Qwen3.5 chat template。单步 10,000，最长输入栏 55,536，总上下文 65,536。停止为答案、环境 done、步数上限或引擎 EOS/长度；超长初始或后续 prompt 的 truncation 仍为 error。 |

## EG-GRPO

| 论文原文定位 | 上游仓库文件和行号 | 实际运行文件和行号 | 一致性与训练影响 |
| --- | --- | --- | --- |
| §2.2、式 (5)–(6)，原子证据与首次支持 | 未公开实现 | work/CW-GRPO/verl/trainer/ppo/eg_recipe.py:6–14；code/fast_final_hooks.py 的 eg_placeholder | 论文用真实训练问题的原子 claim 与编号引文，Qwen-Flash 判最早支持。本地真实证据来源未定。PLACEHOLDER 用两个虚构 ID，首个真实工具返回后为第一个虚构 ID 提供机械占位，第 2 个始终不支持。只验证接口，不构成论文证据监督。 |
| 式 (7)–(10)，累积状态、增量和覆盖 | 未公开实现 | work/CW-GRPO/verl/trainer/ppo/eg_recipe.py:25–50 | first<t 的 claim 构成状态，first=t 的条数除 K，覆盖率为覆写终点格式罚之前的增量和。K≤0 抛错；未验证最早引文时不能给正式结果。 |
| §3.1 特殊情形，结局分和格式 | 未公开实现 | work/CW-GRPO/verl/trainer/ppo/eg_recipe.py:27–30、37–46、87–99；code/fast_final_hooks.py | 论文用 outcome Judge，最后缺答或格式错时 step terminal −1。实现要求 provider 明确给 outcome、malformed、summary 等；timeout/tool_failure 由上游隔离，否则训练入口报错。PLACEHOLDER 只用原生 CW EM 提供 outcome，malformed 固定 False，summary 未提供，故未覆盖这些真实标注分支。outcome 放最后一个决策 mask token。 |
| 式 (11)，结局归一 | 未公开实现 | work/CW-GRPO/verl/trainer/ppo/eg_recipe.py:16–20、47–54 | Python statistics.stdev 是样本标准差，无额外 eps，std=0 返回 0，少于 2 抛错。论文写 std，没有指定无偏或有偏、epsilon、零分母或单例规则。这些是本地实现选择。 |
| 式 (12)，终点 −1 的隔离及 SUMMARY_STEP | 未公开实现 | work/CW-GRPO/verl/trainer/ppo/eg_recipe.py:32–46 | γ=.95。终点保留 −1，逆序递推在倒数第二步跳过吸收终点负分，其余正常计算，落实公式正文要求。SUMMARY_STEP 只替换状态，不强制 reward；没有新增支持时按式 (9) 为 0，若给定 first=T 则仍可正。论文未单独给 SUMMARY_STEP 常数奖励。 |
| 式 (13)–(14)，三级回退 | 未公开实现 | work/CW-GRPO/verl/trainer/ppo/eg_recipe.py:21–22、47–63 | 顺序为同题同集合、同题同大小、同题全体；M1=4 是本地默认，论文表仅指定前两层使用 M1，未写数值。第三级最少 2。step 用同样 stdev 和零方差规则，剪裁 ±5、乘 .5 再与轨迹 A 相加，符合附录 D 给定的 .5/.95/5。 |
| 式 (15)–(16)，mask、PPO 和聚合 | 未公开实现 | work/CW-GRPO/verl/trainer/ppo/eg_recipe.py:65–85、101–112；verl/trainer/ppo/ray_trainer.py 的 EG 分支；think10k-cpu/evidence/CONFIG/EG-GRPO.argv:21–22 | 只在原生 mask=1 的 assistant 决策 token 广播该轮优势，连续段起点做轮索引，工具与非采样边界不参与。按每条决策均值再对轨迹均值，clip=.2，熵 0，actor KL 关，拒绝额外 IS 权重。数学部分与式 (15)–(16) 相符，provider 的真实标注仍缺失。 |
| §4.1、附录 D，模型、采样与训练形状 | 未公开实现 | work/CW-GRPO/eg_recipe.sh；think10k-cpu/evidence/CONFIG/EG-GRPO.argv；code/configure.py | 论文 Qwen3-Thinking 从 SFT 后开始 RL，32×8、2 epochs，lr 1e−6、64k、温度 1 / top_p .95 / top_k 20 / presence 1.1。实际遵守用户同一初始权重、仅 RL、16×8 / 100 步；测速 2 步。mini 8、PPO epoch 1、grad clip 1、warmup .285 继承 CW 启动模板，论文未指定这些值。保留 EG 配置原采样值，频率默认 0，repetition 默认 1。CPU 实例化发觉升级版 RolloutConfig 未声明 presence_penalty，会拒绝 Hydra 传入的 1.1，已补齐字段，默认 0.0 保持 CW/GRPO 原行为；运行走 CW 的本地搜索和 10 个 assistant 轮，单次 10,000 与总 65,536。论文用 search/visit 在线工具，本地只用 wiki18 E5，输入分布和过程奖励均不同。 |

## 接入变动怎样影响训练

| 论文原文定位 | 上游仓库文件和行号 | 实际运行文件和行号 | 一致性与训练影响 |
| --- | --- | --- | --- |
| 各论文的 rollout 模型/上下文 | CW 两搜索脚本:25–59；Gi 搜索脚本:18–61；EG 附录 D | code/configure.py，think10k-cpu/evidence/CONFIG/*，各 RESOLVED_CONFIG.yaml | 新模型、思考模板打开、每次 10,000、上下文 65,536、训练集和 wiki18 E5 改变可采样的轨迹与奖励分布，未重写各算法公式。CW 10 轮和 Gi 4 步保留；未执行 UNIFY_OURS。 |
| 算法公式与 padding 无关 | CW 两搜索脚本:37、39；Gi 搜索脚本:31；EG 本地原入口/PATCHES/CW-GRPO-11-EG-GRPO-padded.patch | work/*/verl/workers/fsdp_workers.py 与 actor/dp_actor.py；code/fast_pad_ops.py、fast_packing.py | 四个原入口均打开 use_remove_padding。本轮恢复因接入 Qwen3.5 临时关掉的原设置，微批每次只有一条序列。位置、生成 ID、旧策略 Δlogp 做检查 A。用户已取消动态微批，未启用跨序列拼包。 |
| 同样有效 token 的模型条件 | transformers 5.5.1 modeling_qwen3_5.py:198；CW 上游 SGLang rollout 的三轴响应构造 | proof/CW-POSPAD.patch、proof/POSPAD_SHA.md、proof/ORIGINAL_PADMASK.sha256 | PADMASK 将微批为 1 时的左 pad 也置零，CW-POSPAD 将响应三轴位置改为和响应 ID/mask 一样右补齐，两者修复错误的有效 token 输入。对旧错误实跑的梯度可变，目标算法不变。Gi 的响应原先方向一致。 |
| 训练目标所需采样 ID 和 logprob | CW 的 verl/workers/rollout/schemas.py、sglang_rollout.py；Gi 的 vllm_rollout_spmd.py | work/CW-GRPO/verl/workers/rollout/schemas.py、sampled_rollout_audit.py；work/verl-agent/verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py | 兼容 Message 对象和 thinking 模板增量。非生成片段由模板差量计算，保留原生采样 ID，轮次掩码排除工具和边界。记录采样 logprob 且旧策略单独重算，修复先前将模板重编码 token 当作采样 token 的风险。 |
| 公式对 logits 的逐 token 运算 | CW、Gi 的 verl/workers/actor/dp_actor.py 原实现 | code/logit_tiles.py；两树 actor/dp_actor.py 词表投影后分块 | 沿序列切块，单个 token 的完整词表参与 log-softmax，工具掩码、权重和 loss 聚合不变。同精度不同 kernel 的数值尾差由检查 A 观测。 |
| CW §4.3.1，Gi 的搜索环境 | CW 原 local_dense_retriever、Gi 原 SearchEnv 的单 query 协议 | code/retrieve.py、retrieve_gpu.py、services.sh、search_tool.yaml | 服务端同时支持原生单 query / 批 queries。GPU Flat 和 CPU Flat 均为精确检索，同索引同度量；同分或浮点舍入的次序可能不同，不能据此宣称每条训练数据相同。检索环境从原数据切到批准的统一语料。 |
| 论文搜索动作和格式约束 | CW 上游 SGLang rollout 解析分支；Gi 原 search/projection.py | work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py:982–1027；work/verl-agent/agent_system/multi_turn_rollout/rollout_loop.py:363–371、code/go2_thinking_boundary.py | CW 未注册名沿无可执行工具路径，可使轨迹提前停，具体次数见下表。Gi 和 CW 都只将最后一个结束标记后的文字送原 parser，缺标记视为无动作。原采样文本、ID、token 监督和罚分规则保持原样；动作修正确实能改变环境返回与奖励。 |
| 原脚本调试选项 | 两个 CW 启动脚本均第 20 行 | code/run_case.sh 与 OBSERVATIONS.json 的作业 227951 实测 | CUDA_LAUNCH_BLOCKING=1 在上游原脚本存在。此次直接运行 Hydra，没有继承该前缀。从当前实际作业的 runner 与 worker 共 6 个进程读取该变量，均未设置，没有可归因的独立移除提速。 |
| 工程升级和冻结算法 | 见固定上游提交 | proof/HASHES.md；原升级产物的 PATCHES/，FIX_CPU_V1、FIX_CPU_V2 和 THINK10K_CPU | 引擎、Transformers/torch、缓存路径、GPU worker 资源、Judge URL fail-fast、临时 Judge 进程清理及协议是接口改动。没有改写 18 个保护对象。接口能影响实际样本、计分输入、吞吐和可用显存。 |

## 思考进入动作解析的实测

| 样本 | 可核实覆盖与结果 | 限制 |
| --- | --- | --- |
| GiGPO 4B 默认 | 128 条轨迹、352 轮，生成 ID 1,172,820 个。采样后旧策略重算 OOM。 | 当时回执没有动作原文或逐轮有效性。该批有效率、思考触发的无效数、抽取落在结束标记前的次数均为未找到。 |
| GiGPO 已有 WIRING_DUMP_V1 | 32 条轨迹、128 轮。冻结 parser 复放与已记有效性 128/128 一致；原有效 21/128（16.41%）。19 个输入有结束标记，109 个没有标记，且这 109 个都达到该接线批的 512 token 上限。2 个思考段含标签，2 个抽取块落在思考内，1 个在只看正文后由无效变有效。 | 这是独立的小批，不能当成默认 352 轮。按 STANDING_FIX 的完整边界规则回放后有效 13/128，10 轮的有效性发生变化；变化包含 8 个原有效但无结束标记的截断轮。 |
| CW 4B 默认 | 4 个副本日志均为 reasoning_parser=None，未知 56/2580（2.17%），日志警告也数到 56。 | 该批逐个 parser 输入、位置、未知调用之间的关联没有保存。不能分配思考段比例。 |
| CW 9B 默认 | 4 个副本日志均为 reasoning_parser=None，未知 2/1404（0.14%），日志警告也数到 2。 | 同上。 |
| CW 4B 独立 GPU_GO2_DIAG 采样 | 原生 token 重解码，用实际 qwen3_coder parser 及 search schema，128/128 条轨迹的调用数和未知数与存档一致。516 轮共 2754 个被识别调用，其中 43 个未知；有 34 个未知、2494 个已知调用可从结束标记前单独抽出。仅解析正文后剩 228 个调用，其中 9 个未知，314 轮的调用名列表改变。 | 这是另一个有完整原生 token 存档的批次，不能给 56/2580 或 2/1404 的默认批次逐次归属。 [CW_DIAG_REPLAY.json](CW_DIAG_REPLAY.json) |

原始统计只附聚合与位置凭据，见 [OBSERVATIONS.json](OBSERVATIONS.json)。这些数字来自真实计算或已有回执，不以程序格式或格式成功率替代行为质量。GiGPO 和 CW 修正只改变送给动作 parser 的文本，原生采样 token、loss mask 来源、原 parser、工具名单、EM、罚分及优势代码均保留。CW 把思考前缀接回原始消息记录，避免丢失 Judge 所需的思考。修复后可能发出较少真实搜索并走出不同轨迹，旧测速不能直接把墙钟差归因给去空白。CPU 已用 128 行和 516 轮两批复放验证，GPU 检查 A 随受影响组重测记录。

上游 CW 在末轮 p 非零或成功前缀全零时与论文的式 (3)–(6) 有可核验差异。EG 的真实 claim provider、真实 outcome Judge 与论文监督仍未接入。两点都没有改成其他算法或计分口径。

THINK_HOLD 已撤回思考段过滤。新增的机械统计、自有 vLLM 解析路径和修正数据见 [THINK_HOLD](../SPEED_V2/THINK_HOLD/REPORT.md)。
