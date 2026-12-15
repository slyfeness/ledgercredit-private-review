# LedgerCredit 与普通 GRPO 训练前盘点 · 2026-12-15

普通 GRPO 已有四卡 4B 更新记录，LedgerCredit 有分模块实现和 CPU 更新测试，但未找到从 M3 v1 输出接到真实 4B 更新的闭环，现有结果还不能比较训练效果。

| 对照准备项 | 盘点结果 |
|---|---|
| 普通 GRPO | SAGE 混合库运行封存至第 5 批，旧批次已清理。纯 Wiki-18 跑通采样和判分，未找到相同环境下后续更新记录 |
| 事件结算与训练 | M4–M7 有实现，生产计量参数、符号冲突和 M3 输入适配仍有缺口 |
| G=8 轨迹 | 四批共 146 个题组、1,168 份轨迹文件。只在 BC-Plus 和 DSW 的抽查轨迹中核到逐 token 采样概率 |
| Judge 成本 | NEW20C 历史批次折算，一次 M2 加一次 M3 约 64.21 秒/轨迹，平均生成 62,059 token。未含加载和单独拆需求 |
| 算力 | 现有 4B 更新脚本要求四进程，常驻 Judge 占四卡。实测最低卡数未找到 |

仅查既有文件、Git 对象和 Slurm 记录。没有重新训练、调用模型或检索服务、切换作业步、打开受限分片或重跑单测。下文“未找到”限于列出的路径、版本与运行记录。路径缩写按以下前缀展开。

~~~text
B = /file_storage01/home/weiyu/lanyi
H = /persist_data/home/weiyu/lanyi
L = B/projects/ledger-grpo-pilot
D = B/projects/deepsearch-world-pilot
R = B/projects/新实验/reports
T = H/sage_grpo_4b_1000_20261210
S = R/SAGE_GRPO_QWEN35_4B_1000_20261210
M = R/MUSIQUE_GRPO_QWEN35_4B_20261211
F = L/basic-framework-20261204
K = F/ledger-grpo/src/ledger_grpo/framework
V = L/ledgercredit-m2m3-v1-20261214/dist
C = C:/Users/24413/.codex
~~~

## 1. 训练入口与最后可核实的更新

| 路线 | 代码及证据 | 验证到哪一步 |
|---|---|---|
| 自有多轮生成、HF/FSDP 普通 GRPO | `T/train_all.sh:14–19,63`，`T/run_round.py:27–31,92–125` 调用 run_natural、fastpath 和 Wiki-18 E5。`T/grpo_update.py:114–146,157,188,325–355`，旧运行另见 `T/speedup_20261211/grpo_update.v2.py:103–132,143,160,293–313,384–403` | 有普通二元结果奖励基线。每题 8 条，p 为组内正确率，优势为 `(score−p)/(√(p(1−p))+1e−4)`。训练侧用 `exp(current−current.detach())`，整批前向后单次更新，不读取采样 logprob |
| 旧 Ledger-GRPO 运行 | `H/projects/ledger-grpo-pilot/TASK_CARD.md:1–10` 及 `source/20261111-sampler-grpo/src/ledger_grpo/` 下的 `sampler_grpo.py:49`、`native_turn_layout`（第 14 行）、`verl_adapter.py`、`verl_plugin.py:1–4` | 2026-11-11 的 `L/runs/pilot-182516/outcome/STATUS.json` 记录 committed、rank 0–3 返回、1 次优化器更新、检查点和快照均成功，另有 `ACTOR_PUBLICATION.json`。存在可选 verl hook，未找到该运行由 verl 主训练器执行的证据 |
| 12 月基本框架 | [固定代码](https://github.com/slyfeness/ledgercredit-private-review/tree/af43b81a735d55e3feb09db48870d1220e8ac272/基本框架) · [运行报告](https://github.com/slyfeness/ledgercredit-private-review/blob/af43b81a735d55e3feb09db48870d1220e8ac272/基本框架/REPORT.md#L17-L44) · [主分支盘点快照](https://github.com/slyfeness/ledgercredit-private-review/tree/7262a4103f319d8702d475645500180e8fc252b7/前期进度/基本框架) | 小 GRU 合成输入，CPU 真采样和 AdamW 更新 1 次，72 个生成 token，梯度范数 0.0158232，重载一致。报告明确未验收大模型多卡 |

**最近可核实的真实 4B 更新在 12 月 11 日。** `T/speedup_20261211/CHANGES.md:48–54,67–79,90–100,119–123` 记录第 1 批更新 1,656.72 秒，梯度范数 0.570299，第 5 批更新封存后暂停。`sacct -j 214928` 显示 `214928.77 | sage4b-grpo-fresh | 05:00:31 | CANCELLED by 1037`。未找到 25 批全部完成记录。`B/reports/sage4b-mixedcorpus-cleanup-20261211.3dZQv9/slurm-223456.log:1–3` 记录 17:29:18 UTC 删除核验，目标 `S/old_runs/mixedcorpus_20261211`。现有 Wiki-18 入口与旧混合库训练环境不同。未找到可直接复跑同一数据、检索环境、采样和损失口径的成对训练脚本。

## 2. M4–M7 代码、测试、接口

依据 [core.py](https://github.com/slyfeness/ledgercredit-private-review/blob/af43b81a735d55e3feb09db48870d1220e8ac272/基本框架/ledger-grpo/src/ledger_grpo/framework/core.py)、[training.py](https://github.com/slyfeness/ledgercredit-private-review/blob/af43b81a735d55e3feb09db48870d1220e8ac272/基本框架/ledger-grpo/src/ledger_grpo/framework/training.py)、[测试记录](https://github.com/slyfeness/ledgercredit-private-review/blob/af43b81a735d55e3feb09db48870d1220e8ac272/基本框架/TESTS.txt)。右列为 `F/TESTS.txt` 行号，70–72 行为 67 tests / OK。以下均未找到 M3 v1 到生产训练的接通记录。

| 模块 | 已实现的计算和边界 | 单测证据 |
|---|---|---|
| M4 P | `K/core.py:29–40,159–167`，按原需求 ID 分阶段只支付首次，P-ret 为 ρr/m，P-use 为 (1−ρr)/m，默认 ρr=0.5。候选不同不另增同一需求预算 | 2–3、6、24、28、33 |
| M4 E、O | 168–180 行，E 为 ψ×已核验损害 Dₑ。O 按同机会第 i 次支付 Bₑ×(1−γ)×γ^(i−1)，可用显式预算或确认份额，同步同机会去重 | 5、7、14、22、34 |
| M4 W | 181–196、215–218 行，固定步权每步一次，或按去重后的生成区间 token 和浪费子调用返回 token 乘 λ 再除资源分母。责任 r=E+O+δW，失败且存在 E/O 时默认 δ=0.1。效用用全轨原始 W 之和 | 14、18、35 |
| M5 | 207–241、315–317 行，进度取未排除候选中最高确认占比，末值补至 H=20 计算 J。U=Y−βn·N+g·J−Y·min(W,wmax)，N 表示未提交。默认 βn=0.2、g=0.3、wmax=0.2。留一优势为 Uᵢ 减同题其他样本均值 | 8、15、26、45–46 |
| M6 | 244–292、318 行，贡献与责任步间按权重分配，按生成长度换算，κ=3 封顶，记录弃置量。Final 保护，P+E/O 为混合，P+W 为贡献 | 4、10、18、21、40、42 |
| M7 | `K/core.py:109–116`，`K/training.py:15–35,51–68,86 起`、`K` 下 HFCausalAdapter 和 make_training（第 11、24 行）。原生 token 坐标和掩码，按 current 与 sampled 的 logprob 差计算裁剪 PPO，独立可选 KL，检查版本与旧概率 | 13、16、19、30–32、39、60 |

**第 6.3 节 的接收者规则有版本差异。** 本机 `C:/Users/24413/OneDrive/Desktop/实验方案.md:527–533` 提出了冲突问题。

- `C/credit-spec-v2-20261125/SPEC_v2.1.md:81–91` 与 `credit_v21.py:306–321,378–381` 按**优势符号**选接收者，正给贡献、负给责任、零不转移。`assign_roles:280–302` 用 Y 调节浪费权重。`test_credit_v21.py:17–45` 有分配及遗漏预算测试。[历史实现提交](https://github.com/slyfeness/ledgercredit-private-review/commit/fd8a0e1e7156f21a96b2aa0636cded9b178ff0af) 与本机上述文件分列，未认定文件逐字相同。
- 12 月 `K/core.py:66–72,250–270,318` 传入正确性和优势，先检查冲突。一致时按**结局**选接收者。成功负优势、失败正优势在生产中报错，identity 原样保留仅限显式 demo。E、O、W 策略和资源分母也没有统一的生产冻结值，见 `F/REPORT.md:40–44`。

**接口缺口。** [M3 v1 导出](https://github.com/slyfeness/ledgercredit-private-review/blob/7c8b622f3d78cda6fd8e41ab9fbb67f146bc2169/experiments/ledgercredit-m2m3-v1-20261214/ledgercredit/pipeline.py#L205-L223) 写出 EVENTS 和 MAPPED_OUTPUTS。`V/MAPPED_OUTPUTS/E2E-1/new20c_01.json` 事件字段含 original_cells、location.unit 等。`K/semantic.py:75–104` 和 `K/core.py:159–194,294–318` 还需要问题原文引文、事实 ID、候选绑定、已核验事件与真实步、责任依据和计量参数。未找到转换这些字段并通过生产校验的适配器。现有 E2E 两遍非法标签 1/2 行，未映射状态 0/6 行，见报告第 62–69 行。不能把缺失信息计为零。

## 3. 同题八采样的现存训练轨迹

按各目录 `trajectories/*__rep*/trajectory.json` 的文件名分题，在控制机统计文件数。BC-Plus 另核 `analysis-192078/trajectory_outcomes.csv`、SAGE 和 MuSiQue 另核 `ROLLOUTS.json` 的 question_id。四批均为 Qwen3.5-4B，样本文件的 metadata.model 和对应运行配置可交叉核实。每组有 8 份终态记录，包含截停、空输出等终止类型，不能据此认定每组有 8 次正式交卷或 8 份可直接入训的有效序列。

| 数据集 | 轨迹根目录，在其后接 `/trajectories/` | 分题计数 | 依据 |
|---|---|---:|---|
| BrowseComp-Plus | `L/probe_m1m2/round4_bcplus/run-191882` | 50×8=400 | 同目录 ACTOR_COMPLETE.json、config_manifest.json，上一层 analysis-192078/signal_summary.json 前 5 行，heldout_used=0，optimizer_steps=0 |
| DeepSearch-World | `D/pilot-4b-190085` | 16×8=128 | ACTOR_COMPLETE.json、config_manifest.json，`H/projects/deepsearch-world-pilot/TASK_CARD.md:5`，`D/dedup-183955/DEDUP_REPORT.json:76–83` |
| SAGE | `S/wiki18_e5_pilot_20261211/attempt-gpu/natural_sage_sci/SAGE` | 40×8=320 | attempt-gpu/PILOT_SUMMARY.json:2–28，`S/GENERATION_PROFILE.yaml:2–3`。15 题组内对错混合 |
| MuSiQue | `M/evidence_exists_v2/acceptance_batch01/natural_sage_sci/SAGE` | 40×8=320 | 上级实验 `M/evidence_exists_v2/ACCEPTANCE_RESULTS.json:12–34` 及 GENERATION_PROFILE.yaml:2–3。目录沿用 SAGE 名称。14 题组内对错混合，按 with_final 汇总有 11 题八条均带 final |

**原生字段与实际单条墙钟抽查。** 每批取按文件路径排序的首个 rep1，读取 `metadata.wall_seconds`、`rounds[].token_accounting.{prompt_token_ids,completion_token_ids}` 和 `rounds[].raw_response.choices[0].{token_ids,logprobs.content}`。下表为有返回轮次合计，未做全部文件逐 token 核验。

| 轨迹目录名 | 轮数 | 生成 ID 数 | 采样 logprob 条数 | 实际秒 |
|---|---:|---:|---:|---:|
| BC-Plus `1033__rep1` | 10 | 2,642 | 2,642 | 40.82 |
| DSW `0a14fcee39e370310f8e1310c095187da7a3c795d83d811f794817ec4123ecca__rep1` | 5 | 5,731 | 5,731 | 51.01 |
| SAGE `sage_train_1_04217__rep1` | 3 | 1,090 | null | 47.03 |
| MuSiQue `3hop1__107132_81195_59314__rep1` | 3 | 1,495 | null | 84.41 |

缺失 sampled logprob 的样本不能直接满足基本框架的旧概率校验。其余两批也未逐组验证策略快照绑定、掩码和逐 token 对齐。历史 9B 四数据集 200×8 目录在 `R/cleanup-natural9b-200x8-221375.log:2–3` 有 DELETION_VERIFIED，未纳入现存计数。

## 4. 训练与评测边界

| 数据集 | 可核验的训练与开发规模 | 排除范围和证据 |
|---|---|---|
| BC-Plus | 固定 train 664，另设 dev 的题数未找到。上表 50 题为其中子集 | **166 test 禁用**。`L/chain-v11-20261124-89561ca1/INPUT_MANIFEST.json:1`、`L/m3-bcpnew20-20261214/SPLIT_AUDIT.json:2–5`。split.json 的记录哈希为 `f2f49b77abd8a7c64c4f0640f6add75506afc58720a6888982df9873438ddf67`。`L/probe_m1m2/m1m2_impl/m2-v61-full-prep-192982/PREP.json` 记录 heldout_decoded=0 |
| SAGE | 4 个 train parquet 各 20,000 行，去重后可用总题数未找到。既有训练池 1,000 题，排除历史 200 题，另从这 200 题中留 100 题评估 | **所有 SAGE 评测分片和项目留出题禁用**。`S/CPU_READY.json:2–67`、`T/prepare.py:39–68`。8 万行不能当成 8 万独立题，项目留出 100 题也不代表官方分片总量 |
| DeepSearch-World | train.jsonl 477,917 行，train_v1.jsonl 235,478 行，去重并排除冲突和重合后 459,563 题，开发试跑 16 题。独立 dev 数未找到 | **377 held-out 禁用**。`D/dedup-183955/DEDUP_REPORT.json:1–30,49–50,74–83`，未将两个来源相加 |
| MuSiQue-Ans v1.0 | 官方 train 19,938、dev 2,417。3/4 跳分别 5,562、1,165，其中证据齐全 4,142、1,000。v2 训练池 1,000（792/208） | **官方 test 和 dev 抽出的 100 题评估集禁用**。`M/DATA_CARD.md:7–13`、`M/evidence_exists_v2/DATA_CARD.md:16–21,27,33–34`。未将其他 dev 题加入训练池 |
| SciCode | 旧脚本按题下子步骤选 200 个单元。可用独立 train/dev 题数未找到 | `H/natural9b_four_datasets_200x8_20261124/prepare.py:121–145`。本次不把历史评测子步骤计为训练题 |

上表只使用既有切分汇总、脚本与训练批次记录。项目开发或采样子集没有另外加进总量。未找到供这次两臂比较单独冻结、可直接使用的新评测名单。

## 5. 本地权重及检索环境

- `B/models/Qwen3.5-4B--851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` 有 2 个 safetensors 分片。`B/models/Qwen3.5-9B` 有 4 个。证据为目录下 `model*.safetensors` 清单，未加载权重。
- BC-Plus 的 `B/models/Qwen3-Embedding-8B` 有 4 个权重分片，`B/projects/新实验/assets/browsecomp-plus/indexes/qwen3-embedding-8b` 有 4 个 pkl 分片，`corpus/data` 在 browsecomp-plus 下有 7 个 parquet。`B/tokenizers/Qwen3-0.6B` 目录存在。`L/probe_m1m2/round4_bcplus/run-191882/phase10_retriever_adapted.py:19–40` 通过 FaissSearcher 加载。该次 `retriever/INDEX_ALIGNMENT_RESULT.json:2–11` 为 PASS，100,195 个文档、100,195 条向量、维度 4,096。`retriever/ready.json` 是作业 191882 的历史就绪记录。**当前可直接调用的在线端点未找到**，未起服务或发探测请求。
- SAGE、MuSiQue 已有纯 Wiki-18 E5 环境，`B/data/searchr1_wiki18_e5/{e5-base-v2,e5_Flat.index,wiki-18.jsonl}`。`T/speedup_20261211/CHANGES.md:116–123` 记录 21,015,324 个向量及 Top-3 服务，`T/run_round.py:27–31` 引用对应适配器。该环境与 BC-Plus Qwen 检索配置分开记录。

## 6. 历史墙钟和 token

[E2E 报告](https://github.com/slyfeness/ledgercredit-private-review/blob/7c8b622f3d78cda6fd8e41ab9fbb67f146bc2169/experiments/ledgercredit-m2m3-v1-20261214/REPORT.md#L20-L93) · [M2 成本](https://github.com/slyfeness/ledgercredit-private-review/blob/7c8b622f3d78cda6fd8e41ab9fbb67f146bc2169/experiments/ledgercredit-m2m3-v1-20261214/COST/m2.json) · [P20 报告](https://github.com/slyfeness/ledgercredit-private-review/blob/fb46a1bdd4f0f06d7c02c2fc94b43633f6b59a0b/experiments/m3-pilot-20-20261214/REPORT.md#L1-L36)。分母为本阶段实际处理的轨迹遍数。生成含思考和边界符。

| 记录 | 批量 | 墙钟秒 | 摊销秒/轨迹 | 输入总量 | 生成总量 | 每轨迹平均输入 / 生成 |
|---|---:|---:|---:|---:|---:|---:|
| E2E M2 一遍 | 20 轨迹、687 调用 | 401.34 | 20.07 | 832,238 | 855,568 | 41,611.9 / 42,778.4 |
| E2E M3 v1，P20.1 两遍 | 40 | 1,765.78 | 44.14 | 638,136 | 771,216 | 15,953.4 / 19,280.4 |
| 一次 M2 加一次 M3 折算 | 1 | — | **64.21** | — | — | **57,565.3 / 62,058.8** |
| 历史 P20，BCPNEW20 与 NEW20C 各两遍 | 80 | 1,130.05 | 14.13 | 426,468 | 1,451,356 | 5,330.9 / 18,142.0 |

- `V/COST/m2.json` 对 687 项 requests[].usage 求和。`V/REPORT.md:20–28,56,73–85` 记录 M2 有 5 个跳过位置、1 个结束标记异常。M3 每遍输入 319,068，两遍生成 369,990 和 401,226，思考合计 609,716、正文 161,402，单请求中位 520.93 秒。`V/config.json:19–24` 为 P20.1。
- 64.21 秒是 `401.34/20 + 1765.78/40` 的历史并发折算，不是单条端到端实测。两遍 M3 共用一遍 M2，另有 40 次自动拆需求与 M3 重叠 1,119.22 秒，未回填、不另加。按实际阶段墙钟相加为 2,167.12 秒，按 20 条原轨迹摊为 108.36 秒，含两遍 M3，未计服务切换。未找到同一配置下连续 4B 训练的 Judge 实测。
- `L/m3-pilot-20-20261214/METRICS/COST.json` 对 attempts 求和，P20 思考 1,175,663、正文 275,542，单请求中位 715.13 秒。P20 每副本 40 请求，E2E 每副本最多 10 请求，输入与提示词也不同，未用 P20 替代 E2E。
- **策略采样**的单条实测见第 3 节，仅四条示例。按既有 320 条并发批次折算，SAGE Wiki-18 活跃 259.87 秒、含启动 435.28 秒，每条摊 0.81 / 1.36 秒。MuSiQue v2 为 329.13 / 694.56 秒，每条摊 1.03 / 2.17 秒。证据为 `S/wiki18_e5_pilot_20261211/attempt-gpu/PILOT_SUMMARY.json:26–28` 和 `M/evidence_exists_v2/ACCEPTANCE_RESULTS.json:32–33`。全池单轨迹延迟中位数未找到。

## 7. 常驻作业和四卡分时

截至 2026-12-15T12:22:29Z，`squeue -h -j 214928 -o "%i %T %L %N"` 返回 `214928 RUNNING 2:32:35 gpu10`。`squeue -s -h -j 214928` 仅列 `214928.batch` 和 `214928.914`。`scontrol show job 214928` 给出 1 节点、24 CPU、384G 主存、4 GPU，EndTime 为 2026-12-15 14:55:04 UTC，即芝加哥 08:55:04。查询伴随分区权限提示，作业行和控制器时间字段可读。

- `L/ledgercredit-quick-20261215/resident/runtime/READY_MODELS_M2IND.json:2–19` 记录 .914 的两个副本就绪，Qwen3.8-27B，TP2。GPU_BEFORE.csv 记录 4 张 A800 80GB，属于启动前记录。`ledgercredit/serve_sep.sh:10,86–90` 使用 MTP 2 和双卡分配。未做在线探测。
- **现行脚本需整组分时。** `L/ledgercredit-quick-20261215/resident.sh:11–18` 和 `T/train_all.sh:14–19,63` 都独占 `B/reports/SHARED_GPU_RESIDENT/WORKLOAD_214928.lock`，训练另查计算进程为空。如以后获准切换，先让当前占用方完成、释放服务和锁，再让下一方核验空闲并独占四卡。训练含采样和更新，若中间需要常驻 Judge 评分，须另做交接，未找到现成的两方自动交接记录。本次未切换。
- **现有实现的要求为四卡，理论最低数未找到。** `T/speedup_20261211/grpo_update.v2.py:132,160` 和 `T/grpo_update.py:146,188` 均断言 world==4 并使用 FSDP。`214928.77` 与四个 rank 的记录证明四卡跑通过。`C:/Users/24413/OneDrive/Desktop/祝融算力集群_正确申请与启动手册.md:31–35` 给出申请上限和主存说明。未找到同等上下文、精度、优化器和模型下 1–3 卡训练的验收或排除证据。
