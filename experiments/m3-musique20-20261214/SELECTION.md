20 道题均在官方 train，和 100 题评估集重叠 0 道，答对 7、答错 7、未提交 6，三跳 14、四跳 6。

## 数据来源

2026-12-11 的 evidence_exists_v2 首批训练池验收。抽中轨迹的生成时间为 UTC 14:36:48 至 14:42:14。使用未经过本批训练更新的 Qwen/Qwen3.5-4B，开启思考。检索使用 Search-R1 纯 wiki-18，语料标识 wiki18_e5_searchr1，编码器 intfloat/e5-base-v2，PeterJinGo/wiki-18-e5-index，4 GPU FP16 分片 Flat 索引，原始查询直接取前三段。20 份原始轨迹中的配置指纹均与该批相同，未使用混合库。

- 根目录 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/MUSIQUE_GRPO_QWEN35_4B_20261211/evidence_exists_v2/
- 运行批次 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/MUSIQUE_GRPO_QWEN35_4B_20261211/evidence_exists_v2/acceptance_batch01/
- 策略模型修订 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a
- GENERATION_PROFILE.yaml SHA-256 9b0c1b58ba5b419e6bdd5dabe0b6b9c1e2a5c89a58a4625c1a2b95d32007ab98
- acceptance_batch01/ROLLOUTS.json SHA-256 95de493ad004399e3e678156356264e11b3166c160c385d556936ab3d7ee5a55
- acceptance_batch01/REWARDS.json SHA-256 bd917d19938ad8fd25050865bb5e80067dd55348b2aa9d430789afdac09685c6
- musique_wrong_answers.csv SHA-256 004171b6955d5269c95ea9cdf8065923291a5bce40a92046b7a02eff76a242a3

## 切分核对

对照训练池与评估集时只使用 ID 和切分索引。沿用 12 月 11 日的顺序、筛选标志和随机种子 20261211，从 QUESTION_EVIDENCE.json 的 ID 索引重建两张名单。训练池由 792 道三跳和 208 道四跳题组成，顺序与 TRAIN_ACTOR.json 的 1000 个 ID 完全一致。独立重建的 dev 评估名单中三跳 67、四跳 33。未打开评估题文、评估答案或任何测试分片。

官方 train 共 19,938 个唯一 ID，全部 1000 个池内 ID 均属于 train。入选 20/20 在官方 train 且属于池内首批，和评估名单交集为 0。仅对入选 ID 解析官方 train 的金标准和支持段落，逐题核对原题。下表后三项为内存中按源顺序或抽取顺序生成的 ID 清单，每行一个 ID，UTF-8，换行 LF，保留最后换行。未发布其他题的名单。

| 文件或清单 | SHA-256 |
|---|---|
| ../data/official/musique_ans_v1.0_train.jsonl | 83a75b1e11e4e9bb8f8308e72ac40ca617ae4431b3a0d955b61cab259248490a |
| QUESTION_EVIDENCE.json | 64fbf869d3cc86e4d78c81e0c5a74dbb2244ae0ceee02293196b7a2568ec4a42 |
| TRAIN_ACTOR.json | 0def093b6274353be53aadbba0f0a35a81f8eb87da0d1b818fa2fc0ddc7ba222 |
| /persist_data/home/weiyu/lanyi/musique_grpo_4b_20261211/evidence_exists_v2/select_manifests.py | 29c90528ff16a866d9b14ea352c62408c5bf01a0c121aa930e2664582809fd30 |
| 官方 train ID | 3b066b03f4c5e5dbe3568689fa4b4ebeada4e22269442938828e77a6c154605c |
| 训练池 1000 ID | a3c838ecf843e6d85c8f221d22f356429e17843a91b8f491a671ed073d4b22e4 |
| 评估集 100 ID | 0c8b5cd13fad7d7190fd4a66af543411d3852daf511129c50d9a0fd8d37682cc |

## 抽样范围与限制

12 月 11 日验收记录在 96 次已提交但判错的回答里提到约 4 道金标准或题面有噪声的题，并说明这类题八次全错。未找到逐题噪声 ID 清单。本次保守排除错答表中出现且 8 次均未答对的全部 15 道题，未把它们全部认定为噪声。这个做法会一并排除一些难题，无法逐个核对当时登记的约 4 道题。抽样结果不代表整个训练池的结局分布。

首批 40 题，每题 8 条，共 320 条。为保证至少有 3 次实际检索，门槛仅计 search，不把提交计入门槛。满足门槛的有 37 题 233 条。结合上述排除条件后剩 22 题 141 条，其中四跳 6 题。按既有终止和判分记录分层，未提交优先分出，已提交按原 reward 分为答对和答错。

| 结局 | 首批轨迹 | 可选轨迹 | 可选题数（跨层可重复） | 抽取 |
|---|---:|---:|---:|---:|
| 答对 | 110 | 67 | 18 | 7 |
| 答错 | 96 | 24 | 10 | 7 |
| 未提交 | 114 | 50 | 12 | 6 |

[抽样程序](select_msq20.py) 只依赖 Python 标准库和已授权的源文件读取权限。种子 20261214。依次按答对、答错、未提交抽取，每次从未选题中等概率抽一道，再在该题同层合格轨迹中随机选一条。整组未达配额或四跳不足 6 题就重新抽，随机数流不重置。第 2387 次整组抽样满足全部配额，无需跨层补位。用同一个随机数流打乱入选组后依次编号。抽样期间程序不打开轨迹正文。

## 总表

搜索 180 次，提交 14 次，合计 194 次工具调用。共有 197 轮生成，3 轮含并行搜索。思考 token 共 97,097，按原始记录的 reasoning_field_retokenized_tokens 逐轮求和，属于重分词计数。rep 是原批次内的重复编号。

| 编号 | MuSiQue ID | rep | 跳数 | 结局 | 搜索 | 工具调用 | 思考 token | 终止原因 |
|---|---|---:|---:|---|---:|---:|---:|---|
| MSQ20_01 | 4hop3__819350_387027_61746_716149 | 4 | 4 | 答错 | 10 | 11 | 9,715 | MODEL_SUBMIT_STOP |
| MSQ20_02 | 3hop1__630162_691163_39849 | 6 | 3 | 未提交 | 20 | 20 | 1,854 | UNEXECUTED_TOOL_PROTOCOL_STOP |
| MSQ20_03 | 3hop1__858454_10446_20649 | 4 | 3 | 答对 | 6 | 7 | 1,861 | MODEL_SUBMIT_STOP |
| MSQ20_04 | 3hop1__33102_42691_217606 | 2 | 3 | 答错 | 6 | 7 | 6,636 | MODEL_SUBMIT_STOP |
| MSQ20_05 | 3hop1__71241_56765_148411 | 2 | 3 | 未提交 | 16 | 16 | 20,215 | GENERATION_LENGTH_STOP |
| MSQ20_06 | 3hop1__72459_31714_69700 | 1 | 3 | 答错 | 16 | 17 | 10,198 | MODEL_SUBMIT_STOP |
| MSQ20_07 | 3hop1__615885_623201_357168 | 2 | 3 | 答对 | 8 | 9 | 1,808 | MODEL_SUBMIT_STOP |
| MSQ20_08 | 4hop1__293974_423084_449353_4906 | 7 | 4 | 答对 | 5 | 6 | 946 | MODEL_SUBMIT_STOP |
| MSQ20_09 | 4hop1__161632_221169_833580_61459 | 5 | 4 | 答对 | 3 | 4 | 2,350 | MODEL_SUBMIT_STOP |
| MSQ20_10 | 3hop1__711513_50519_820681 | 3 | 3 | 答对 | 3 | 4 | 566 | MODEL_SUBMIT_STOP |
| MSQ20_11 | 3hop1__45467_158589_157932 | 5 | 3 | 答错 | 6 | 7 | 2,589 | MODEL_SUBMIT_STOP |
| MSQ20_12 | 3hop1__626635_830682_68600 | 5 | 3 | 未提交 | 20 | 20 | 2,087 | UNEXECUTED_TOOL_PROTOCOL_STOP |
| MSQ20_13 | 3hop1__129482_43666_426514 | 7 | 3 | 未提交 | 8 | 8 | 11,420 | GENERATION_LENGTH_STOP |
| MSQ20_14 | 3hop1__700212_144587_56749 | 3 | 3 | 答错 | 6 | 7 | 799 | MODEL_SUBMIT_STOP |
| MSQ20_15 | 4hop3__332923_46089_61674_1952 | 6 | 4 | 未提交 | 11 | 11 | 15,112 | GENERATION_LENGTH_STOP |
| MSQ20_16 | 4hop1__88111_52584_71250_135051 | 5 | 4 | 答对 | 3 | 4 | 901 | MODEL_SUBMIT_STOP |
| MSQ20_17 | 3hop1__456999_71250_135051 | 7 | 3 | 答错 | 3 | 4 | 422 | MODEL_SUBMIT_STOP |
| MSQ20_18 | 3hop2__304183_79453_66325 | 3 | 3 | 答错 | 3 | 4 | 455 | MODEL_SUBMIT_STOP |
| MSQ20_19 | 3hop1__25551_84298_53741 | 4 | 3 | 未提交 | 20 | 20 | 6,003 | UNEXECUTED_TOOL_PROTOCOL_STOP |
| MSQ20_20 | 4hop1__104531_10079_503957_720028 | 3 | 4 | 答对 | 7 | 8 | 1,160 | MODEL_SUBMIT_STOP |

## 交付核验

- [完整轨迹](trajectories/) 逐文件与 ROLLOUTS.json 的 SHA-256 相同，保留系统提示、模型原始响应和完整历史。
- [可读轨迹](trajectories_readable/) 用 R 标出生成轮，用 e 标出实际调用序号。并行搜索分别列出查询和返回，只有实际生成后才出现下一段思考。180 次返回均按调用 ID 与下一轮实际可见消息逐字核对。提交回执单列。未提交中 3 条为生成写满，3 条为工具协议终止，均保留末尾生成。
- [金标准](gold/MSQ20_gold.jsonl) 单独提供答案、别名、官方分解、支持段落、跳数和本条结局。未做新的模型调用或轨迹质量判定。
- [GPT 标注说明](GPT_标注说明.md) 和 [M3 判定标准](M3判定标准_v0.2-final.md) 原样保留。[文件清单](SHA256SUMS.txt) 覆盖除自身以外的全部文件。
