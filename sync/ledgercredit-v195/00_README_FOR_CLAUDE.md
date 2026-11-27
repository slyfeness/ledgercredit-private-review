# LedgerCredit v19.5 交接说明

## 项目目标

从长程工具调用轨迹重建可引用、可复查的逐步思维链与账本。通用规则区分检索意图、可见证据、证据采纳、明确排除与账本变化，为后续步级强化学习信用分配提供信号。本轮是离线标注与一致性试验，没有训练策略。Judge 不读标准答案或人工理想链。轨迹中 agent 自己提交的回答可进入 Q。

## 阅读顺序

1. 本文给出流水线、硬护栏、配置及实测表。
2. [01_PROMPTS_ALL.md](01_PROMPTS_ALL.md) 是生效的 T/D/Q/V 原文。
3. [pilot 报告](03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v195_PILOT8.md)、[pilot 链条](03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v195_pilot8.md)和[人工召回复核](03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v195_pilot8.json)展示 8 条轨迹。
4. 本次未完成留出集，试跑收尾见 pilot 报告。
5. [02_CODE](02_CODE) 放核心代码与测试。纯程序测试运行 `python -B test_v195.py`。重新推理需要模型与标准输入。
6. [04_ALL50_COMPACT_JSONL](04_ALL50_COMPACT_JSONL) 放逐轨迹精简 JSONL，路径结构为子集 / 组 / 轨迹 / 遍。只保留约定九字段。`microcot` 未产出时为 null。
7. 文末列出其余文件的路径、字节数与 SHA-256。

## 过程与规则

1. **Q0 先拆题。** 把题目拆为可单独验证的条件，`A` 表示所问对象或最终回答关系。本实验复用同一份冻结的输入清单，a/b 两遍没有重调 Q0。
2. **Bucket 0 统一输入。** 按阶段整理实际 search/open、已投喂文档、可定位的思考和提交片段。清理重复上下文与非当前片段，保留原文定位，阻断 gold、参考答案等字段。眼下的账本只从已有步骤推进。
3. **T 拍判断检索意图。** 抽取搜索词实际点名的具体对象及条件，地域等范围过滤与背景词不当作候选。显式打开由原生工具动作识别。程序核对重复步与目标的对象、条件相容性，在计算中使用最近的相符记录。重查已确认由程序比对同一主体同一条件。自加限定须字面出现在本步查询，且不在问题或条件中，也不是当前或历史实体名。
4. **D 拍抽证据。** 每篇新文档独立处理，输入限于冻结条件、固定查询动作和本篇句号/元信息，不读取动态账本或 agent 当前思考。每篇最多保留七个事实，每项最多六句，引用由程序按 S 编号还原。具体实体、主体归属、明确冲突、缺失与同义表述分别判定。相对日期以文档日期为背景。还原后若引用有词且全都来自主体名，丢弃并累加 `bare_name_filtered`，含作者、日期或谓语的正常句保留。
5. **筛证据。** `choose_facts` 优先本步实际提到的新证据，其次焦点对象或符合回流门槛的旧证据。只含已确认支持的旧事实停止回流，其他旧事实需明确再读或此前未理会且当步重新提及主体。每步最多 8 条，旧事实最多 2 条，并限制同主体名额。非焦点候选仅凭 A 支持无法补位。
6. **Q 拍审计反应。** 读取筛后证据、步前账本、本步思考与实际提交。对每条 E 记录 采纳 / 否定 / 没提，给出短 `check` 和 N/ANS 定位。Agent 不需要看或复述审计 E 编号。根据证据实质推理是采纳，因不满足条件明确排除是 否定，仅待验证是 没提。程序强制完整覆盖证据，验证定位，没提的定位归一为 null，保留审计计数；Q 不输出 next_move。
7. **V 拍复核排除。** 程序先围绕引用句重核是否真正排除、排除理由是否成立。假排除回滚，最终状态保存 bet、confirmed、rejected、conflicts 和 leads。回流后采用与当步采用分别记录。只有被追查对象的相关未提事实和足够强的非焦点支持会显示为没理会。其他未提及新事实可参与旧证据回流。V 保留题内或题外标记，回滚只计审计。重查已排除对象区分是否采纳新支持，带未解冲突继续追查单独计事件。
8. **确定性 next_move。** 账本逐步更新后，程序回看实际提交和下一步意图，按优先级依次派生 submit_answer、stop_no_answer、open_doc、verify_locked、rephrase_retry、switch_condition、follow_lead。它是回顾实际轨迹的动作标签，用于离线分析。
9. **运行护栏。** 5 条启动冒烟检查 JSON、枚举与关思考。进入盲测只看三条底线：工程零截断/零未恢复 JSON/零 Q 缺反应；20 项实际送入 Q 的人工召回 ≥19；单步独立事件 ≥90% 且双遍配对 Q 反应 ≥95%。单步事件按新增变化和下一动作类别比较，保留语义与硬排除标记，忽略定位与证据编号。核心取归一化 bet、confirmed 和 conflicts 的对象/条件集合、rejected 对象集合，忽略位置与顺序；严格账本直接逐字段比较。点名案例和动作分布用于诊断。

## 底座与取舍

Qwen3.5-27B BF16，四个 TP1 实例，语言模型模式，开启前缀缓存，模型上下文 16384。请求以温度 0、存在惩罚 0、固定种子 2026112004、JSON 对象和 2048 输出 token 上限运行；显式 `enable_thinking=false`。可审计的微草稿是 JSON 内的短字段。

早期同一 pilot 的 v19.1 gpt-oss-120b 回执中，单请求中位数 5.074 秒、平均输出 499.3 token；v19.2 Qwen 关思考微草稿为 3.146 秒和 111.2 token。两个版本的提示词和回执复用情况有差异，只作为工程选型参考。v19.2 的原生开思考定向对照仅 5/12 返回合法 JSON，7 条超时，完整返回平均 4198.6 token，因此未过全量门禁。gpt-oss 常驻服务本轮切回原端口。

本包的阅读和复盘可离线完成。重新发送 Judge 请求需要自己的本地模型、HTTP 适配器与归一化输入。

## v19.5 实测

| 运行 | 已完成 | 请求数 | 耗时（秒） | 截断 / 未恢复 JSON / Q 缺反应 |
|---|---|---:|---:|---:|
| Pilot | 8 条 × 2 遍，100 步/遍 | 999 | 375.17 | 0 / 0 / 0 |

Pilot 人工确认送入 Q 的关键事实 18/20。留出流程状态为 automatic_gate_rejected。

### 双遍稳定性

| 样本 | D 逐事实配对 | Q 反应一致 | 单步独立事件一致 | 核心账本一致 | 严格账本一致 |
|---|---:|---:|---:|---:|---:|
| Pilot 8 | 635/775 (81.9%) | 111/117 (94.9%) | 87/100 (87.0%) | 65/100 (65.0%) | 58/100 (58.0%) |

[V31 删步评估](03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL_v195.md)记录数据覆盖、度量和运行状态。

稳定性描述两遍复现程度。Q 反应率以两遍都有有效标签、能对齐文档和主体的事实为分母。D 配对率以两遍事实并集为分母。20 项召回为预设核对项，不能当作总体准确率。

## 文件清单

| 路径 | 字节 | SHA-256 |
|---|---:|---|
| 01_PROMPTS_ALL.md | 9972 | `858d619e1e172ae999e5fe13188c8bd21d61d4223044c97e1357fd35cf0fdabc` |
| 02_CODE/ledger_v195.py | 40087 | `0eaf4af285355d6ea0cc049cb3c2821f159131c650affb7a5d0a08850e564eaa` |
| 02_CODE/pilot_gate_v195.py | 4626 | `f878a887125afec8b584ec3e0b092818cc3f26047cedfd71b7a5af5ab4036401` |
| 02_CODE/qwen_v195.py | 8200 | `de9102ff886913bd75b4abc8af34aa79517fea25e71b3ab7874115062155f703` |
| 02_CODE/run_v195.py | 10912 | `b0d1fcf7022d00529798581b9e73d7312e6ff3e5a66f85516f0d2fe44ebd6e3b` |
| 02_CODE/stability_v195.py | 7030 | `62c44e270336df4ee0c9b0a90e25a60ec38ccbd020636d9388ece20783789221` |
| 02_CODE/subsets_v195.json | 1580 | `2f2c54550b4d3f15305d267170a54a0c211da53a4737d1851355baf50feddae0` |
| 02_CODE/test_v195.py | 43545 | `30e4ad731c51aacfb797231fbfda5385ac81e7d23092f9129eb005350c907f35` |
| 03_CHAINS_AND_DIAGNOSIS/CHAIN_LINES_v195_pilot8.md | 68088 | `07688d9cb9da9bdce9f23558265e0e1c5c3e82cca43a248551eba2e1c838a7c3` |
| 03_CHAINS_AND_DIAGNOSIS/DIAGNOSIS_v195_PILOT8.md | 8770 | `94292250d79ed4618ad28bd6fbe42e45a94be2e408152b108b2b556dbbb03f47` |
| 03_CHAINS_AND_DIAGNOSIS/RECALL_REVIEW_v195_pilot8.json | 5525 | `35a464b86a73c6021dfcbaf655091559e7064b9d0d1326e5b5373555eefe7010` |
| 03_CHAINS_AND_DIAGNOSIS/V31_ABLATION_EVAL_v195.md | 493 | `d19a4fe51ce3f1f670abc942f22f2a41eda0a064ed0bbeb4d9d7fb211497a079` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/a.jsonl | 44182 | `a140a3c56fd6183bb43c2ce1957966f65397ba5453ed355f6059091e44f29669` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/18/b.jsonl | 48401 | `862625dbce0d7a3c83096950f499ff9af3d7ba6b750d9e1bc724dfebc5532023` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/a.jsonl | 52284 | `11851d022d3205d3224623d201ee5d4f058b6a2537ca4969b40922c7e420b0d2` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/183/b.jsonl | 49887 | `6e74d6c8f3ddf94dee579e3e9821d1f23bf20588c655afcdb9da4b1dab40abc2` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/a.jsonl | 38119 | `928ab0f97c076cc9a535cf8f8fae9535bb932677193df2708bb2c29ad750f72b` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/202/b.jsonl | 38116 | `dd71c20b55c6cc6cd7734602f343b5353705a68eb25d8b07c52fcd094ee7fc73` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/a.jsonl | 49598 | `9628007f87bdf8653927724efabe0b8ef482bdf27d0ce6d13a4ad5326393b9fa` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/270/b.jsonl | 53947 | `b91e27ab61cdf7434ca5a304de1346b2766e05120fd0afb7d1b4ad8cfdf21efe` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/a.jsonl | 33082 | `016cc579794b9f1e5a5486e270c786c3548f31e9d79c2268c99822808d3383b7` |
| 04_ALL50_COMPACT_JSONL/pilot8/BCP10/853/b.jsonl | 32474 | `b157a4d3ed98620d2c70c52d5d0ba42b8c34074631b59cccdc72ab7ea2a1eaba` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/a.jsonl | 64786 | `5f9fde1e3d0515f37c647893c0f288e85960d93a4087d62771aac03d52f511ea` |
| 04_ALL50_COMPACT_JSONL/pilot8/DSW7/72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3/b.jsonl | 64602 | `9914ce92aeef8d212efcaaec406a7f0335ce8e9bbcd635a9060d01907b6e1418` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/a.jsonl | 46815 | `74673384f9d9f70fd6a339bd863343fbff17532132640c083feff951b9800713` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_EXISTING_BATCH02__SAGEE_0036/b.jsonl | 49092 | `5016bbe31a0782fe61591773a97d17bd5fb93cc1e50f74a4943c6267d71449cd` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/a.jsonl | 29330 | `3f50de9f163a833217fb1f2f6057c684512eadc6523c3d5a7ad1f430da7e3e84` |
| 04_ALL50_COMPACT_JSONL/pilot8/SAGE7/SAGE_NEW1000_BATCH03__SAGEN_0091/b.jsonl | 28203 | `1977b7b701ec83a318b1d5dbc63d90d698fba516a0fce1f24d516d77e5dce40b` |
