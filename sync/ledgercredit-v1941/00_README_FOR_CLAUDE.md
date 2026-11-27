# LedgerCredit v19.4.1 交接说明

## 项目目标

从长程工具调用轨迹重建可引用、可复查的逐步思维链与账本。通用规则区分检索意图、可见证据、证据采纳、明确排除与账本变化，为后续步级强化学习信用分配提供信号。本轮是离线标注与一致性试验，没有训练策略。Judge 不读标准答案或人工理想链。轨迹中 agent 自己提交的回答可进入 Q。

## 阅读顺序

1. 本文给出流水线、硬护栏、配置及实测表。
2. [01_PROMPTS_ALL.md](01_PROMPTS_ALL.md) 是生效的 T/D/Q/V 原文。
3. [pilot 报告](03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v1941_PILOT8.md)、[pilot 链条](03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v1941_pilot8.md)和[人工召回复核](03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v1941_pilot8.json)展示 8 条轨迹。
4. 本次未完成留出集，试跑收尾见 pilot 报告。
5. [02_CODE](02_CODE) 放核心代码与测试。单测中的两项门禁与度量测试所需的实验辅助模块留在实验目录。
6. [04_ALL50_COMPACT_JSONL](04_ALL50_COMPACT_JSONL) 放逐轨迹精简 JSONL，路径结构为子集 / 组 / 轨迹 / 遍。只保留约定九字段。`microcot` 未产出时为 null。
7. 文末列出其余文件的路径、字节数与 SHA-256。

## 过程与规则

1. **Q0 先拆题。** 把题目拆为可单独验证的条件，`A` 表示所问对象或最终回答关系。本实验复用同一份冻结的输入清单，a/b 两遍没有重调 Q0。
2. **Bucket 0 统一输入。** 按阶段整理实际 search/open、已投喂文档、可定位的思考和提交片段。清理重复上下文与非当前片段，保留原文定位，阻断 gold、参考答案等字段。眼下的账本只从已有步骤推进。
3. **T 拍判断检索意图。** 抽取搜索词实际点名的具体对象及条件，地域等范围过滤与背景词不当作候选。显式打开由原生工具动作识别。程序核对重复步与目标的对象、条件相容性，在计算中使用最近的相符记录。重查已确认由程序比对同一主体同一条件。
4. **D 拍抽证据。** 每篇新文档独立处理，输入限于冻结条件、固定查询动作和本篇句号/元信息，不读取动态账本或 agent 当前思考。每篇最多保留五个事实，每项最多六句，引用由程序按 S 编号还原。具体实体、主体归属、明确冲突、缺失与同义表述分别判定。相对日期以文档日期为背景。还原后若引用有词且全都来自主体名，丢弃并累加 `bare_name_filtered`，含作者、日期或谓语的正常句保留。
5. **筛证据。** `choose_facts` 优先本步实际提到的新证据，其次焦点对象或符合回流门槛的旧证据。只含已确认支持的旧事实停止回流，其他旧事实需明确再读或此前未理会且当步重新提及主体。每步最多 8 条，旧事实最多 2 条，并限制同主体名额。
6. **Q 拍审计反应。** 读取筛后证据、步前账本、本步思考与实际提交。对每条 E 记录 采纳 / 否定 / 没提，给出短 `check` 和 N/ANS 定位。Agent 不需要看或复述审计 E 编号。根据证据实质推理是采纳，因不满足条件明确排除是 否定，仅待验证是 没提。程序强制完整覆盖证据，验证定位，没提的定位归一为 null，保留审计计数；Q 不输出 next_move。
7. **V 拍复核排除。** 程序先围绕引用句重核是否真正排除、排除理由是否成立。假排除回滚，最终状态保存 bet、confirmed、rejected、conflicts 和 leads。回流后采用与当步采用分别记录。没提证据留在 unheeded。
8. **确定性 next_move。** 账本逐步更新后，程序回看实际提交和下一步意图，按优先级依次派生 submit_answer、stop_no_answer、open_doc、verify_locked、rephrase_retry、switch_condition、follow_lead。它是回顾实际轨迹的动作标签，用于离线分析。
9. **运行护栏。** 5 条启动冒烟检查 JSON、枚举与关思考。进入盲测只看三条底线：工程零截断/零未恢复 JSON/零 Q 缺反应；20 项实际送入 Q 的人工召回 ≥19；核心账本 ≥90% 且双遍配对 Q 反应 ≥95%。核心取归一化 bet、confirmed 和 conflicts 的对象/条件集合、rejected 对象集合，忽略位置与顺序；严格账本直接逐字段比较。点名案例和动作分布用于诊断。

## 底座与取舍

Qwen3.5-27B BF16，四个 TP1 实例，语言模型模式，开启前缀缓存，模型上下文 16384。请求以温度 0、存在惩罚 0、固定种子 2026112004、JSON 对象和 2048 输出 token 上限运行；显式 `enable_thinking=false`。可审计的微草稿是 JSON 内的短字段。

早期同一 pilot 的 v19.1 gpt-oss-120b 回执中，单请求中位数 5.074 秒、平均输出 499.3 token；v19.2 Qwen 关思考微草稿为 3.146 秒和 111.2 token。两个版本的提示词和回执复用情况有差异，只作为工程选型参考。v19.2 的原生开思考定向对照仅 5/12 返回合法 JSON，7 条超时，完整返回平均 4198.6 token，因此未过全量门禁。gpt-oss 常驻服务本轮切回原端口。

本包的阅读和复盘可离线完成。重新发送 Judge 请求需要自己的本地模型、HTTP 适配器与归一化输入。

## v19.4.1 实测

| 运行 | 已完成 | 请求数 | 耗时（秒） | 截断 / 未恢复 JSON / Q 缺反应 |
|---|---|---:|---:|---:|
| Pilot | 8 条 × 2 遍，100 步/遍 | 999 | 373.08 | 0 / 0 / 0 |

Pilot 人工确认送入 Q 的关键事实 19/20。留出流程状态为 automatic_gate_rejected。

### 双遍稳定性

| 样本 | D 逐事实配对 | Q 反应一致 | 核心账本一致 | 严格账本一致 |
|---|---:|---:|---:|---:|
| Pilot 8 | 578/731 (79.1%) | 110/115 (95.7%) | 81/100 (81.0%) | 66/100 (66.0%) |

稳定性描述两遍复现程度。Q 反应率以两遍都有有效标签、能对齐文档和主体的事实为分母。D 配对率以两遍事实并集为分母。20 项召回为预设核对项，不能当作总体准确率。

## 文件清单

| 路径 | 字节 | SHA-256 |
|---|---:|---|
| 01_PROMPTS_ALL.md | 8663 | `33fd7e24ba19a6c3bc83f3c6ba80b783d407c3283f683e8064c319b4a3c4c9e1` |
| 02_CODE/ledger_v1941.py | 36228 | `fc81216d44b4f9c464da90411c8caa8b194cafb9cf97e03d432f6beeb004b6ae` |
| 02_CODE/qwen_v1941.py | 8202 | `9146f98ae7eb10813a3a752a4e0bba2c628eade5fa1f26e122325226b75a1422` |
| 02_CODE/run_v1941.py | 10916 | `d0dd4a3e3f575be92aaab5f02321761e01eae919f5c05dfc2b0a1a032db6814d` |
| 02_CODE/subsets_v1941.json | 1580 | `2f2c54550b4d3f15305d267170a54a0c211da53a4737d1851355baf50feddae0` |
| 02_CODE/test_v1941.py | 37318 | `c6bbae762c64474f1a2ca38865b7f48762c7afa4b585062383a270a55f158660` |
| 03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v1941_pilot8.md | 71913 | `0a7685e92c10ce021aaf547baf316d0510df19817d1621e65844901ff263af72` |
| 03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v1941_PILOT8.md | 6832 | `b377f3fd6efafb4fb744d0bf369750e06fcb6ab42e5c577a29c95b1dcbd96c67` |
| 03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v1941_pilot8.json | 5435 | `3ef9201304d32d828c212835dde78ce9e13ca683d417ab9306c6be4d391e33bf` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/a.jsonl | 46330 | `59e9e0aafaf4e24b824492dbf0b3def9a9c70f4f8ee7a2db2d324bbe386b7b17` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/b.jsonl | 45116 | `02d38dcf74b34e07131eeb931de034d2a0badb8af6abe52b1d316161e8b17b8e` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/a.jsonl | 69750 | `fbb3c293b8c215523526770630b902f3dfb02359b0d3a64a9aaaa7f9c674fdc5` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/b.jsonl | 56827 | `69aabf5fc497c2157961b5793b90525b0941e3795c4ed021c310216ec6258046` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/a.jsonl | 36316 | `166eda0c9990296361ddfd300b8f0efe0db63d73e0a6ec4ce8694d3fa7a7440f` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/b.jsonl | 38212 | `f6f00bdeb197ae62cd25e83cb4135d5e0fee1b5aa4cb7d186a43363c0f2afd91` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/a.jsonl | 36014 | `9abf24c1117352cc70d063e9a4613bf0758a3a67d75cbf07605653c4b90a3490` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/b.jsonl | 39450 | `08beb7b0deaab8e9ab6964b3f8b5f51843794331b57fe9dec48d6ce47980cc4d` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/a.jsonl | 33386 | `1562088e43007c4d32b5b7b430603b36bcb4e6de724f710c86e2561f11179dee` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/b.jsonl | 33371 | `0e5eb5849b3c9be752d080f14ab7ede997c7935115f8e5ad5a466da8bc974679` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/a.jsonl | 63720 | `5410434adfb66b9d3ecda4821755d5640120347423288a30f7ec8d169725d9d8` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/b.jsonl | 63637 | `e5a6fc9db1aebbce828a70d3bee5a5e0f78cd0a26a54271a684d5f332e217ce0` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/a.jsonl | 49184 | `985c7f2aa2ef07250742f51ccb66b914c3dd202d822377650339cb54f4c617d0` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/b.jsonl | 52818 | `6e8b6c73a8143a3b2ec060ca26eda722188debc71847d0251a2a13fcc5838c2c` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/a.jsonl | 37071 | `81678d6d4be8e94a214337981dfdf9e1bc06b3746573948eace5547d225e3353` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/b.jsonl | 33712 | `4c552343d972fd0a835915e830e837359a84f4e3c79a7ffe763b06ad1d8f3116` |
