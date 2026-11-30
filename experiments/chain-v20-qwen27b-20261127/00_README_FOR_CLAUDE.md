# LedgerCredit v20 交接说明

## 项目目标

从长程工具调用轨迹重建可引用、可复查的逐步思维链与账本。通用规则区分检索意图、可见证据、证据采纳、明确排除与账本变化，为后续步级强化学习信用分配提供信号。本轮是离线标注与一致性试验，没有训练策略。Judge 不读标准答案或人工理想链。轨迹中 agent 自己提交的回答可进入 Q。

## 阅读顺序

1. 本文给出流水线、硬护栏、配置及实测表。
2. [01_PROMPTS_ALL.md](01_PROMPTS_ALL.md) 是生效的 R0、T、D、Q、V 原文。
3. [pilot 报告](03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v20_PILOT8.md)、[pilot 链条](03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v20_pilot8.md)和[人工召回复核](03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v20_pilot8.json)展示 8 条轨迹。
4. 本次未完成留出集，试跑收尾见 pilot 报告。
5. [02_CODE](02_CODE) 放核心代码与测试。纯程序测试运行 `python -B test_v20.py`。重新推理需要模型与标准输入。
6. [04_ALL50_COMPACT_JSONL](04_ALL50_COMPACT_JSONL) 放逐轨迹精简 JSONL，路径结构为子集 / 组 / 轨迹 / 遍。只保留约定九字段。`microcot` 未产出时为 null。
7. 文末列出其余文件的路径、字节数与 SHA-256。

## 过程与规则

1. **Q0 先拆题。** 把题目拆为可单独验证的条件，`A` 表示所问对象或最终回答关系。本实验复用冻结的 Q0 清单。R0 每个规范化题目调用一次，只读该题条件，给各条件和答案赋角色。重复题目的多个冻结条件版本去重合并后用一份角色回执，再映射回各自版本。关联角色在对应条件获确认时记录为 linked。
2. **Bucket 0 统一输入。** 按阶段整理实际 search/open、已投喂文档、可定位的思考和提交片段。清理重复上下文与非当前片段，保留原文定位，阻断 gold、参考答案等字段。眼下的账本只从已有步骤推进。
3. **T 拍判断检索意图。** 抽取搜索词实际点名的具体对象及条件，地域等范围过滤与背景词不当作候选。显式打开由原生工具动作识别。程序核对重复步与目标的对象、条件相容性，在计算中使用最近的相符记录。重查已确认由程序比对同一主体同一条件。自加限定须字面出现在本步查询，且不在问题或条件中，也不是当前或历史实体名。
4. **D 拍抽证据。** 每篇新文档独立处理，输入限于带角色的冻结条件、固定查询动作，以及当前文档头部和去噪后的正文句号。标题、日期和作者放入头部，合法作者、标题与 doc ID 依次作为默认匿名主体。程序拦截有效角色与条件不一致的明确否定。每篇最多保留五个事实，每项最多六句，引用由程序按 S 编号还原。具体实体、主体归属、明确冲突、缺失与同义表述分别判定。相对日期以文档日期为背景。还原后若引用有词且全都来自主体名，丢弃并累加 `bare_name_filtered`，含作者、日期或谓语的正常句保留。
5. **筛证据。** `choose_facts` 优先本步实际提到的新证据，其次焦点对象或符合回流门槛的旧证据。只含已确认支持的旧事实停止回流，其他旧事实需明确再读或此前未理会且当步重新提及主体。每步最多 8 条，旧事实最多 2 条，并限制同主体名额。非焦点候选仅凭 A 支持无法补位。若单篇新文档最多一个主体带支持，最多送三条该文档的事实。
6. **Q 拍审计反应。** 读取当前动作、查询和目标，以及筛后证据、步前账本、本步思考与实际提交。对每条 E 记录 采纳 / 否定 / 没提，给出短 `check` 和 N/ANS 定位。Agent 不需要看或复述审计 E 编号。根据证据实质推理是采纳，因不满足条件明确排除是 否定，仅待验证是 没提。程序强制完整覆盖证据，验证定位，没提的定位归一为 null，保留审计计数；Q 不输出 next_move。
7. **V 拍复核排除。** 程序先围绕引用句重核是否真正排除、排除理由是否成立。假排除回滚，最终状态保存 bet、confirmed、rejected、conflicts 和 leads。回流后采用与当步采用分别记录。没理会只看送过 Q 且明确标没提的新事实，去掉已确认条件，按主体和未确认支持过滤。未送 Q 的事实不推断反应。V 保留题内或题外标记，回滚只计审计。重押与带冲突继续押注在全轨迹跑完后从实际后续查询确定，并区分新采纳支持。
8. **确定性 next_move。** 账本逐步更新后，程序回看实际提交和下一步意图，按优先级依次派生 submit_answer、stop_no_answer、open_doc、verify_locked、rephrase_retry、switch_condition、follow_lead。它是回顾实际轨迹的动作标签，用于离线分析。
9. **运行护栏。** 5 条启动冒烟检查 JSON、枚举与关思考。进入盲测只看两条底线：工程零截断、零未恢复 JSON、零 Q 缺反应，以及 20 项实际送入 Q 的人工召回 ≥19。各一致率只做诊断。单步事件按新增变化和下一动作类别比较，保留语义与硬排除标记，忽略定位与证据编号。核心取归一化 bet、confirmed 和 conflicts 的对象/条件集合、rejected 对象集合，忽略位置与顺序；严格账本直接逐字段比较。点名案例和动作分布用于诊断。

## 底座与取舍

Qwen3.5-27B BF16，四个 TP1 实例，语言模型模式，开启前缀缓存，模型上下文 16384。请求以温度 0、存在惩罚 0、固定种子 2026112004、JSON 对象和 2048 输出 token 上限运行；显式 `enable_thinking=false`。可审计的微草稿是 JSON 内的短字段。

早期同一 pilot 的 v19.1 gpt-oss-120b 回执中，单请求中位数 5.074 秒、平均输出 499.3 token；v19.2 Qwen 关思考微草稿为 3.146 秒和 111.2 token。两个版本的提示词和回执复用情况有差异，只作为工程选型参考。v19.2 的原生开思考定向对照仅 5/12 返回合法 JSON，7 条超时，完整返回平均 4198.6 token，因此未过全量门禁。gpt-oss 常驻服务本轮切回原端口。

本包的阅读和复盘可离线完成。重新发送 Judge 请求需要自己的本地模型、HTTP 适配器与归一化输入。

## v20 实测

| 运行 | 已完成 | 请求数 | 耗时（秒） | 截断 / 未恢复 JSON / Q 缺反应 |
|---|---|---:|---:|---:|
| Pilot | 8 条 × 2 遍，100 步/遍 | 988 | 219.20 | 0 / 0 / 4 |

Pilot 人工确认送入 Q 的关键事实 18/20。留出流程状态为 automatic_gate_rejected。

### 双遍稳定性

| 样本 | D 逐事实配对 | Q 反应一致 | 单步独立事件一致 | 核心账本一致 | 严格账本一致 |
|---|---:|---:|---:|---:|---:|
| Pilot 8 | 231/265 (87.2%) | 78/79 (98.7%) | 98/100 (98.0%) | 98/100 (98.0%) | 93/100 (93.0%) |

[V31 删步评估](03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL_v20.md)记录数据覆盖、度量和运行状态。

稳定性描述两遍复现程度。Q 反应率以两遍都有有效标签、能对齐文档和主体的事实为分母。D 配对率以两遍事实并集为分母。20 项召回为预设核对项，不能当作总体准确率。

## 文件清单

| 路径 | 字节 | SHA-256 |
|---|---:|---|
| 01_PROMPTS_ALL.md | 7614 | `5617e7239df96589d70900a23f16d00a394cc654d5a9cac94d8eb20295d23e69` |
| 02_CODE/ledger_v20.py | 44208 | `1ffa4aef19262fa3af77b6dd9fc6ddb64cddc46022b127d0e5bf82a3b7af509a` |
| 02_CODE/pilot_gate_v20.py | 4195 | `6a72491d06fcab9eb527af9453a34749a3939464f6283310fe9bbb9040211dee` |
| 02_CODE/qwen_v20.py | 8486 | `6ed6da1bae36f4a47511a5921279e2016083fa219604cca22dcaea0abb413512` |
| 02_CODE/run_v20.py | 14291 | `b1d5543ef47b8ba87594aee9bbf107e04c30db637d9745693d4e31085946b1ab` |
| 02_CODE/stability_v20.py | 7029 | `cfa7bb6123640c6df161d2f66e18abc13605f0a45ac9222e759a329f9f696010` |
| 02_CODE/subsets_v20.json | 1580 | `2f2c54550b4d3f15305d267170a54a0c211da53a4737d1851355baf50feddae0` |
| 02_CODE/test_v20.py | 50710 | `b27568323a8ba95947e3914a779008973b3d786fb1954c564330dcec486fc894` |
| 03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v20_pilot8.md | 52726 | `3bae0a9e97605dc0959d40f6bc4beeae9fdaf246e617306c45214d34732489ea` |
| 03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v20_PILOT8.md | 11404 | `5a9f7314ab6825f31f55df2ac838ca98732d95ebe9a51b3485b0086aa15e1701` |
| 03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v20_pilot8.json | 5555 | `ecd1577c6f1360935a9155ad174de414417740600fd4d77f093e02facb01a0a5` |
| 03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL_v20.md | 418 | `c3fd2af5c09280fa585b72c36a16e2436efac0425bb765259d781a2f669d858b` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/a.jsonl | 39667 | `27cc50b9702f3002931e4ade40eadabb0d430bc74b2f05e148c7d71f6f6bd384` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/b.jsonl | 39685 | `23ccd17d14e36edc1b061ceabf77ed9f4089cc6386a1d8d3b631a51b37ebac08` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/a.jsonl | 36408 | `032c470248347cba1ae4770b6e5ee49eb38b9b62a68e3d1fdeb3fb6f9e60ecb6` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/b.jsonl | 37325 | `687a4f863d86d87f86fe315577c3112c998c96bde23ef54ddeec987fa29be77b` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/a.jsonl | 27995 | `90d8de5e1e175d77036ad2de05f33c27498c142b723413d074f4c8a986852d44` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/b.jsonl | 28072 | `bcf083f3e2f459afbc1780f6612223702154f9b90920b5775e46850fb2a671fb` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/a.jsonl | 34039 | `a6441959bf1d6d72ad4a2a9de17771a57e15f07fa0447bc9c96b909a9af8abeb` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/b.jsonl | 34023 | `c5fbace1bceb6e160b3e460be15f997d73bf9e167120380c4a03e97a6f5bf7a2` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/a.jsonl | 29895 | `ab27cf4a971743d63c11fbcfc3c01303bc664ebfb092dbef6cc6c5fddab6a46b` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/b.jsonl | 29895 | `ab27cf4a971743d63c11fbcfc3c01303bc664ebfb092dbef6cc6c5fddab6a46b` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/a.jsonl | 63199 | `b08d4ddcdec223adfbba65a585e7e32e02685f10c51b17caf41717f28c8508c7` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/b.jsonl | 63233 | `baca580a70c739dbd927dd0af7894c01c63ee66594f8125a00b16de857f430d6` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/a.jsonl | 28370 | `27bdb484dbd49a9b4d7cc802a68ab166265f311b71af0685d93efe6ddcee0cd5` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/b.jsonl | 29345 | `29a81b29c3d873e9927c7de03a7b4300932231921cd652e2e7db214a3efc2aa3` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/a.jsonl | 17661 | `cd3b427c9e2e2a55bc38233d1b9af933844d16c79abce72e801a50c672c9241b` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/b.jsonl | 17261 | `1cd0bac410c5c66f16b95a0e0ff48e9d8819a49a525e89c4384c9479b9a49ffb` |
