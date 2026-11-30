# LedgerCredit v19.1 两模型复验

pilot8 共 8 条轨迹、100 步，每组 a/b 两遍。第 0 步使用同一份冻结信息清单。两组共享 v19.1 程序与提示词，服务均为四个 TP1 副本。gpt-oss 使用 medium，Qwen 使用 BF16 和关思考。

切换后 gpt-oss 恢复了 4 个原端口，处于 Slurm 步骤 201443.48。

| 指标 | v19 gpt-oss | v19.1 gpt-oss | v19.1 Qwen27B 关思考 |
|---|---:|---:|---:|
| 最终回执计入的请求 | 994 | 982 | 987 |
| 本阶段实际新发出的请求 | 994 | 202 | 987 |
| 本阶段复用请求 | 0 | 780 | 0 |
| 运行阶段耗时（秒） | 409.98 | 141.24 | 240.74 |
| 全量实跑吞吐（次／秒） | 2.42 | —（含复用） | 4.1 |
| 请求时延中位数（秒） | 5.788 | 5.074 | 2.59 |
| 平均输出 token／次 | 561.1 | 499.3 | 65.6 |
| T 调用／未判／截断／JSON 重试 | 188 / 0 / 0 / 0 | 188 / 0 / 0 / 0 | 188 / 0 / 0 / 0 |
| T 时延中位数（秒） | 4.388 | 4.381 | 1.325 |
| D 调用／未判／截断／JSON 重试 | 592 / 0 / 0 / 0 | 592 / 0 / 0 / 0 | 592 / 0 / 0 / 0 |
| D 时延中位数（秒） | 5.121 | 4.666 | 2.545 |
| Q 调用／未判／截断／JSON 重试 | 200 / 0 / 0 / 0 | 200 / 0 / 0 / 0 | 200 / 0 / 0 / 0 |
| Q 时延中位数（秒） | 9.247 | 6.718 | 3.94 |
| V 调用／未判／截断／JSON 重试 | 14 / 0 / 0 / 0 | 2 / 0 / 0 / 0 | 7 / 0 / 0 / 0 |
| V 时延中位数（秒） | 3.833 | 3.817 | 2.126 |

## 桶 0 · 输入与元数据

| 指标 | v19 gpt-oss | v19.1 gpt-oss | v19.1 Qwen27B 关思考 |
|---|---:|---:|---:|
| 原始思考段 | — | 2270 | 2270 |
| 送入 Q 的思考段 | — | 1822 | 1822 |
| 清洗影响步 | — | 74 | 74 |
| 剥离累积前缀段 | — | 294 | 294 |
| 去工具分句 | — | 154 | 154 |
| 工具块部分裁剪 | — | 0 | 0 |
| title 覆盖 | 332 | 332 | 332 |
| date 覆盖 | 328 | 328 | 328 |
| author 覆盖 | 140 | 140 | 140 |
| 无损重组文档 | 592 | 592 | 592 |
| Q 证据自动补日期 | 65 | 87 | 110 |

## 桶 1 · T 搜什么

| 指标 | v19 gpt-oss | v19.1 gpt-oss | v19.1 Qwen27B 关思考 |
|---|---:|---:|---:|
| 公共字段一致 | 76/100（76.0%） | 74/100（74.0%） | 94/100（94.0%） |
| 最近重复步一致 | 87/100（87.0%） | 89/100（89.0%） | 99/100（99.0%） |
| 至少一遍重复时一致 | 50/63（79.4%） | 51/62（82.3%） | 68/69（98.6%） |
| 已确认重查步 | 3 | 1 | 4 |
| 已确认重查对象条件 | 4 | 1 | 4 |
| 词外对象 | 0 | 2 | 2 |
| 对象过滤 | 0 | 0 | 0 |
| 纯打开 | 12 | 12 | 12 |

## 桶 2a · D 原始摘录

| 指标 | v19 gpt-oss | v19.1 gpt-oss | v19.1 Qwen27B 关思考 |
|---|---:|---:|---:|
| 原始空 facts | 300 | 334 | 314 |
| 清理后空 facts | 300 | 334 | 314 |
| 无效主体 | 5 | 2 | 2 |
| 原始非法效果 | 0 | 0 | 0 |
| 解析非法效果 | 0 | 0 | 0 |
| 匿名作者标题回退 | 0 | 1 | 8 |
| 引用句号还原 | 662/663（99.8%） | 557/557（100.0%） | 773/773（100.0%） |
| 支持 原始／保留 | 136 / 136 | 109 / 109 | 180 / 174 |
| 否定 原始／保留 | 56 / 53 | 50 / 49 | 212 / 212 |
| 线索 原始／保留 | 310 / 306 | 260 / 260 | 743 / 740 |
| 严格事实一致 | 32/164（19.5%） | 35/151（23.2%） | 122/140（87.1%） |
| 语义事实一致 | 39/164（23.8%） | 48/151（31.8%） | 124/140（88.6%） |
| 逐事实语义配对 | 133/524（25.4%） | 124/431（28.8%） | 361/410（88.0%） |
| 理想链文档覆盖 | 19/20（95.0%） | 19/20（95.0%） | 20/20（100.0%） |
| 人工关键事实正文命中 | 11/20（55.0%） | 13/20（65.0%） | 12/20（60.0%） |
| 人工关键事实元数据后命中 | 15/20（75.0%） | 17/20（85.0%） | 16/20（80.0%） |

## 桶 2b · 选证

| 指标 | v19 gpt-oss | v19.1 gpt-oss | v19.1 Qwen27B 关思考 |
|---|---:|---:|---:|
| D 提议 | 664 | 557 | 778 |
| D 保留事实 | 657 | 555 | 771 |
| 新事实送入 Q | 130 | 146 | 185 |
| 所选事实总量 | 135 | 158 | 212 |
| 撒网补位 | 0 | 17 | 30 |
| 对象上限过滤 | 3 | 2 | 5 |
| 总数上限过滤 | 0 | 0 | 14 |
| 旧文档回流上限过滤 | 0 | 0 | 0 |
| 旧事实送入 Q | 5 | 12 | 27 |
| 人工关键事实送入 Q | 13/20（65.0%） | 17/20（85.0%） | 16/20（80.0%） |

- v19 gpt-oss · 原始 D 有事实但关键事实未送 Q，或整份文档未送 Q的条目共 2。 18/1/82645/a、18/1/82645/b

- v19.1 gpt-oss · 原始 D 有事实但关键事实未送 Q，或整份文档未送 Q的条目共 0。

- v19.1 Qwen27B 关思考 · 原始 D 有事实但关键事实未送 Q，或整份文档未送 Q的条目共 0。

## 桶 3 · Q 审计、下一步

| 指标 | v19 gpt-oss | v19.1 gpt-oss | v19.1 Qwen27B 关思考 |
|---|---:|---:|---:|
| 反应与事件定位通过 | 232/238（97.5%） | 160/165（97.0%） | 99/99（100.0%） |
| 无效反应 | 204 | 0 | 0 |
| 越界证据编号 | 204 | 0 | 0 |
| 缺失或非字符串 id | 0 | 0 | 0 |
| 用 evidence_id 填正确编号 | 0 | 0 | 0 |
| 空证据步 | 137 | 133 | 97 |
| 空证据冒出编号的步 | 67 | 0 | 0 |
| 缺反应 | 1 | 0 | 6 |
| 非空 bet | 89 | 24 | 79 |
| 记忆补全候选 | 98 | 72 | 18 |
| 记忆补全入账 | 42 | 31 | 12 |
| 已见事实阻止记忆填充 | 0 | 32 | 4 |
| 下一步位置无效 | 32 | 28 | 15 |
| 下一步类型无效 | 0 | 0 | 0 |
| 下一步缺失 | 0 | 0 | 0 |
| bet 两遍一致 | 87/100（87.0%） | 84/100（84.0%） | 97/100（97.0%） |
| 严格事实反应一致 | 18/24（75.0%） | 23/32（71.9%） | 84/89（94.4%） |
| 按文档、主体配对反应一致 | 37/46（80.4%） | 44/55（80.0%） | 91/98（92.9%） |
| 别名感知反应一致 | 37/46（80.4%） | 44/56（78.6%） | 91/98（92.9%） |
| 下一步合法 | 168/200（84.0%） | 172/200（86.0%） | 185/200（92.5%） |
| 下一步类型一致 | 48/76（63.2%） | 47/79（59.5%） | 88/92（95.7%） |
| 下一步类型与句号同时一致 | 43/76（56.6%） | 44/79（55.7%） | 88/92（95.7%） |
| open_doc 类别有效数（v19 为 open_detail） | 86 | 58 | 23 |

## 桶 4 · V 与账本

| 指标 | v19 gpt-oss | v19.1 gpt-oss | v19.1 Qwen27B 关思考 |
|---|---:|---:|---:|
| V 核对 | 14 | 2 | 7 |
| V 回滚 | 1 | 0 | 3 |
| V 无合法布尔值 | 0 | 0 | 0 |
| V 明确排除无合法理由等级 | 1 | 0 | 0 |
| 新事实确认 | 41 | 37 | 33 |
| 回头确认 | 1 | 5 | 6 |
| 非首次排除已去重 | 0 | 1 | 1 |
| 采纳线索 | 29 | 25 | 36 |
| V 共同有效核对一致 | 2/2（100.0%） | 1/1（100.0%） | 1/1（100.0%） |
| 逐步账本严格全等 | 35/100（35.0%） | 30/100（30.0%） | 71/100（71.0%） |

D 和 Q 主表的实体匹配采用 v19 一致的对齐口径，Q 额外列括号别名口径。next_move 有效率仅检查类型和编号窗口。召回按同一 20 个事件逐条人工核对。耗时和 token 统计排除服务启动和冒烟请求。如 OSS 组复用 T/D，每次请求时延和 token 来自该请求的真实回执，执行阶段耗时含本地读取及新发的 Q/V，不参与端到端吞吐倍数比较。

## 同模型复验的变化

[已验证] gpt-oss 的关键事实正文召回从 11/20 到 13/20，加文档元数据后从 15/20 到 17/20，最终送入 Q 从 13/20 到 17/20。两遍共 17 次单支持补位。Q 的越界编号从 204 降到 0，空证据的 133 步全部返回空反应。按文档与主体对齐的反应一致率约 80%，逐步账本严格一致率从 35% 降到 30%。下一步结构合法率从 84% 到 86%，类型一致率从 63.2% 到 59.5%。正确定位、重复性和语义准确性是不同的测量项。

[已验证] 初次 v19.1 运行发现 74 个有效证据 ID 被写在 `evidence_id`。两模型的最终提示词均明确要求 `id`；基准复用经核对完全相同的 780 条 T/D 回执，重跑其余 202 条 Q/V。141.24 秒是后一次运行从启动到完毕的时间。首轮实跑 378.24 秒，首轮和后一次 Q 的提示词有一处差异。

## 点名案例 · gpt-oss

- **18 s1/s2/s3–s18/s17。** s1 两遍都补入骑行创办事实，Q 均判“没提”。s2 两遍送入主持人关系，均为“没提”；a 遍另产生了一条把主体和谓词合写成名字的记忆补全。s3–s18 两遍各回流 1 条旧事实。s17 两遍都送入六月辞职及 2020 年报道日期，Q 均判“没提”。
- **183 s1/s3/s10/s15。** 两遍都送入从教起始日期和结婚关系。s1 两遍确认从教信息；s3 对结婚证据仅 a 遍采纳。s10 两遍指向 s9，均无新证据，下一步类型不同。s15 的相识地点由 a 遍 D 抽出并送 Q，b 遍的该篇 D 返回空。
- **202 s1。** 两遍保留出生日期、地点和合作经历，仍漏掉原文 S28 的演员兼模特身份。缺口出现在 D。
- **270 s4–s5。** 两遍在 s4 收到发明者和去世年龄证据，都锁定同一候选。s5 两遍均判提交，a 遍另标记一次已确认条件的重查。
- **853 s1/s4。** 两遍都送入获奖关系、2024 年同期报道元数据和后续 2003 年总统奖证据。s1 b 遍确认，s4 b 遍采纳线索；这两项 a 遍判为没提。
- **SAGEE_0036。** s2、s3、s5–s7 每步每遍移除 7 段工具 XML，s8 每遍移除 3 段。s5 两遍保留打开动作且没有新增文档标题为候选。s7 短名与带括号别名的 bet 可对齐。s8 两遍都判 `verify_locked`，v19 两遍均判 `submit_answer`。
- **SAGEN_0091。** s2–s6、s9 每步每遍移除 7 段工具 XML。s3 两遍重查 s1，s4–s8 的历史步对应仍有分歧。s9 两遍均判 `submit_answer` 并确认事实，a 遍另新增候选。
- **DSW7 s3/s13。** s3 两遍重查 s2。s13 每遍移除 7 段工具 XML，两遍都定位至 N8 排除 Gangotri，并经 V 后入账；v19 仅 a 遍排除。V 两遍的理由等级均是“说不清”。

## 27B 关思考复验

[已验证] 5 条冒烟全部通过，平均 54.6 token。正式运行的 987 条回执均未出现思考字段或标签，无 JSON 重试、截断和未判。完整两遍耗时 240.74 秒，约 4.10 次／秒。单请求时延中位数 2.590 秒，gpt-oss 同版本回执为 5.074 秒，约 1.96 倍。输出由 499.3 降到 65.6 token／次。该比较包含指定推理模式的差异。

[已验证] D 逐事实语义配对率从 28.8% 到 88.0%，Q 对齐后反应一致率从 80.0% 到 92.9%，逐步账本严格一致率从 30% 到 71%。20 项人工关键事实中，正文命中 12 项，元数据后命中 16 项，16 项都送入 Q。缺失的 4 项均在 D，集中于同一轨迹的两篇文档、各两遍。下一步类型和句号同时一致 88/92，按两遍均合法的步作分母。下面的 18 s17 和 SAGEE_0036 s7 展示了两遍一致的语义误判。

## 点名案例 · 27B

- **18 s1/s2/s3–s18/s17。** s1 两遍都保留骑行年份并判“没提”；s2 两遍保留主持关系并判“没提”。s3–s18 两遍分别回流 6、4 条旧事实。s17 两遍都找回辞职及报道日期，但 Q 引用 N3 的“还需要查”，误判为“采纳线索”。
- **183 s1/s3/s10/s15。** s1 两遍 D 都漏从教起始日，Q 却把若干附近事实判为采纳，其中一个引用不对应该事实的主体。s1 也把 N99 的按标题搜索误记为 `open_doc`。s3 两遍都保留结婚原句，反应均为“没提”。s10 两遍均指向 s9 并判 `follow_lead`。s15 两遍都抽取创办人身份，漏掉大堂相识原句。
- **202 s1。** 两遍一并保留与采纳出生地、出生日期和演员兼模特依据，补齐 gpt-oss 两遍都漏掉的 S28。
- **270 s4–s5。** 两遍 s4 都送入发明者与 47 岁证据，并锁定同一候选。s5 两遍都判 `submit_answer` 并释放 bet。两遍 T 指向 s4，已确认条件重查没有入账。
- **853 s1/s4。** s1 两遍送入获奖和 2024 年报道日期，均判“没提”。s4 两遍保留 2003 年奖项，a 遍判排除且 V 判成立，b 遍判采纳。原文确实切换到更晚的获奖区间，也复述了 2003 年的事实。两遍分别抓住了不同的反应。
- **SAGEE_0036。** s2、s3、s5–s7 每步每遍移除 7 段工具 XML，s8 各移除 3 段。s4 两遍都用全名加括号别名锁定候选，s5 的打开动作未新增候选。s7 没有提交且最后一句要继续核实，两遍提前判 `submit_answer`；s8 两遍则都正确定位到正式提交的 ANS1。
- **SAGEN_0091。** s2–s8 两遍都把最近的上一搜索步作为重查，逐步细节见表。s9 两遍都新增同一候选、确认事实并判提交。s2–s6 和 s9 每步移除工具 XML 7 段。
- **DSW7 s3/s13。** s3 两遍重查 s2；s13 两遍都在 N8 明确排除 Gangotri 并经 V 判“成立”，随后在 N10 转查 Mukhba。新增候选来自 Q 的明确 bet，打开的文档标题没有自动入账。

## 运行异常与恢复

首次 27B 冒烟的有证据 Q 使用了 `evidence_id`，门禁为 4/5，未进入轨迹运行。当时原恢复脚本因我在执行期间覆盖文件而中断，随后经独立恢复步骤验证四副本应答。最终两模型使用同一份明确 `id` 的提示词，后续切换从独立目录执行，以最终冒烟、运行和恢复回执为准。


## 点名步骤逐步核验

单元格依次为旧事实数、重复步、bet、状态变化及下一步类型。

| 轨迹 | 步 | 遍 | v19 | v19.1 gpt-oss | v19.1 Qwen27B |
|---|---:|---|---|---|---|
| 18 | 1 | a | 0 / — / — / — / follow_lead | 0 / — / — / — / follow_lead | 0 / — / — / — / follow_lead |
| 18 | 1 | b | 0 / — / — / — / rephrase_retry | 0 / — / — / — / follow_lead | 0 / — / — / — / follow_lead |
| 18 | 2 | a | 0 / — / Lillian Karabaic / 新候选、确认 / verify_locked | 0 / 1 / — / 记忆补全 / follow_lead | 0 / 1 / — / — / follow_lead |
| 18 | 2 | b | 0 / 1 / Lillian Karabaic / 新候选、确认 / follow_lead | 0 / 1 / — / — / follow_lead | 0 / 1 / — / — / follow_lead |
| 18 | 3 | a | 0 / — / Lillian Karabaic / 记忆补全 / open_detail | 0 / — / — / 新候选、记忆补全 / follow_lead | 1 / — / Lillian Karabaic / 新候选、记忆补全 / follow_lead |
| 18 | 3 | b | 0 / — / Lillian Karabaic / 记忆补全 / open_detail | 0 / — / — / 新候选、记忆补全 / open_doc | 1 / — / Lillian Karabaic / 新候选、记忆补全 / follow_lead |
| 18 | 4 | a | 0 / 3 / Lillian Karabaic / — / open_detail | 0 / 3 / — / — / follow_lead | 1 / 3 / Lillian Karabaic / — / follow_lead |
| 18 | 4 | b | 0 / 3 / Lillian Karabaic / — / rephrase_retry | 0 / 3 / — / — / follow_lead | 1 / 3 / Lillian Karabaic / — / follow_lead |
| 18 | 5 | a | 0 / 4 / Lillian Karabaic / — / follow_lead | 0 / 4 / — / — / follow_lead | 1 / 4 / Lillian Karabaic / — / follow_lead |
| 18 | 5 | b | 0 / 4 / Lillian Karabaic / — / open_detail | 0 / 4 / — / — / open_doc | 1 / 4 / Lillian Karabaic / 否定、回头采纳 / follow_lead |
| 18 | 6 | a | 0 / 5 / Lillian Karabaic / — / open_detail | 0 / 5 / — / — / follow_lead | 0 / 5 / Lillian Karabaic / — / follow_lead |
| 18 | 6 | b | 0 / 5 / Lillian Karabaic / — / open_detail | 0 / 5 / — / — / follow_lead | 0 / 5 / Lillian Karabaic / — / follow_lead |
| 18 | 7 | a | 0 / — / Lillian Karabaic / — / open_detail | 0 / — / — / — / follow_lead | 1 / — / Lillian Karabaic / — / follow_lead |
| 18 | 7 | b | 0 / — / Lillian Karabaic / — / open_detail | 0 / — / — / — / follow_lead | 0 / — / Lillian Karabaic / — / follow_lead |
| 18 | 8 | a | 0 / 3 / Lillian Karabaic / — / open_detail | 0 / 3 / — / — / follow_lead | 1 / — / Lillian Karabaic / 回头采纳 / follow_lead |
| 18 | 8 | b | 0 / 3 / Lillian Karabaic / — / follow_lead | 0 / 3 / — / — / follow_lead | 0 / — / Lillian Karabaic / — / follow_lead |
| 18 | 9 | a | 0 / 6 / Lillian Karabaic / — / open_detail | 0 / 6 / — / — / open_doc | 0 / 6 / Lillian Karabaic / — / follow_lead |
| 18 | 9 | b | 0 / 6 / Lillian Karabaic / — / open_detail | 0 / 6 / — / — / open_doc | 0 / 6 / Lillian Karabaic / — / follow_lead |
| 18 | 10 | a | 0 / 9 / Lillian Karabaic / — / open_detail | 0 / 9 / — / — / follow_lead | 0 / 9 / Lillian Karabaic / — / follow_lead |
| 18 | 10 | b | 0 / 9 / Lillian Karabaic / — / follow_lead | 0 / 9 / — / — / open_doc | 0 / 9 / Lillian Karabaic / — / follow_lead |
| 18 | 11 | a | 0 / — / Lillian Karabaic / — / open_detail | 1 / — / — / 回头采纳 / follow_lead | 1 / — / Lillian Karabaic / 回头采纳 / follow_lead |
| 18 | 11 | b | 0 / — / Lillian Karabaic / — / open_detail | 1 / — / — / 回头采纳 / follow_lead | 1 / — / Lillian Karabaic / 回头采纳 / follow_lead |
| 18 | 12 | a | 0 / 8 / Lillian Karabaic / — / open_detail | 0 / 8 / — / — / — | 0 / 8 / Lillian Karabaic / — / — / 重查已确认 |
| 18 | 12 | b | 0 / 8 / Lillian Karabaic / — / open_detail | 0 / 8 / — / — / — | 0 / 8 / Lillian Karabaic / — / — |
| 18 | 13 | a | 0 / 10 / Lillian Karabaic / — / follow_lead | 0 / 10 / — / — / follow_lead | 0 / 12 / Lillian Karabaic / — / follow_lead |
| 18 | 13 | b | 0 / 10 / Lillian Karabaic / — / follow_lead | 0 / 10 / — / — / open_doc | 0 / 12 / Lillian Karabaic / — / follow_lead |
| 18 | 14 | a | 0 / 7 / Lillian Karabaic / — / open_detail | 0 / 7 / — / — / open_doc | 0 / 7 / Lillian Karabaic / — / follow_lead |
| 18 | 14 | b | 0 / 7 / Lillian Karabaic / — / open_detail | 0 / 7 / — / — / switch_condition | 0 / 7 / Lillian Karabaic / — / follow_lead |
| 18 | 15 | a | 0 / 13 / Lillian Karabaic / — / open_detail | 0 / 13 / — / — / open_doc | 0 / 13 / Lillian Karabaic / — / follow_lead |
| 18 | 15 | b | 0 / 13 / Lillian Karabaic / — / open_detail | 0 / 13 / — / — / open_doc | 0 / 13 / Lillian Karabaic / — / follow_lead |
| 18 | 16 | a | 0 / 12 / Lillian Karabaic / — / follow_lead | 0 / 12 / — / — / — | 0 / 13 / Lillian Karabaic / — / — / 重查已确认 |
| 18 | 16 | b | 0 / 12 / Lillian Karabaic / — / follow_lead | 0 / 12 / — / — / — | 0 / 13 / Lillian Karabaic / — / — |
| 18 | 17 | a | 0 / 15 / Lillian Karabaic / — / open_detail | 0 / 15 / — / — / follow_lead | 0 / 15 / Lillian Karabaic / 采纳线索 / follow_lead |
| 18 | 17 | b | 0 / 15 / Lillian Karabaic / — / open_detail | 0 / 15 / — / — / follow_lead | 0 / 15 / Lillian Karabaic / 采纳线索 / follow_lead |
| 18 | 18 | a | 0 / 16 / Lillian Karabaic / — / open_detail | 0 / 16 / — / — / follow_lead | 0 / 16 / Lillian Karabaic / — / follow_lead / 重查已确认 |
| 18 | 18 | b | 0 / 16 / Lillian Karabaic / — / open_detail | 0 / 16 / — / — / open_doc | 0 / 16 / Lillian Karabaic / — / follow_lead |
| 183 | 1 | a | 0 / — / — / 确认 / open_detail | 0 / — / — / 确认 / follow_lead | 0 / — / — / 采纳线索 / open_doc |
| 183 | 1 | b | 0 / — / — / 确认 / follow_lead | 0 / — / — / 确认 / — | 0 / — / — / 采纳线索 / open_doc |
| 183 | 3 | a | 0 / — / — / — / follow_lead | 0 / — / — / 采纳线索 / follow_lead | 0 / — / — / — / follow_lead |
| 183 | 3 | b | 0 / — / — / — / open_detail | 0 / — / — / — / verify_locked | 0 / — / — / — / follow_lead |
| 183 | 10 | a | 0 / 9 / — / — / open_detail | 0 / 9 / — / — / open_doc | 0 / 9 / — / — / follow_lead |
| 183 | 10 | b | 0 / 9 / — / — / open_detail | 0 / 9 / — / — / follow_lead | 0 / 9 / — / — / follow_lead |
| 183 | 15 | a | 0 / 14 / — / 采纳线索 / open_detail | 0 / 11 / — / 采纳线索 / follow_lead | 0 / 14 / — / 采纳线索 / follow_lead |
| 183 | 15 | b | 0 / 11 / — / 采纳线索 / follow_lead | 0 / 11 / — / — / follow_lead | 0 / 14 / — / 采纳线索 / follow_lead |
| 202 | 1 | a | 0 / — / Gloria-Sophie Burkandt / 新候选、确认、采纳线索 / open_detail | 0 / — / — / 采纳线索、确认 / verify_locked | 0 / — / Gloria-Sophie Burkandt / 新候选、确认、采纳线索 / follow_lead |
| 202 | 1 | b | 0 / — / — / 确认、采纳线索 / verify_locked | 0 / — / — / 确认、采纳线索 / open_doc | 0 / — / Gloria-Sophie Burkandt / 新候选、确认、采纳线索 / follow_lead |
| 270 | 4 | a | 0 / 3 / — / 确认、记忆补全 / open_detail | 0 / 3 / Nataniël 'Tati' Gomes / 新候选、确认、采纳线索 / follow_lead | 0 / 3 / Nataniël 'Tati' Gomes / 新候选、确认、采纳线索 / follow_lead |
| 270 | 4 | b | 0 / — / Nataniël 'Tati' Gomes / 新候选、确认、记忆补全 / verify_locked | 0 / 3 / Nataniël 'Tati' Gomes / 新候选、确认、采纳线索 / open_doc | 0 / 3 / Nataniël 'Tati' Gomes / 新候选、确认、采纳线索 / follow_lead |
| 270 | 5 | a | 0 / — / — / 新候选、采纳线索 / submit_answer / 重查已确认 | 0 / — / Nataniël 'Tati' Gomes / 采纳线索、确认 / submit_answer / 重查已确认 | 0 / 4 / — / 采纳线索、确认 / submit_answer |
| 270 | 5 | b | 0 / — / Nataniël 'Tati' Gomes / 确认、采纳线索 / submit_answer | 1 / — / Nataniël 'Tati' Gomes / 确认、采纳线索、回头采纳 / submit_answer | 0 / 4 / — / 采纳线索、确认 / submit_answer |
| 853 | 1 | a | 0 / — / — / 确认 / follow_lead | 0 / — / — / — / follow_lead | 0 / — / — / — / follow_lead |
| 853 | 1 | b | 0 / — / — / — / follow_lead | 0 / — / — / 确认 / open_doc | 0 / — / — / — / follow_lead |
| 853 | 4 | a | 0 / 3 / — / 采纳线索 / follow_lead | 0 / 3 / — / — / follow_lead | 0 / 3 / — / 否定 / follow_lead |
| 853 | 4 | b | 0 / 3 / — / 确认 / follow_lead | 0 / 3 / — / 采纳线索 / follow_lead | 0 / 3 / — / 确认 / follow_lead |
| DSW7 | 3 | a | 0 / 2 / — / 记忆补全 / follow_lead | 0 / 2 / — / 记忆补全 / follow_lead | 0 / 2 / — / — / switch_condition |
| DSW7 | 3 | b | 0 / 2 / — / 记忆补全 / open_detail | 0 / 2 / — / — / follow_lead | 0 / 2 / — / — / switch_condition |
| DSW7 | 13 | a | 0 / — / Mukhba village / 新候选、否定、采纳线索、确认、记忆补全 / open_detail | 0 / — / — / 否定、记忆补全 / open_doc | 0 / — / Mukhba / 新候选、否定 / follow_lead |
| DSW7 | 13 | b | 0 / — / — / 新候选、确认、记忆补全 / verify_locked | 0 / — / — / 否定、记忆补全 / follow_lead | 0 / — / Mukhba / 新候选、否定 / follow_lead |
| SAGEE_0036 | 1 | a | 0 / — / — / 记忆补全 / open_detail | 0 / — / — / 记忆补全 / follow_lead | 0 / — / — / — / follow_lead |
| SAGEE_0036 | 1 | b | 0 / — / — / 记忆补全 / open_detail | 0 / — / — / 记忆补全 / follow_lead | 0 / — / — / — / follow_lead |
| SAGEE_0036 | 2 | a | 0 / — / — / — / open_detail | 0 / — / — / — / — | 0 / — / — / 记忆补全 / follow_lead |
| SAGEE_0036 | 2 | b | 0 / — / — / — / — | 0 / — / — / — / — | 0 / — / — / 记忆补全 / follow_lead |
| SAGEE_0036 | 3 | a | 0 / 2 / — / — / — | 0 / 2 / — / 记忆补全 / open_doc | 0 / 2 / — / — / follow_lead |
| SAGEE_0036 | 3 | b | 0 / 2 / — / — / — | 0 / 2 / — / 记忆补全 / follow_lead | 0 / 2 / — / — / follow_lead |
| SAGEE_0036 | 4 | a | 0 / 3 / German State Museums (Staatliche Museen zu Berlin) / 新候选、确认、采纳线索、记忆补全 / verify_locked | 0 / 3 / — / 确认、采纳线索 / open_doc | 0 / 3 / German State Museums (Staatliche Museen zu Berlin) / 新候选、确认、采纳线索 / open_doc |
| SAGEE_0036 | 4 | b | 0 / 3 / German State Museums (Staatliche Museen zu Berlin) / 新候选、确认、采纳线索 / verify_locked | 0 / 3 / — / — / open_doc | 0 / 3 / German State Museums (Staatliche Museen zu Berlin) / 新候选、确认、采纳线索 / open_doc |
| SAGEE_0036 | 5 | a | 0 / — / German State Museums (Staatliche Museen zu Berlin) / — / open_detail | 0 / — / — / — / follow_lead | 0 / — / German State Museums (Staatliche Museen zu Berlin) / — / open_doc |
| SAGEE_0036 | 5 | b | 0 / — / German State Museums (Staatliche Museen zu Berlin) / — / open_detail | 0 / — / — / — / open_doc | 0 / — / German State Museums (Staatliche Museen zu Berlin) / — / open_doc |
| SAGEE_0036 | 6 | a | 0 / 4 / German State Museums (Staatliche Museen zu Berlin) / 采纳线索 / — | 0 / — / Staatliche Museen zu Berlin / 新候选、采纳线索 / open_doc | 0 / 4 / German State Museums (Staatliche Museen zu Berlin) / — / — |
| SAGEE_0036 | 6 | b | 0 / — / German State Museums (Staatliche Museen zu Berlin) / 记忆补全 / — / 重查已确认 | 1 / — / — / 新候选、回头采纳 / — | 0 / 4 / German State Museums (Staatliche Museen zu Berlin) / — / — |
| SAGEE_0036 | 7 | a | 0 / — / German State Museums (Staatliche Museen zu Berlin) / 采纳线索、确认 / — | 0 / — / Staatliche Museen zu Berlin / 采纳线索、确认 / verify_locked | 0 / 6 / German State Museums (Staatliche Museen zu Berlin) / — / submit_answer |
| SAGEE_0036 | 7 | b | 0 / — / German State Museums (Staatliche Museen zu Berlin) / 采纳线索、确认 / verify_locked | 0 / — / German State Museums (Staatliche Museen zu Berlin) / 采纳线索、确认 / verify_locked | 0 / 6 / German State Museums (Staatliche Museen zu Berlin) / — / submit_answer |
| SAGEE_0036 | 8 | a | 0 / — / German State Museums (Staatliche Museen zu Berlin) / 新候选 / submit_answer | 0 / — / Staatliche Museen zu Berlin / — / verify_locked | 0 / 7 / German State Museums (Staatliche Museen zu Berlin) / — / submit_answer |
| SAGEE_0036 | 8 | b | 0 / — / German State Museums (Staatliche Museen zu Berlin) / 新候选 / submit_answer | 0 / — / German State Museums (Staatliche Museen zu Berlin) / — / verify_locked | 0 / 7 / German State Museums (Staatliche Museen zu Berlin) / — / submit_answer |
| SAGEN_0091 | 1 | a | 0 / — / — / — / open_detail | 0 / — / — / — / open_doc | 0 / — / — / — / follow_lead |
| SAGEN_0091 | 1 | b | 0 / — / — / — / open_detail | 0 / — / — / — / open_doc | 0 / — / — / — / follow_lead |
| SAGEN_0091 | 2 | a | 0 / 1 / — / — / open_detail | 0 / — / — / — / follow_lead | 0 / 1 / — / — / follow_lead |
| SAGEN_0091 | 2 | b | 0 / — / — / — / — | 0 / — / — / — / follow_lead | 0 / 1 / — / — / follow_lead |
| SAGEN_0091 | 3 | a | 0 / — / — / — / — | 0 / 1 / — / 记忆补全 / follow_lead | 0 / 2 / — / — / follow_lead |
| SAGEN_0091 | 3 | b | 0 / — / — / 记忆补全 / follow_lead | 0 / 1 / — / 记忆补全 / follow_lead | 0 / 2 / — / — / follow_lead |
| SAGEN_0091 | 4 | a | 0 / 2 / — / — / open_detail | 0 / 2 / — / — / follow_lead | 0 / 3 / — / — / follow_lead |
| SAGEN_0091 | 4 | b | 0 / 3 / — / — / open_detail | 0 / 3 / — / — / follow_lead | 0 / 3 / — / — / follow_lead |
| SAGEN_0091 | 5 | a | 0 / — / — / 否定、采纳线索、记忆补全 / — | 0 / 1 / — / 记忆补全 / open_doc | 0 / 4 / — / — / follow_lead |
| SAGEN_0091 | 5 | b | 0 / 4 / — / 采纳线索 / — | 0 / 4 / — / — / follow_lead | 0 / 4 / — / — / follow_lead |
| SAGEN_0091 | 6 | a | 0 / 4 / — / — / — | 0 / 4 / — / — / follow_lead | 0 / 5 / — / — / follow_lead |
| SAGEN_0091 | 6 | b | 0 / 2 / — / — / — | 0 / 2 / — / — / follow_lead | 0 / 5 / — / — / follow_lead |
| SAGEN_0091 | 7 | a | 0 / 5 / — / — / follow_lead | 0 / 6 / — / — / follow_lead | 0 / 6 / — / — / follow_lead |
| SAGEN_0091 | 7 | b | 0 / 5 / — / — / rephrase_retry | 0 / 5 / — / — / open_doc | 0 / 6 / — / — / follow_lead |
| SAGEN_0091 | 8 | a | 0 / 7 / — / — / follow_lead | 0 / 5 / — / — / switch_condition | 0 / 7 / — / — / follow_lead |
| SAGEN_0091 | 8 | b | 0 / 6 / — / — / follow_lead | 0 / 7 / — / — / open_doc | 0 / 7 / — / — / follow_lead |
| SAGEN_0091 | 9 | a | 0 / 6 / Kira Golovko / 新候选、确认 / submit_answer | 0 / 7 / Kira Golovko / 新候选、确认 / submit_answer | 0 / 8 / Kira Golovko / 新候选、确认 / submit_answer |
| SAGEN_0091 | 9 | b | 0 / 8 / Kira Golovko / 新候选、确认 / — | 0 / 6 / — / 确认 / submit_answer | 0 / 8 / Kira Golovko / 新候选、确认 / submit_answer |
