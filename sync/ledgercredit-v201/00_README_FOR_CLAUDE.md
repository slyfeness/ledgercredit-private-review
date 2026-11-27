# LedgerCredit v20.1 交接说明

## 项目目标

从长程工具调用轨迹重建可引用、可复查的逐步思维链与账本。通用规则区分检索意图、可见证据、证据采纳、明确排除与账本变化，为后续步级强化学习信用分配提供信号。本轮是离线标注与一致性试验，没有训练策略。过程 Judge 不读标准答案、人工理想链或删步标签。答案相关性的 G 贴标在过程账本完成后另跑。轨迹中 agent 自己提交的回答可进入 Q。

## 阅读顺序

1. 本文给出流水线、硬护栏、配置及实测表。
2. [01_PROMPTS_ALL.md](01_PROMPTS_ALL.md) 是生效的 R0、T、D、Q、V 以及独立 G 的原文。
3. [pilot 报告](03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v201_PILOT8.md)、[pilot 链条](03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v201_pilot8.md)和[人工召回复核](03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v201_pilot8.json)展示 8 条轨迹。
4. [留出集报告](03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v201_HOLDOUT42.md)和[8 条盲测链条](03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v201_holdout_sample.md)展示未见轨迹表现。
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

Qwen3.5-27B BF16，四个 TP1 实例，语言模型模式，开启前缀缓存，模型上下文 16384。请求以温度 0、存在惩罚 0、固定种子 2026112004、JSON 对象和 2048 输出 token 上限运行；显式 `enable_thinking=false`。可审计的微草稿是 JSON 内的短字段。

早期同一 pilot 的 v19.1 gpt-oss-120b 回执中，单请求中位数 5.074 秒、平均输出 499.3 token；v19.2 Qwen 关思考微草稿为 3.146 秒和 111.2 token。两个版本的提示词和回执复用情况有差异，只作为工程选型参考。v19.2 的原生开思考定向对照仅 5/12 返回合法 JSON，7 条超时，完整返回平均 4198.6 token，因此未过全量门禁。gpt-oss 常驻服务本轮切回原端口。

本包的阅读和复盘可离线完成。重新发送 Judge 请求需要自己的本地模型、HTTP 适配器与归一化输入。

## v20.1 实测

| 运行 | 已完成 | 请求数 | 耗时（秒） | 截断 / 未恢复 JSON / Q 缺反应 |
|---|---|---:|---:|---:|
| Pilot | 8 条 × 2 遍，100 步/遍 | 986 | 303.79 | 0 / 0 / 0 |
| Holdout a | 42 条，463 步 | 1836 | 418.88 | 0 / 0 / 2 |
| Stability b | 8 条，96 步 | 475 | 205.62 | 0 / 0 / 见逐步复盘 |

Pilot 人工确认送入 Q 的关键事实 20/20。工程门禁通过后按同一规则完成留出验证。

### Holdout42 四组（a 遍）

| 组 | 条 | 步 | 请求 | 中位秒/请求 | 平均输出 token | Q 缺反应 | D 事实／裸名过滤 |
|---|---:|---:|---:|---:|---:|---:|---:|
| BCP10 | 5 | 43 | 210 | 5.713 | 122 | 0 | 298 / 1 |
| SAGE7 | 5 | 42 | 260 | 3.208 | 62.2 | 1 | 143 / 1 |
| DSW7 | 6 | 54 | 265 | 3.189 | 58.4 | 1 | 99 / 1 |
| V31 | 26 | 324 | 1061 | 9.245 | 157.1 | 0 | 2108 / 27 |

### 双遍稳定性

| 样本 | D 逐事实配对 | Q 反应一致 | 单步独立事件一致 | 核心账本一致 | 严格账本一致 |
|---|---:|---:|---:|---:|---:|
| Pilot 8 | 425/506 (84.0%) | 98/101 (97.0%) | 95/100 (95.0%) | 93/100 (93.0%) | 83/100 (83.0%) |
| Holdout BCP10 | 126/149 (84.6%) | 5/5 (100.0%) | 22/22 (100.0%) | 22/22 (100.0%) | 22/22 (100.0%) |
| Holdout SAGE7 | 45/60 (75.0%) | 9/14 (64.3%) | 19/20 (95.0%) | 20/20 (100.0%) | 2/20 (10.0%) |
| Holdout DSW7 | 31/37 (83.8%) | 8/8 (100.0%) | 24/24 (100.0%) | 24/24 (100.0%) | 23/24 (95.8%) |
| Holdout V31 | 181/243 (74.5%) | 26/29 (89.7%) | 24/30 (80.0%) | 12/30 (40.0%) | 11/30 (36.7%) |
| Holdout 8 合计 | 383/489 (78.3%) | 48/56 (85.7%) | 89/96 (92.7%) | 78/96 (81.2%) | 58/96 (60.4%) |

### 过滤与删步复核

全部输入的没理会事件 120 个。G 保留 24 个。V31 必需步误标 R，No-Gold 0/11 (0.0%)，Answer-Aware 0/11 (0.0%)，历史参考 60%。冻结 V31 归档误把全部搜索写成 `open None`，这组误判率不能解释为相对历史的提升。双口径的定义、分母和混淆矩阵见删步报告。


[V31 删步评估](03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL_v20.md)记录数据覆盖、度量和运行状态。

稳定性描述两遍复现程度。Q 反应率以两遍都有有效标签、能对齐文档和主体的事实为分母。D 配对率以两遍事实并集为分母。20 项召回为预设核对项，不能当作总体准确率。

## 文件清单

| 路径 | 字节 | SHA-256 |
|---|---:|---|
| 01_PROMPTS_ALL.md | 9268 | `70dee44a7925a712e7afbfbbebc1fcbaa46dbff81f9f5cc19057008aca765f40` |
| 02_CODE/ablation_roles_v201.py | 4363 | `679d8bd8a3f34e6d329140650d97b4ba4dbe03e3730d0ca7efb55b262c452e7d` |
| 02_CODE/evaluate_v201.py | 10194 | `bd6d8d66cd107141719fa3776cdae137fbf7a49fbb9b13029bdf0816806aae46` |
| 02_CODE/g_v201.py | 7041 | `3ebfc0a76cd4f9c776f8ef2421217148ec4d7c7527854d11c03a0256093941aa` |
| 02_CODE/ledger_v201.py | 44616 | `f034a2a94500fbf16233663e12f598d211cb545bb2c67afba3768d148ada7332` |
| 02_CODE/pilot_gate_v201.py | 3190 | `3f5147f0aa571e793bed366a8dd79958cce626721d9841a51400c230ac8e7d05` |
| 02_CODE/qwen_v201.py | 8816 | `7e493d8c82460e8b8b8ff458ec99a2b652a5c9191babd32ab30c0b6dd21c9c8a` |
| 02_CODE/run_v201.py | 14295 | `f28144ce2051bc695fe739bbb02e15cc13f6a5a43e7def8d065eb4e68f8ee593` |
| 02_CODE/stability_v201.py | 7030 | `afb5e5c00aecf362abddab7e73113b7876efb015ff43357e6560f95f2880faa3` |
| 02_CODE/subsets_v201.json | 1580 | `2f2c54550b4d3f15305d267170a54a0c211da53a4737d1851355baf50feddae0` |
| 02_CODE/test_v201.py | 53739 | `f1679038b3831501cc17a2e357b2690f338d028bfff6bd7b3812a3c265df0252` |
| 02_CODE/verify_v201.py | 7599 | `4a677b5d3ff8e77fa7e9c5ca28f782d02e933833b5560578ab9da9ff3c83f8f3` |
| 03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v201_holdout_sample.md | 46987 | `7584cb598abdb0e1f84a595e6202e0f24556ad19a8b076eb3a695e831fc1b14f` |
| 03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v201_pilot8.md | 61272 | `a678901a2b5e2e2487fc2726eeda4615b0279c82a3587b77f3a8a4a671b85825` |
| 03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v201_HOLDOUT42.md | 5594 | `0a39b1ab2ed4f2d6aee4bfba6597c293b35c57ac1c849c29f4eab9aaeaae21f7` |
| 03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v201_PILOT8.md | 10718 | `956215ee16e5c7eef1b2371c930b867fe33cec93e990896a81aa5de793c77dec` |
| 03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v201_pilot8.json | 8370 | `16b8b4d5ff3f48652086d1e6405161d7d8c459cba54d77ea4372fb37606c6ce6` |
| 03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL_v201.md | 3527 | `be4edfd1ea5b232b2d57d49a10f300a7c0b5e7c8808c5507da4ba79f320c3ac5` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/1122/a.jsonl | 19292 | `b820e5e3efe2adfc5459156dd1960c62783b84a5c40c57587801aa8102df000b` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/205/a.jsonl | 31293 | `0e7a7aef3b9cb4d9c3a2d1419e8c1fcf4b248ad3c23c298c41c1d8b5a262fcbf` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/301/a.jsonl | 28488 | `c7ec0ca088bcd1939eaac716c90755d3bd65ded74844096cd19ae94fd7e0f935` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/342/a.jsonl | 18051 | `2a36ec3864d789c374b928794eb4b361fe4fc1055051d9e718af2a6161850efd` |
| 04_ALL50_COMPACT_JSONL/holdout42/BCP10/405/a.jsonl | 23723 | `dde27e74a30e21257db355870692d7dcc2e436166daf8f5b948bc3085ab6b648` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/46f77cc5912728844160aecc6508ea9e915737b110690ea83d62175e0af5ca07__rep6/a.jsonl | 33872 | `16b42712a1c7c3c471c0483cdee14009c63aef9a632313e7622a8085aa12f192` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/8679245c04f8117fd05821a965f391e78ad38ecb4033cf83ecbffc43cb797b71__rep5/a.jsonl | 4121 | `b0db1de68c8ba9f51088977b324049b8ed1ba0a16b255c99c6b9b29af3981ce1` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/96a68c3a95f3dba25d4175069e563e8ef9680a58a5dbba722aaab7869e6078a3__rep7/a.jsonl | 3229 | `41caef845a95632ec7c0b3c561e6cf5577665229208d7e630835f20ca0c50b3e` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/9c85ac30b1b32e63a8253216eb7c80694c950e823b1058627e7b1a772eecf02f__rep7/a.jsonl | 73803 | `d511cb24230fd38ded08077bc23bc31a2cb701978cea456c746370aea125fcb1` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/9e969ef4b2ab59bafc6ac1d70edf1e2c07eacedf34b78e4d6cf9c8a7f764eff1__rep1/a.jsonl | 38404 | `06a78d3e7243fc4805a8c728493696977e4508d6266a72b86c5fb506b8244459` |
| 04_ALL50_COMPACT_JSONL/holdout42/DSW7/c90d3d7a0ea1b2e7a9d6f4900c1c4d450dc8f17578d90960339d778f04a79dbe__rep3/a.jsonl | 22690 | `1c167765c88076dd3c6b563f2d0edc94c12dac504d859a7f089be91101cdd200` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/PILOT200_BATCH01__MS200_108/a.jsonl | 27700 | `6be773b75389670cfead2f6ab39bacf7cb640fb01b0d20be1b8d7192a464e14a` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0077/a.jsonl | 46842 | `4b3ced3374d0f296774b73dab4d42c7d99418cd74bd05768a5915b8f5b264aa9` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0234/a.jsonl | 44387 | `1d594882f2941ba47c2f718bd2579144903b33351a875f8b880e3c367024d262` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0487/a.jsonl | 20072 | `7465ff718d72b1318858cdaf001f7e045b252e2cffde85c27b9239c4e8f7a0d6` |
| 04_ALL50_COMPACT_JSONL/holdout42/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0162/a.jsonl | 23492 | `3179d653aba3d1e3c95ed03fd1cec9bfca5829c196b35b6ca97a5c73cda8bfb9` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/1046__rep1/a.jsonl | 58067 | `d2f120f885c9bf8be2578a32c383eecfbc2a2d41b127d6eeb8d65990ad8d2179` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/1122__rep1/a.jsonl | 18819 | `546ed6ce59b9ff83fc2b62f35071dbe16175597689794d09d78b66e247a21280` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/1190__rep1/a.jsonl | 78927 | `7b64521d1af09315491bd7e58912ff0ae65730708fb42cc0785dc5afc2616036` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/170__rep1/a.jsonl | 41480 | `321e203b2bdab2c931f4d801fa2906af403a0c76032177f5f9e902280e2a9f4b` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/18__rep1/a.jsonl | 40630 | `1072177ce5a00cb0c0e6eddbc6ec215ecf948cc858f2c0c1a9ee9633572f0720` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/202__rep1/a.jsonl | 32559 | `25234cb70dad6ebb901a7c01dcbd8680a5a5d35b30e28efed2b5de74ae7dbc3c` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/205__rep1/a.jsonl | 27983 | `f6c96bc06462e7eae713939a1b053f336095a2bf26209b5098acf7877b4fb9d6` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/20__rep1/a.jsonl | 70168 | `ddc8eef5748273c7420370317f90d9593e482b7f695c3dd4f953b4d519e1e43a` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/226__rep1/a.jsonl | 69975 | `f08c5dae967c646f6f537f2d1e1b9efeff412b53b60df5f3c61521f6fff4108a` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/233__rep1/a.jsonl | 65482 | `a2275b29b0ad8761a68c4030333a50f40733682beefb35e3174ef469b6d0d850` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/23__rep1/a.jsonl | 83056 | `c0a3c3d33a8fca5b049d0eaa893dbc2100e4611635ad2f28b14e3a849167ba30` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/261__rep1/a.jsonl | 42762 | `da6261e92ce9526ca360567f5e3118c3a88d948e3745b58d32fef6d707dec801` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/270__rep1/a.jsonl | 36067 | `e272c60262ff56f3b66ff547de5ba53dab355f6ead83d9e902f5c91775807775` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/299__rep1/a.jsonl | 24856 | `0037afd8d4f4ee4171cc3130b12ef11b759e7c84610849871ef9e9466de14be6` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/319__rep1/a.jsonl | 29273 | `a83d1a2a0b7dc1bd7b216f78978a2407557c88519fc7d5a0d0c515bcd18de6f2` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/377__rep1/a.jsonl | 24973 | `5d3fa1e664d1c0d97b270747c2c32c14d4fe64ca7061613b57cf1f562ce2b2c0` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/408__rep1/a.jsonl | 28082 | `6a86021e41a51d14ecefdb37913f44881d132851c87077a5d6df6e8a26d3906f` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/495__rep1/a.jsonl | 66702 | `ae14554dbcee6b5508447095676e7abaac38575bae873a24a9d7c46e7e0a23dd` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/506__rep1/a.jsonl | 33003 | `48f4042742076854fca297beb0a48c7f9915457b60e47017889b9b138c4b5ff0` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/55__rep1/a.jsonl | 77820 | `3f2d9d7bb8314f5142a8688115472ff0f0a7d79b4309559f038337906bd5ccaf` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/599__rep1/a.jsonl | 46256 | `d300532b1a5fd6a0a0ce7cd30d585cd742568d2f98a304b5de333ab92e73ec34` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/625__rep1/a.jsonl | 62123 | `730c2240e59b2b45e2432f110fd57b548037142c54eb3716c781c21e8c063b16` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/69__rep1/a.jsonl | 47157 | `be67d9d6c9095afe716e3e6456f60e4d3b1bab56d1108cfc9137c3daad15218b` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/724__rep1/a.jsonl | 49071 | `b12bae2592b8369c72daab62d087b47932612afe27e55e4dc1606d773ba1abf4` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/970__rep1/a.jsonl | 47251 | `a1627f2bfb7d6f0e520b9e9f9b550d99bd69a01625135936cb797553fe013385` |
| 04_ALL50_COMPACT_JSONL/holdout42/V31/980__rep1/a.jsonl | 28742 | `72615dbe69132d873bc9da96114a3e690a75cac4d6cfb2e86805dd7524339acb` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/BCP10/1122/b.jsonl | 18981 | `ad77d27f42eccc950a526abc355342cec51755bc23a8c4f8d755f238fc00431a` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/BCP10/301/b.jsonl | 28610 | `b1a2511079181bf25b8b460a66e96bffad6268868201fd550fb8ba47b6fb4e24` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/DSW7/46f77cc5912728844160aecc6508ea9e915737b110690ea83d62175e0af5ca07__rep6/b.jsonl | 33629 | `93a3fc1ff868be80be65cf47f2b326ff975b99648a22ca37de45db8ab2386e1f` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/DSW7/c90d3d7a0ea1b2e7a9d6f4900c1c4d450dc8f17578d90960339d778f04a79dbe__rep3/b.jsonl | 23247 | `c939587eb564a60f8c2a7b6a7fe9b47d3ed70c20f023e3c604806d7ec769f5bb` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0077/b.jsonl | 47112 | `6c4c5fff67a53f4e453e63aacd880ebda43a242aeeaf79078e8548732c7c77b9` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0162/b.jsonl | 45056 | `1b269d9493d17097994eaad3cca28ac70498c9ce2a3866b3b20813c897aed129` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/V31/495__rep1/b.jsonl | 61449 | `6a5cd6b0a34fd2eb9c83705c9a132223346df7d95a2bf8ce0fd3b1674c45ce1d` |
| 04_ALL50_COMPACT_JSONL/holdout_stab8/V31/970__rep1/b.jsonl | 46809 | `66a1082f372ebaef2da3be13a3eac5496ddb85c42a0546ca3fecac5fde6ce856` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/a.jsonl | 45494 | `25ed37cf277f07a7fb771e5fba86346ecefc5568ce1b3177c1530487cd6ef2b2` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/b.jsonl | 45494 | `25ed37cf277f07a7fb771e5fba86346ecefc5568ce1b3177c1530487cd6ef2b2` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/a.jsonl | 59171 | `f89b94ee4bf94a022e627c4452ca5e55e50b641890edb4699d019975f76f0340` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/b.jsonl | 59448 | `3d9fd1c3165014ac5cdcb4ca66948b071fc4cbf3dfbe7afbbe800a51dd3e5e25` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/a.jsonl | 28626 | `00b4d3ff249da8fee8bb394d34b4579576540ff36a06b478f9c5634d7de90090` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/b.jsonl | 28626 | `00b4d3ff249da8fee8bb394d34b4579576540ff36a06b478f9c5634d7de90090` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/a.jsonl | 35711 | `217be8d8aea3c0d2668b7b69525ab663b91e5088d013a60f5c05352ef0498cfb` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/b.jsonl | 39832 | `7bbb29407b2827b6fc53703c2b8305b037afecfa6a183f732ed92abbfabc776f` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/a.jsonl | 32347 | `a33679ffb7a1e64f5bdd53b19cf10e4f91574c5e77fd5b8e65f04f61417da05f` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/b.jsonl | 32347 | `a33679ffb7a1e64f5bdd53b19cf10e4f91574c5e77fd5b8e65f04f61417da05f` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/a.jsonl | 76909 | `9d508748789b3d4a1c42589477c1215679161b2f5b9c12d972bc6fe768a13a4b` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/b.jsonl | 75335 | `50ea6965791506c2ddadbfbfc6ee15ebb6c7839e7514194f4b8c5b41666ac9ac` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/a.jsonl | 40867 | `2db14d06ccdbdef4b1544cbf176721edf0ffa8d7f4ff8cd6ea223d06bc263a7f` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/b.jsonl | 44632 | `957a374e80025554a1816d089a6454b0582909a01454e7e3c70546cab47c9240` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/a.jsonl | 23293 | `91388f22f4926faa1cbefc3114559e25b15b4550bea5ae5f951f1cdcc6242e44` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/b.jsonl | 23472 | `1d20d9a18e371f5ae207f1301c0124a87ff8bd54949cc45661435adb71917c3b` |
