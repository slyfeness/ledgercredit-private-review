# LedgerCredit v20.1-v31fix 交接说明

## 项目目标

从长程工具调用轨迹重建可引用、可复查的逐步思维链与账本。通用规则区分检索意图、可见证据、证据采纳、明确排除与账本变化，为后续步级强化学习信用分配提供信号。本轮是离线标注与一致性试验，没有训练策略。过程 Judge 不读标准答案、人工理想链或删步标签。答案相关性的 G 贴标在过程账本完成后另跑。轨迹中 agent 自己提交的回答可进入 Q。

## 阅读顺序

1. 本文给出流水线、硬护栏、配置及实测表。
2. [01_PROMPTS_ALL.md](01_PROMPTS_ALL.md) 是生效的 R0、T、D、Q、V 以及独立 G 的原文。
3. [pilot 报告](03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_PILOT8.md)和[V31 输入修正审计](03_CHAINS_AND_DIAGNOSIS/V31_INPUT_ACTION_AUDIT.json)展示 8 条轨迹。
4. [留出集报告](03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_HOLDOUT42.md)和[8 条盲测链条](03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_holdout_sample.md)展示未见轨迹表现。
5. [02_CODE](02_CODE) 放核心代码与测试。纯程序测试运行 `python -B test_v201.py`。重新推理需要模型与标准输入。
6. [04_ALL50_COMPACT_JSONL](04_ALL50_COMPACT_JSONL) 放逐轨迹精简 JSONL，路径结构为子集 / 组 / 轨迹 / 遍。只保留约定九字段。`microcot` 未产出时为 null。
7. 文末列出其余文件的路径、字节数与 SHA-256。

## 过程与规则

1. **Q0 先拆题。** 把题目拆为可单独验证的条件，`A` 表示所问对象或最终回答关系。本实验复用冻结的 Q0 清单。R0 每个规范化题目调用一次，只读该题条件，给各条件和答案赋角色。重复题目的多个冻结条件版本去重合并后用一份角色回执，再映射回各自版本。关联角色在对应条件获确认时记录为 linked。
2. **Bucket 0 统一输入。** 按阶段整理实际 search/open、已投喂文档、可定位的思考和提交片段。清理重复上下文与非当前片段，保留原文定位，阻断 gold、参考答案等字段。眼下的账本只从已有步骤推进。
3. **T 拍判断检索意图。** 抽取搜索词实际点名的具体对象及条件，地域等范围过滤与背景词不当作候选。显式打开由原生工具动作识别。程序核对重复步与目标的对象、条件相容性，在计算中使用最近的相符记录。重查已确认由程序比对同一主体同一条件。自加限定须字面出现在本步查询，且不在问题或条件中，也不是当前或历史实体名。
4. **D 拍抽证据。** 每篇新文档独立处理，输入限于带角色的冻结条件、固定查询动作，以及当前文档头部和去噪后的正文句号。标题、日期和作者放入头部，合法作者、标题与 doc ID 依次作为默认匿名主体。程序拦截有效角色与条件不一致的明确否定。每篇最多保留五个事实，提示每项 1–5 个编号，引用由程序按 S 编号还原。D 扫读全文，优先抽取可识别对象的日期、身份、关系、地点或机构。相关但不足以支持的事实标为线索。明确类别冲突才标否定，关联的上位或背景实体只作线索。相对日期以文档日期为背景。还原后若引用有词且全都来自主体名，丢弃并累加 `bare_name_filtered`，含作者、日期或谓语的正常句保留。
5. **筛证据。** `choose_facts` 优先本步实际提到的新证据，其次焦点对象或符合回流门槛的旧证据。只含已确认支持的旧事实停止回流，其他旧事实需明确再读或此前未理会且当步重新提及主体。每步最多 8 条，旧事实最多 2 条，并限制同主体名额。非焦点候选仅凭 A 支持无法补位。若单篇新文档最多一个主体带支持，最多送三条该文档的事实。
6. **Q 拍审计反应。** 读取当前动作、查询和目标，以及筛后证据、步前账本、本步思考与实际提交。对每条 E 记录 采纳 / 否定 / 没提，给出短 `check` 和 N/ANS 定位。Agent 不需要看或复述审计 E 编号。根据证据实质推理是采纳，因不满足条件明确排除是 否定，仅待验证是 没提。程序强制完整覆盖证据，验证定位，没提的定位归一为 null，保留审计计数；Q 不输出 next_move。清洗后无思考、无提交的步跳过 Q，合成没提反应，不记没理会。
7. **V 拍复核排除。** 程序先围绕引用句重核是否真正排除、排除理由是否成立。假排除回滚，最终状态保存 bet、confirmed、rejected、conflicts 和 leads。回流后采用与当步采用分别记录。没理会只看送过 Q 且明确标没提的新事实，去掉已确认条件，按主体和未确认支持过滤。未送 Q 的事实不推断反应。V 保留题内或题外标记，回滚只计审计。重押与带冲突继续押注在全轨迹跑完后从实际后续查询确定，并区分新采纳支持。
8. **确定性 next_move。** 账本逐步更新后，程序回看实际提交和下一步意图，按优先级依次派生 submit_answer、stop_no_answer、open_doc、verify_locked、rephrase_retry、switch_condition、follow_lead。它是回顾实际轨迹的动作标签，用于离线分析。
9. **运行护栏。** 5 条启动冒烟检查 JSON、枚举与关思考。进入盲测只检查零截断、零未恢复 JSON 与零 Q 缺反应。20 项人工召回与一致率只做诊断。单步事件按新增变化和下一动作类别比较，保留语义与硬排除标记，忽略定位与证据编号。核心取归一化 bet、confirmed 和 conflicts 的对象/条件集合、rejected 对象集合，忽略位置与顺序；严格账本直接逐字段比较。点名案例和动作分布用于诊断。

10. **独立 G 与删步评估。** 建链和盲测完成后，G 只读取有参考答案的未采纳事实，贴上命中答案、关键线索或无关干扰。结果不回写账本。删步标签只用于离线比对。两列只改变 O1 负向事件是否受 G 过滤，沿用同一账本及其他事件。

## 底座与取舍

Qwen3.5-27B BF16，四个 TP1 实例，语言模型模式，开启前缀缓存，模型上下文 32768。请求以温度 0、存在惩罚 0、固定种子 2026112004、JSON 对象和 2048 输出 token 上限运行；显式 `enable_thinking=false`。可审计的微草稿是 JSON 内的短字段。

早期同一 pilot 的 v19.1 gpt-oss-120b 回执中，单请求中位数 5.074 秒、平均输出 499.3 token；v19.2 Qwen 关思考微草稿为 3.146 秒和 111.2 token。两个版本的提示词和回执复用情况有差异，只作为工程选型参考。v19.2 的原生开思考定向对照仅 5/12 返回合法 JSON，7 条超时，完整返回平均 4198.6 token，因此未过全量门禁。gpt-oss 常驻服务本轮切回原端口。

本包的阅读和复盘可离线完成。重新发送 Judge 请求需要自己的本地模型、HTTP 适配器与归一化输入。

## 输入修复

从原始工具日志还原 V31 的 326 次搜索。旧归档把这些调用记成 `open None`。新归档仅修正 26 条 V31 轨迹的搜索词，另外三组和 V31 的其他字段逐字段一致。六份 Prompt 和账本代码与 v20.1 字节一致，回执统一使用 32K 服务与修复后的同一归档。G 保留所有合法枚举和非空理由，超过 25 词单独计数。

## v20.1-v31fix 实测

| 运行 | 已完成 | 请求数 | 耗时（秒） | 截断 / 未恢复 JSON / Q 缺反应 |
|---|---|---:|---:|---:|
| Pilot | 8 条 × 2 遍，100 步/遍 | 986 | 310.11 | 0 / 0 / 0 |
| Holdout a | 42 条，463 步 | 2166 | 502.46 | 0 / 0 / 1 |
| Stability b | 8 条，96 步 | 505 | 275.28 | 0 / 0 / 见逐步复盘 |

Pilot 人工确认送入 Q 的关键事实 20/20。工程门禁通过后按同一规则完成留出验证。

### Holdout42 四组（a 遍）

| 组 | 条 | 步 | 请求 | 中位秒/请求 | 平均输出 token | Q 缺反应 | D 事实／裸名过滤 |
|---|---:|---:|---:|---:|---:|---:|---:|
| BCP10 | 5 | 43 | 210 | 5.967 | 121.5 | 0 | 294 / 1 |
| SAGE7 | 5 | 42 | 260 | 3.299 | 62.7 | 1 | 145 / 1 |
| DSW7 | 6 | 54 | 264 | 3.505 | 60.2 | 0 | 101 / 1 |
| V31 | 26 | 324 | 1392 | 5.77 | 131.5 | 0 | 1945 / 22 |

### 双遍稳定性

| 样本 | D 逐事实配对 | Q 反应一致 | 单步独立事件一致 | 核心账本一致 | 严格账本一致 |
|---|---:|---:|---:|---:|---:|
| Pilot 8 | 423/496 (85.3%) | 95/100 (95.0%) | 93/100 (93.0%) | 90/100 (90.0%) | 64/100 (64.0%) |
| Holdout BCP10 | 132/151 (87.4%) | 4/5 (80.0%) | 20/22 (90.9%) | 18/22 (81.8%) | 18/22 (81.8%) |
| Holdout SAGE7 | 50/52 (96.2%) | 15/15 (100.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 20/20 (100.0%) |
| Holdout DSW7 | 30/38 (78.9%) | 7/7 (100.0%) | 22/24 (91.7%) | 24/24 (100.0%) | 20/24 (83.3%) |
| Holdout V31 | 200/234 (85.5%) | 26/26 (100.0%) | 29/30 (96.7%) | 30/30 (100.0%) | 30/30 (100.0%) |
| Holdout 8 合计 | 412/475 (86.7%) | 52/53 (98.1%) | 91/96 (94.8%) | 92/96 (95.8%) | 88/96 (91.7%) |

### 过滤与删步复核

全部输入的没理会事件 109 个。G 保留 26 个。V31 必需步误标 R，No-Gold 5/11 (45.5%)，Answer-Aware 5/11 (45.5%)，历史参考 60%。两列真冗余召回分别为 13/23 (56.5%)、12/23 (52.2%)。历史 60% 的同样本分母未核实。G 有效率 109/109 (100.0%)。双口径的定义、分母和混淆矩阵见删步报告。


[V31 删步评估](03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL_v20.md)记录数据覆盖、度量和运行状态。

稳定性描述两遍复现程度。Q 反应率以两遍都有有效标签、能对齐文档和主体的事实为分母。D 配对率以两遍事实并集为分母。20 项召回为预设核对项，不能当作总体准确率。

## 文件清单

| 路径 | 字节 | SHA-256 |
|---|---:|---|
| 01_PROMPTS_ALL.md | 9275 | `92c3942cfd90cb0b61e8dc4e90a465b157c50781f086d605853a23cfffd37cac` |
| 02_CODE/ablation_roles_v201.py | 4363 | `679d8bd8a3f34e6d329140650d97b4ba4dbe03e3730d0ca7efb55b262c452e7d` |
| 02_CODE/evaluate_v201.py | 13919 | `139bb9e0a92c59c4e883e9373ad6cda0abf0e5d4ba363802764637d7a4099a79` |
| 02_CODE/g_v201.py | 7188 | `7e5eddeec0fc3a5a509fbf5312d7d883a740fe62b6c5394b4b6b05c12b16318c` |
| 02_CODE/ledger_v201.py | 44616 | `f034a2a94500fbf16233663e12f598d211cb545bb2c67afba3768d148ada7332` |
| 02_CODE/pilot_gate_v201.py | 3190 | `3f5147f0aa571e793bed366a8dd79958cce626721d9841a51400c230ac8e7d05` |
| 02_CODE/qwen_v201.py | 8816 | `278b40f2cf9dd03a22a1f68df97115ca55715509a0c3d697cf13dd5727dab351` |
| 02_CODE/repair_v31_archive.py | 4505 | `13e1440a3565ea0b524171bef073441f6bbb4ff728b76abe8f02526009491a55` |
| 02_CODE/run_v201.py | 14295 | `f28144ce2051bc695fe739bbb02e15cc13f6a5a43e7def8d065eb4e68f8ee593` |
| 02_CODE/stability_v201.py | 7030 | `afb5e5c00aecf362abddab7e73113b7876efb015ff43357e6560f95f2880faa3` |
| 02_CODE/subsets_v201.json | 1580 | `2f2c54550b4d3f15305d267170a54a0c211da53a4737d1851355baf50feddae0` |
| 02_CODE/test_v201.py | 56193 | `b546648ac1d992712153f94494f475c16c176f5916c1b174bafe4511673a92d7` |
| 02_CODE/verify_v201.py | 7599 | `4a677b5d3ff8e77fa7e9c5ca28f782d02e933833b5560578ab9da9ff3c83f8f3` |
| 03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_holdout_sample.md | 49044 | `72876063b4b8e629ecc48ac4b50d4997a2584e0cd7ee7bad11e782ca5d2ee8bc` |
| 03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_HOLDOUT42.md | 4813 | `28df50c64686a112bc4810b8ce37a5e8a8eaf429880621f7795da92ead95e06d` |
| 03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_PILOT8.md | 9212 | `d58071e746e978a5fb0358d41871dd329990315874e9952329da17d92509b6d0` |
| 03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL.md | 8479 | `383804a9b385fbc914a484b0649e1faf14e956acb259f3b06fdd92bd9b5effea` |
| 03_CHAINS_AND_DIAGNOSIS/V31_INPUT_ACTION_AUDIT.json | 1112 | `29639b9239ac135a6feb7e446e1e14c6980b38b7c959bc2f7038a3472cbd4155` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/1122/a.jsonl | 19275 | `fb637dc647d1d31f478520c10bdf8f79b5f933598b2a50371a52ecca0e4f906b` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/205/a.jsonl | 31382 | `a391df452d28a4da559e16ec886f632e18946670242699b6318734a501a62759` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/301/a.jsonl | 33238 | `6a80b5fdf7fc1f82fa0e9bde90a1fc0b4e598aa89878d490fdcd90a32710f46a` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/342/a.jsonl | 17596 | `f72307b79f7a8301325004e1f08f8f889a4a999f7ba072650bb35db090fdb6e4` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/405/a.jsonl | 26098 | `9a71ca723938995f1e46085a557e923b3e9ed7cf65ee1efb0b6c7e844edc40f1` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/46f77cc5912728844160aecc6508ea9e915737b110690ea83d62175e0af5ca07__rep6/a.jsonl | 33866 | `1db2e9de197d43efd31d0753f72aff77bea8291c9c2354d009595bd8abec3fe8` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/8679245c04f8117fd05821a965f391e78ad38ecb4033cf83ecbffc43cb797b71__rep5/a.jsonl | 4207 | `ea72f4c235e04e745da8143be5c4ccb52a3e6aea1b548582053bb9ebe45edcb6` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/96a68c3a95f3dba25d4175069e563e8ef9680a58a5dbba722aaab7869e6078a3__rep7/a.jsonl | 3232 | `33f119737b2dbd0b78dc3755b54495a367c3a25844304a9d32f2d7d1bc323ab8` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/9c85ac30b1b32e63a8253216eb7c80694c950e823b1058627e7b1a772eecf02f__rep7/a.jsonl | 72173 | `9acf6e8b6fcc61c3a1c52f5ad1e47090eac3ef0d39cc8dc13c666ca754b7ccf7` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/9e969ef4b2ab59bafc6ac1d70edf1e2c07eacedf34b78e4d6cf9c8a7f764eff1__rep1/a.jsonl | 40053 | `0e2e8735dfb993a776adf2093631b055fff16bd672f3dc24cc8012bfdd91e112` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/c90d3d7a0ea1b2e7a9d6f4900c1c4d450dc8f17578d90960339d778f04a79dbe__rep3/a.jsonl | 22781 | `21e1cf2b994b48900f5ee07deb663a85a4e4b786211f624cfd3de2047c2ecc17` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/PILOT200_BATCH01__MS200_108/a.jsonl | 19508 | `b23e848878c2aba7537aaa9a5cb80d52b0e568e4944e440ee61e4eabfd43adb8` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0077/a.jsonl | 46357 | `0fc69929cf6dc7b66756ab103f95b65eb923e35f8bbfecc6b601c102707b7458` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0234/a.jsonl | 41049 | `71b551b133e86f575f39579624156adc9aeccb2db19b4881dc5e690a005f0ce2` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0487/a.jsonl | 20511 | `4893ad5944e8b5de40b01ed4ffc8eefb0a745e58e472fa346319d767502156a0` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0162/a.jsonl | 45471 | `b0ce44cb9c40211f6427f38c4391177b2fe9e07c71d604adf8c2384e574556af` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/1046__rep1/a.jsonl | 58245 | `d5bb8ea8cdae96388083d5d9275c74efc5a06c6669d2efba4b1ba2d2df3ebe14` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/1122__rep1/a.jsonl | 19609 | `da01e9c24f05fede1a39124a834625ede6101728f68f7e26eb4e2b835263406a` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/1190__rep1/a.jsonl | 97456 | `445d5ed839f0703142fb143d3f76c5f9c1b948b2df09c04f164bbe49388cd19f` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/170__rep1/a.jsonl | 47662 | `5a55cb367803d1eb1334fee1abdca305fd682e3ff5961e4e7f6066c5da49f20b` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/18__rep1/a.jsonl | 42143 | `b3551bd8c7be5ea42daefac31fa82783533d6dc240bd80d382a57810747ca3f8` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/202__rep1/a.jsonl | 28922 | `74c05110b43819f2094aa0ba519b16a11a2ae93217ba7148fa2a669bff9f7fb0` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/205__rep1/a.jsonl | 28322 | `2ebae0de50f4e63b60a4575d996edee79e3cf1d889397b8966bf239948b441db` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/20__rep1/a.jsonl | 77980 | `5ebcbae661f2bbabe1bf4f758d602a2b8200a7f4d4626654cbded26919423e25` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/226__rep1/a.jsonl | 38138 | `688288b84e11dab99dea8c5ce8ea7c90a6cccc68be2cb3e7a877dd0806fb6a44` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/233__rep1/a.jsonl | 30453 | `6673f9b4c3c1fece9ecf31ef77fc3913810a76c864881caaa5f8c0d49fa6155f` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/23__rep1/a.jsonl | 64692 | `e73576b4497a05d3430f1eb01b3768721fca3f831ffe3c475bd9360f715d1739` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/261__rep1/a.jsonl | 40331 | `a2a58c771e89de32a2f27438cfb5e1889e49992bcffe32c0bc9e4569586e88d2` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/270__rep1/a.jsonl | 35820 | `a2aef160e01213e4328a45f2fd0fe5adc1982987dd9215679c63daf103193abc` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/299__rep1/a.jsonl | 24476 | `10531bd8b72a7518cef4813596199f7330135b714e1d990521ba5ccc521ef962` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/319__rep1/a.jsonl | 29105 | `e6a7e4fd6d7b1aa8f32acec9fdc58cff61ac1a68bc46232df79bf4373edf624e` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/377__rep1/a.jsonl | 25149 | `58b1b7d5678019f7056b5147a3439bace85931f1892dd018752aeed83e719cbf` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/408__rep1/a.jsonl | 27261 | `5f77928a1802727147d3fbc7b7e4d473a379caae0782e856c090c1287f1a5f82` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/495__rep1/a.jsonl | 49285 | `b85b5c9b288f69ac366326c39252ad4df4863ccb913f2ac991c0cf3ba07e3b31` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/506__rep1/a.jsonl | 32851 | `f071c2548552b36327afdbbf780b7b5081e767f8141b9aac64b9de1ec5eb02e9` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/55__rep1/a.jsonl | 65175 | `cc8b0514212389073af1215869c1a0dba55081bbe5f795df441cc06566fd7fce` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/599__rep1/a.jsonl | 42574 | `857b3969fad23e9bfd9ceadf25d782e8dea5140d8595b8d9e8e99ab853b45f4b` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/625__rep1/a.jsonl | 70572 | `e1406c08ee913e98c7f2904c6b395ce31c7962a8d7ca14d9fcdcfb5d325c3022` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/69__rep1/a.jsonl | 51161 | `2f0ad6cf23b550e01d4cfba58b308b36d1540a8dccaaf8bc2b328ed97780e761` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/724__rep1/a.jsonl | 58355 | `39a59009037c22df92f09086d1051b7add1ffbea1dc069d530caf86b0a64164c` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/970__rep1/a.jsonl | 49834 | `0d5caf806660bd1fb355739c1e27c346750db0f63f1d83c21a55402a0c2862fa` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/980__rep1/a.jsonl | 27688 | `551a6e3a5d9f31b27ae063748177494769d7175c323eea0ceb758d53d54e8e2d` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/BCP10/1122/b.jsonl | 19118 | `f0b9dcec2ef0a567f23e559e88bbe697c2c53e9863256623654f0c4026137f8e` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/BCP10/301/b.jsonl | 28913 | `e6a645ba218a889b6493608508a86103666ee26157fa09627cb0d44c3649ab08` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/DSW7/46f77cc5912728844160aecc6508ea9e915737b110690ea83d62175e0af5ca07__rep6/b.jsonl | 33786 | `87dce4b47ad040b0be20bdfc86817faa03a5c3fe5152929a674d9eec7b349633` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/DSW7/c90d3d7a0ea1b2e7a9d6f4900c1c4d450dc8f17578d90960339d778f04a79dbe__rep3/b.jsonl | 20706 | `6dc204753ad39d8072ec06053d281fe1275d74fcec4eae942742e20b3a6c31ce` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0077/b.jsonl | 46554 | `aeb7b00bbe57efd89ddd7c83bd7084df5232d23df3eb13da772e8eec1f20c211` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0162/b.jsonl | 45043 | `e1981286df22fdf2d7cc9437b5ce6ca42dc0f628a86bd770c43d392e5b2258e8` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/V31/495__rep1/b.jsonl | 48528 | `d2bfc8f154ce18fc643262ce1a36722139a662719104b1d7e1c882e3f4ad9cf5` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/V31/970__rep1/b.jsonl | 47287 | `1ba68d84ddb23d3ccb3c2b7d931df72e7e1f73da296c84956337ad4ecb45897f` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/a.jsonl | 46855 | `bf0cc8c8c21093f68e20e3cab4140d7a11f9d08ae00c665274e94f367adcba94` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/b.jsonl | 46911 | `1c766245fdd843bcbe5a74a67d3b61dad09f3cb568c4cbfad8c5ea3e8e41ad2d` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/a.jsonl | 52888 | `949bd8e70c79b07d277e584d9b11266dd1347431c505a5250756f545d435b717` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/b.jsonl | 55343 | `3595917cb23ec8a8e60e79a27fa3a2bab7b4e11ac9c197dafafaf2628ef02fe1` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/a.jsonl | 28604 | `31a83e8e8ddc1f98eff55b790a1af9656363d9697582c76cbb7a85bf5a9cc7f9` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/b.jsonl | 28604 | `31a83e8e8ddc1f98eff55b790a1af9656363d9697582c76cbb7a85bf5a9cc7f9` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/a.jsonl | 38813 | `b7695528c82eccc754a6e3c69b72c4532041996bb69304629854fda7f19f920e` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/b.jsonl | 41884 | `eeb6d296e94e398a8ec4201f8160d0cdd0c2ea8f69160daaf124fad491bbce3f` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/a.jsonl | 33019 | `bb74ef215561e71e1ec2b34851f719c2d7ce5cef2eca440cb3bdfb90504f62b0` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/b.jsonl | 33019 | `bb74ef215561e71e1ec2b34851f719c2d7ce5cef2eca440cb3bdfb90504f62b0` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/a.jsonl | 74865 | `d64a39ffe99867c8636041905dfec12e3956c0f8a4a8022d287eb43f57c5144a` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/b.jsonl | 74900 | `d7c7364f17471721e0cdcb784a18945be5e0c26a6f305be198be2c3363238a47` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/a.jsonl | 44060 | `4ab7481ac6aa57d605f03eb13e92efc398891c119d0da808359a53d323ff9970` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/b.jsonl | 41210 | `83d911fd53cb27a4837bc1b77a6ec9c634d0e500e73aa01fb357137cad7f6135` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/a.jsonl | 23066 | `4d056cc17d892c06e0e226435d685e73205ee3ae379a1d7e534b55d3a6d49b12` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/b.jsonl | 22917 | `8b02b71217b5b439df743e105dcb8fff9fca7c65c37c917e0cdca99238ba9f46` |
