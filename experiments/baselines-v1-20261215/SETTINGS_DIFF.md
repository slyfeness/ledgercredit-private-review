# 五种方法与 LedgerCredit 的设置差异

五种方法保留各自的批量、采样、奖励及归一化口径。下表是训练入口的静态解析，本轮没有训练结果。[逐行参数索引](SCRIPT_DEFAULTS.md)列出四个原脚本和 EG 派生脚本的显式赋值，包括环境、路径、验证、日志、保存、并行与卸载参数。

## 如何核查

下文 P、C、G、D 是原版脚本，数字是源行号。下列链接固定到实际检出的提交。算法函数和文件全名见 [ALGO_CHECK](ALGO_CHECK.md)。每种方法的 YAML 都指该仓库内的版本。

- [P 普通 GRPO](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_grpo.sh) 与 [C CW-GRPO](https://github.com/zsxmwjz/CW-GRPO/blob/7c149aefbec844f5a374f6d0b3a0e09ac6b92994/examples/sglang_multiturn/search_r1_like/run_qwen3-8b_search_multiturn_cw-grpo.sh) 同库。A 和 R 分别是 verl/trainer/config/actor/actor.yaml 与 rollout/rollout.yaml。
- [G GiGPO](https://github.com/langfengQ/verl-agent/blob/20bd331bdbc9026a5668e11362178e10ab7400c8/examples/gigpo_trainer/run_search.sh) 与[论文附录 E.1 搜索问答](https://arxiv.org/html/2505.10978v3#A5.SS1)。
- [D DeepRAG-RL](https://github.com/gxy-gxy/Search-R1-for-DeepRAG/blob/bbf47bbd8ce60b8cc683195b135fa0bcc79847b5/scripts/nq_hotpotqa/v0.2/train_deeprag_grpo.sh)。各库 Y 指 verl/trainer/config/ppo_trainer.yaml，T 指 verl/trainer/ppo/ray_trainer.py。
- [E 论文附录 D](https://arxiv.org/html/2610.25269v1#A4)与 [EG 派生补丁](PATCHES/EG-GRPO.patch)。E 写“宿主”表示仅继承 P 的工程入口，论文未给这个数值，不作为论文设定。EG 无官方训练脚本。
- L 为集群 /file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/basic-framework-20261204/ledger-grpo/src/ledger_grpo/framework/core.py，LT 为同级 training.py。H 为 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/MUSIQUE_GRPO_QWEN35_4B_20261211/GENERATION_PROFILE.yaml，只有历史采样意义。未找到五方统一对照的 LedgerCredit 正式训练配置。下表“未定”表示这些文件中未找到正式设置。

|项目|GRPO|CW-GRPO|GiGPO|DeepRAG-RL|EG-GRPO|LedgerCredit|
|---|---|---|---|---|---|---|
|原策略入口|Qwen3-8B P16|同左 C16|Qwen2.5-7B-Instruct G28|Llama SFT D21,53|SFT 后 4B/30B，E|历史 4B H4|
|学习率|1e-6 P35|1e-6 C37|1e-6 G29|1e-6 D56|1e-6 E|1e-6 L42|
|预热比例|.285 P36|.285 C38|.1 G30|.285 D57|未给，宿主 P36|未定|
|每步题数 × 每题采样数|32 × 4 P28,52|32 × 4 C29,54|256 × 5 G5–7,21,61|32 × 8 D45,73|32 × 8 E|题数未定，G=8 L30|
|mini / micro|8 / 每卡 1 P38–39|8 / 每卡 1 C40–41|512 / 每卡 16 G32–33|32 / 8，非每卡字段 D59–60|宿主 P38–39|未定|
|训练上限|200 步 P71|200 步 C73|1 epoch G73，论文写 200 迭代|15 epoch 和 1,005 步 D86–87，T869–878|2 epoch E，无指定步数|未定|
|每批 PPO 次数|1 A91|1 A91|1 Y64|1 Y39|宿主 A91|未定|
|最大交互|10 助手轮 P57|10 助手轮 C59|4 步，历史 4 G60–62|8 轮，另有未完成时最后一次禁搜生成 D90，generation.py 259,327,369–371|宿主 P57|L31 的 20 为进度视野，历史调用上限 100 H56|
|检索 top-k|3 SearchTool 178|3 同左|3 Y306–307|3 D92|宿主 P|历史 3 H73|
|prompt / 回答 token|1,024 / 8,192 P29–30|1,024 / 8,192 C30–31|4,096 / 512 每步 G23–24|4,096 / 4,096，起始 2,048，观察 4,096 D47–50|宿主 P29–30，论文未给两者拆法|历史单次生成 10,000 H55|
|引擎上下文|10,240 P47|10,240 C49|4,608 Y123，Vg143,195|8,192 Vd99|论文 64k，入口按 65,536，E|历史 65,536 H53|
|长输入处理|过滤，error P31–32|过滤，error C32–33|过滤，左截 G25–26|滚动窗口 generation.py 259–327|宿主 P31–32|未定|
|训练温度 / top-p / 采样 k|1 / 1 / −1 R11–17|同左|1 / 1 / −1 G 库 Y107–109|1 / .95 / −1 D74，Y69–71|1 / .95 / 20，presence 1.1 E|历史 1 / .8 / 0 H58–60|
|KL|actor .001，low_var_kl，奖励不扣 P23–24,40–42|同左 C24–25,42–44|同左 G34–36,52|actor .001 low_var_kl D58,70–71，T817–822|式15 未列单独 KL，派生入口关闭宿主额外项|LT15–34 默认系数 0，可配置|
|裁剪 / 熵系数|.2，dual 3 / 0 A33–39,69 P43|同左 C45|.2，dual 3 / 0 Y52–56 G37|.2 / .001 Y34–35|比例 ε 论文未给，宿主 .2，步优势另裁到 ±5，式14–16|.2 L41，熵未定|
|奖励|归一 EM，标签异常有折减 P33，算法表 §1|同 EM，另用双二值分配 C34–35，§2|EM，非法动作 −.01 G50–51，§3|EM 加检索惩罚，格式分 .1，§4|终局 Judge + 首次支持，末轮格式 −1，§5|Y−.2N+.3J−Y·min(W,.2) L227–235,316|
|提示模板|系统 + 用户前缀 + search 工具 P12，Pc34–66,78–118|同左 C12|初始与带历史两版 Pg16–38|Follow up 与 Intermediate answer Pd26–44,64–87|宿主 P，原论文 SFT 轨迹模板未复现|本轮训练模板未定|
|损失归一化|有效 token 均值 A72|同左|token 均值 Y56|mask 均值 core_algos.py 187–193|每轨决策 token 均值再平均，式15|固定分母 512 L43，LT15–36,101|
|组内标准差|除，Y81，§1|除，§2|两级均除 G10，§3|除，core_algos.py 143–153|两级均除，式11,13|留一差值，不除 L237–243|
|屏蔽检索返回|是，§1|是，§1|返回属下一观察，§3|是，D75，T844–845,880–886|决策掩码，§5|按调用方 mask，LT15–36，未实测|
|引擎 / TP / 配额|SGLang / 1 / .3 P49–51|同左 C51–53|vLLM / 1 / .6 G3,42–44|vLLM / 4 / .6 D65–67|宿主 P49–51|本轮未定|
|GPU 数 / 保存、验证间隔|4 / 50、50 P67–70|4 / 50、50 C69–72|8 / 50、50 G68–72|8 / 10、−1 D80–83|16 H800 E，节点划分未给|未定|

Pc = examples/data_preprocess/preprocess_search_r1_dataset.py。Pg = agent_system/environments/prompts/search.py。Pd = scripts/data_process/deeprag.py。SearchTool 在 verl/tools/search_tool.py。Vg 和 Vd 分别是 verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py 与同目录 vllm_rollout.py。

[CW 论文 §4.3](https://arxiv.org/html/2604.14267v2) 写 9,192，入口中提示加回答的预算之和为 9,216，模型长度上限为 10,240。三者分开保留。G 的 mini 大于题数是脚本原值。D 即使 test_freq 为 −1，T873–876 仍有终轮验证分支。本轮没有授权验证数据，适配入口不回退到原始验证集。

本地部署只替换策略路径、训练数据及检索后端。没有把固定输入单测的 8 条轨迹写回原训练分组。EG 继承项、论文与仓库冲突、原版上游版本缺口均保留待决，详见 [兼容性](COMPAT.md)。
