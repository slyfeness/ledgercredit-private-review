# 强化学习阶段设置对照

四个方法共用 model.path 和 model.chat_template。只复现强化学习阶段，不各自做 SFT，不加载各自的旧检查点。以下保留各原入口参数和论文来源，以便区分统一起点与原设置。

P、C、G 代表下列固定脚本，E 代表 EG 论文。Y 和 T 分别表示各仓库的 verl/trainer/config/ppo_trainer.yaml 和 verl/trainer/ppo/ray_trainer.py。另见[算法对照](ALGO_CHECK.md)、[逐行索引](SCRIPT_DEFAULTS.md)及[实际入口核验](interfaces.json)。

- [P 普通 GRPO](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_grpo.sh) 与 [C CW-GRPO](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_cw-grpo.sh) 同库。A 和 R 分别是 verl/trainer/config/actor/actor.yaml 与 rollout/rollout.yaml。
- [G GiGPO](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/examples/gigpo_trainer/run_search.sh) 与[论文附录 E.1 搜索问答](https://arxiv.org/html/2505.10978v3#A5.SS1)。
- [E 论文附录 D](https://arxiv.org/html/2610.25269v1#A4)与 [EG 派生补丁](PATCHES/EG-GRPO.patch)。E 写“宿主”表示仅继承 P 的工程入口，论文未给这个数值，不作为论文设定。EG 无官方训练脚本。

两个底座默认 resume_mode=auto。CW 库 Y169、T902 和 GiGPO 库 Y273、T944 给出了字段和禁用分支。本轮为四个入口显式传 trainer.resume_mode=disable。原批量、组大小、学习率、奖励和归一化口径继续分开保留。

|项目|GRPO|CW-GRPO|GiGPO|EG-GRPO|
|---|---|---|---|---|
|本轮起点|统一初始模型|统一初始模型|统一初始模型|统一初始模型|
|原版起点，仅作出处记录|Qwen3-8B P16|同左 C16|Qwen2.5-7B-Instruct G28|SFT 后 4B/30B，E|
|学习率|1e-6 P35|1e-6 C37|1e-6 G29|1e-6 E|
|预热比例|.285 P36|.285 C38|.1 G30|未给，宿主 P36|
|每步题数 × 每题采样数|32 × 4 P28,52|32 × 4 C29,54|256 × 5 G5–7,21,61|32 × 8 E|
|mini / micro|8 / 每卡 1 P38–39|8 / 每卡 1 C40–41|512 / 每卡 16 G32–33|宿主 P38–39|
|训练上限|200 步 P71|200 步 C73|1 epoch G73，论文写 200 迭代|2 epoch E，无指定步数|
|每批 PPO 次数|1 A91|1 A91|1 Y64|宿主 A91|
|最大交互|10 助手轮 P57|10 助手轮 C59|4 步，历史 4 G60–62|宿主 P57|
|检索 top-k|3 SearchTool 178|3 同左|3 Y306–307|宿主 P|
|prompt / 回答 token|1,024 / 8,192 P29–30|1,024 / 8,192 C30–31|4,096 / 512 每步 G23–24|宿主 P29–30，论文未给两者拆法|
|引擎上下文|10,240 P47|10,240 C49|4,608 Y123，Vg143,195|论文 64k，入口按 65,536，E|
|长输入处理|过滤，error P31–32|过滤，error C32–33|过滤，左截 G25–26|宿主 P31–32|
|训练温度 / top-p / 采样 k|1 / 1 / −1 R11–17|同左|1 / 1 / −1 G 库 Y107–109|1 / .95 / 20，presence 1.1 E|
|KL|actor .001，low_var_kl，奖励不扣 P23–24,40–42|同左 C24–25,42–44|同左 G34–36,52|式15 未列单独 KL，派生入口关闭宿主额外项|
|裁剪 / 熵系数|.2，dual 3 / 0 A33–39,69 P43|同左 C45|.2，dual 3 / 0 Y52–56 G37|比例 ε 论文未给，宿主 .2，步优势另裁到 ±5，式14–16|
|奖励|归一 EM，标签异常有折减 P33，算法表 §1|同 EM，另用双二值分配 C34–35，§2|EM，非法动作 −.01 G50–51，§3|终局 Judge + 首次支持，末轮格式 −1，§4|
|提示模板|系统 + 用户前缀 + search 工具 P12，Pc34–66,78–118|同左 C12|初始与带历史两版 Pg16–38|宿主 P，原论文 SFT 轨迹模板未复现|
|损失归一化|有效 token 均值 A72|同左|token 均值 Y56|每轨决策 token 均值再平均，式15|
|组内标准差|除，Y81，§1|除，§2|两级均除 G10，§3|两级均除，式11,13|
|屏蔽检索返回|是，§1|是，§1|返回属下一观察，§3|决策掩码，§4|
|引擎 / TP / 配额|SGLang / 1 / .3 P49–51|同左 C51–53|vLLM / 1 / .6 G3,42–44|宿主 P49–51|
|GPU 数 / 保存、验证间隔|4 / 50、50 P67–70|4 / 50、50 C69–72|8 / 50、50 G68–72|16 H800 E，节点划分未给|

Pc = examples/data_preprocess/preprocess_search_r1_dataset.py。Pg = agent_system/environments/prompts/search.py。SearchTool 指 verl/tools/search_tool.py。Vg 指 verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py。

[CW 论文 §4.3](https://arxiv.org/html/2604.14267v2) 写 9,192，入口中提示加回答的预算之和为 9,216，模型长度上限为 10,240。三者分开保留。G 的 mini 大于题数是脚本原值。
