# Direct-40-P5 复现与核验

本实验只生成两次独立的评审和工程诊断，不使用参考答案。固定来源为 [Direct-40-P3](https://github.com/slyfeness/ledgercredit-private-review/tree/2b2fe3516629271c86c3fe3e9425687bbbf934a7/experiments/Direct-40-P3)。P4 用作同仓库历史父提交，实验输入和成本基线都取 P3。

## 原始记录

- PROMPT_P5_A.md 与 PROMPT_P5_B.md 为原样冻结的系统消息。配置中的 system_sha 对应 A，两者的摘要另见 VERIFY/PROMPTS.json。
- 真实轨迹在 TRAJECTORIES，需求在 NEEDS，RENDERED 是 P3 的原始渲染。A 消息仅移除了末行旧四类任务指令。LOCATIONS 和 EVIDENCE 里的偏移量按 Unicode 字符左闭右开记。B 的原文与位置见 B/RENDERED 和 EVIDENCE。
- A、B 各自保存 REQUESTS、RAW、OUTPUTS、COST、PARSED。RAW 含模型返回的全部内容和词元编号。A 的发送凭据为 VERIFY 下的 start 和 end 文件，B 则在 B/VERIFY。单次请求 ID 唯一。上游 27B 的原始提示模板和环境见 CONFIG.json、VERIFY/weights.json。没有采用最多重试若干次的生成策略。
- J 按 A 正文行序逐条编号，不跨轨迹。B 每个阶段先放 T、X、Q、F 的原片段，再放该阶段的 J 和对应工具返回。没有把 A 思考或 W、P-ret 的判词放入 B。
- 读取 J 和 P-ret 全行及原始 T、X、F 中显式 D 编号和可识别的原始 docid、标题匹配。引文识别属于字面检查，不推断隐含引用。与选中正文完全相同的片段只在首次真实返回处展开，其余位置写回指与各自分数。其余位置仅有编号、标题、原始标识，缺少标题时明确标明。索引仍附属于原来的 Q 和阶段。EVIDENCE 文件的 selected 保留选中原因，这些原因不进入 B。
- MERGED 的七列表仅包含 A 的 P-ret、W 和 B 的 P-use、E 及明确的无。其 JSON 另存逐阶段状态、待核、行号和原表字段。MAPPING 给出原 J、B 审查行和合并行的对照。ALL_EVENTS.jsonl 每一行均为正式事件。J、待核、空阶段不算正式事件。有事件和待核可以并存。新增数按新增输出行计，模型将单个 J 拆成多行时保留所有对应关系。
- EXCEPTIONS.md 和 DIAGNOSTICS 提供机器诊断。行号从 1 开始。检查显式编号的存在性和时间、同 J 冲突、未审 J、待核及新增。nonunique_position 包括未给出唯一的本阶段 T、X、Q、F 的情况。duplicate 为原表整行重复，duplicate_event_candidate 依阶段、类型、需求、判断、责任与证据等值查重，不删除。尾部复读只检查连续不少于四次且合计至少 128 词元的精确重复。PRIOR_E.jsonl 将每个 P-use 与较早的 E 逐对列出。共同需求、引证或关键词只提示复核，不判断真实依赖、是否纠正或者标注质量。
- COST/DETAIL.csv 每轨一行。B_full 是实际展开的全文数，B_alias 是指向同文的位置数，B_index 是仅有索引的位置数，三者合计等于原始可见文档位置数。COST/STAGES.csv 每阶段一行。UTC 时间以真实发送、返回时间戳为准。A/COST 和 B/COST 的资源日志为相同服务的重叠观察，不能相加。

## 复现方法

复核现有结果不需要启动模型。在展开目录运行 sha256sum -c SHA256SUMS，对应公开副本。使用 Python 3.11 和 requests，按顺序运行 CODE/check.sh、CODE/verify.py。重新生成统计请在单独副本运行 CODE/summarize.py，重新计时会改变报告生成时间。公开版用 ACCOUNT 代替运行环境账号。

重新推理需要独立目录和独立授权，不得覆盖现有响应。源程序需要原环境的模型、原始材料、分词器和服务元数据。原环境 P 是 P3 内部目录，P-public/gitdir 是已验证的发布仓库，D 是新实验目录，V 为原环境。使用离线模型环境，配置 HF_HUB_OFFLINE=1，PYTHONDONTWRITEBYTECODE=1，所有 BLAS 线程数为 1。所有计算运行于 Slurm 分配的作业步。

1. 复制 CODE、两份提示词，建立与归档相同的空目录，BEGIN 写入 UTC。运行 bash CODE/source.sh，比对 P3 的提交、ZIP、展开文件及内部 SHA256SUMS。把 P3 的 COST/SUMMARY.json 复制到 VERIFY/P3_BASE.json。根据部署修改账号路径和服务目录。保留输入校验。
2. bash CODE/start_A.sh 同步核对 18 个模型分片并离线分词，逐份与服务端分词结果比较，等待两副本空闲后发出 40 个 A。B 在 A 启动后、第一条返回前运行 bash CODE/start_B.sh。它等到各自的 A 成本文件原子落盘才组装 B。同条轨迹的两个独立请求交给同一副本，保留原模型生成参数，每条最多一次 A 和一次 B。没有输出时也保留原缺口，B 仍检查原始行为。
3. 两份 INFERENCE_DONE.json 完成后，依次核对 CODE/check.sh、CODE/verify.py，运行 CODE/summarize.py 和 CODE/seal.py。CODE/publish.py 在独立发布目录构建脱敏副本、扫描敏感信息并生成 ZIP。CODE/verify_tree.py 在该目录将指定本地或回读 Git 对象、ZIP、全部文件和逐行映射对照。网络接入、账号凭据不属于实验归档。

## 模板与合栏

USER_TEMPLATE.md 是校验 P3 来源时保留的旧模板，末句没有发送。A 和 B 的实际消息依次见 A/REQUESTS 和 B/REQUESTS。服务引擎支持 131,072 词元，本实验仍按 P3 的 98,304 计算每条生成预算。

A/PARSED 保留构造 B 时的严格列数解析。离线合并另用 layout.py 识别 6 栏、位置栏中明确带有“Q编号及引用”的 P-ret 和 W。该栏原样保留，空出的证据栏用破折号表示。MERGED 下的 .A.json 保留原始整行及合栏字段，原始输入输出均未修改。新增编号带数字时，保留编号，按新增行统计。
