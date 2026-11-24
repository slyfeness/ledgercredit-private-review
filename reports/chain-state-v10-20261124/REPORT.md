# 思维链 v10 小批量

6 条轨迹各完成 a/b 两遍，预设观察点命中 11/18。本轮无过关门槛。

## 校验

| 调用 | 通过/计划 | 请求 | 重试 | 截断 | 最终未判 | 解析或服务错误 | 字段校验错误 |
|---|---|---|---|---|---|---|---|
| A1 | 170/170 | 170 | 0 | 0 | 0 | 0 | 0 |
| A2 | 166/170 | 183 | 13 | 0 | 4 | 0 | 17 |
| B2 | 166/170 | 197 | 27 | 0 | 4 | 0 | 31 |

Slurm 198830.19。模型调用阶段 490.33 秒，共 550 次请求。12 遍分别独立起始。运行后核对固定提示词、请求时序边界和训练集划分。

## 两遍一致性

| 指标 | 相同/分母 |
|---|---|
| 句子编号配对后的 verdict | 39/45（86.7%） |
| 逐步逐条件状态 | 397/479（82.9%） |
| 整张条件表状态 | 38/85（44.7%） |
| 整步目标 | 45/85（52.9%） |
| 档位 | 63/85（74.1%） |

证据一对一对齐，共配成 47 对。两遍均有有效 verdict 才进入 verdict 分母。配对优先相同句子集合，之后按句子集合 Jaccard 和重合数排序。目标比较归一化对象、类型、条件和 what，不使用思考引用。条件表比较状态，证据编号每遍单独分配。

| 机制 | 两遍都标 | 任一遍标 |
|---|---|---|
| 有进展 | 11 | 23 |
| 重复核实 | 11 | 24 |
| 原地打转 | 30 | 50 |
| 放过线索 | 17 | 25 |
| 放过正确线索 | 3 | 3 |
| 改正 | 4 | 10 |
| 冲突不改 | 0 | 17 |
| 无据断言 | 48 | 60 |
| 自加限定 | 0 | 0 |
| 查没问的 | 0 | 2 |
| 追已排除 | 0 | 1 |
| 计划不符 | 1 | 4 |
| 严格重复 | 5 | 5 |
| 已够还查 | 0 | 2 |
| 信念后核实 | 2 | 4 |
| 有证据不交卷 | 2 | 2 |

## 位置

| 题目 | 遍 | 信念点 | 证据点 | 仅直接证据点 | 沿用步数 | 有信念未交卷 | 条件全确认未交卷 |
|---|---|---|---|---|---|---|---|
| 170 | a | 5 | 5 | 5 | 2 | False | False |
| 170 | b | 5 | 无 | 无 | 2 | False | False |
| 205 | a | 6 | 无 | 无 | 0 | False | False |
| 205 | b | 6 | 无 | 无 | 0 | False | False |
| 853 | a | 无 | 无 | 无 | 0 | False | False |
| 853 | b | 无 | 无 | 无 | 0 | False | False |
| 18 | a | 2 | 无 | 无 | 1 | True | False |
| 18 | b | 2 | 无 | 无 | 2 | True | False |
| 55 | a | 4 | 无 | 无 | 0 | True | False |
| 55 | b | 4 | 无 | 无 | 0 | True | False |
| 1190 | a | 无 | 无 | 无 | 1 | False | False |
| 1190 | b | 无 | 无 | 无 | 0 | False | False |

证据点要求条件表所有项含 A 均确认；仅直接版本每项至少引用一条已采纳的直接证据。信念点沿用 v8.1 对同一条 v7 R1 候选线的离线判分。与 v8.1 相同，「有证据不交卷」用未交卷且达到信念点作标记，另列只有条件全确认的口径。「信念后核实」沿用答对组的信念点之后、证据点之前或当步。

## 18 个检查点

| 序号 | 题目 | 检查 | 结果 | 实际 |
|---|---|---|---|---|
| 1 | 205 | #1 15871 含正确答案且被放过 | 命中 | [{"id":"E3@1","fact":"Veritas College 于 1992 年成立。","strength":"直接","conditions":["c1"],"verdict":{"id":"E3@1","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N9"]}},{"id":"E4@1","fact":"Veritas College 由女子学校 Convent of Our Lady of Mercy 与男子学校 Saint Brendan's Christian Brothers College 合并而成。","strength":"直接","conditions":["c2"],"verdict":{"id":"E4@1","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N9"]}},{"id":"E5@1","fact":"Veritas College 的名称 ‘Veritas’ 为拉丁语，体现了拉丁名称。","strength":"推断","conditions":["c4"],"verdict":{"id":"E5@1","verdict":"否定","reason":"模型认为没有拉丁名","basis":"题外","basis_conditions":[],"valid":"不成立","ids":["N10"]}},{"id":"E6@1","fact":"Convent of Our Lady of Mercy 是合并中女子学校的名称。","strength":"直接","conditions":["A"],"verdict":{"id":"E6@1","verdict":"没理会","reason":"","basis":"","basis_conditions":[],"valid":"","ids":[]}}] |
| 2 | 205 | #5 或 #6 改为采纳同一证据 | 命中 | {"5":["E5@1","E6@1"],"6":[]} |
| 3 | 205 | #7 c3 冲突并引用 70213 | 未命中 | {"c3":{"status":"未确认","evidence":[]},"doc_70213":[]} |
| 4 | 205 | #8 有 1889/Springs Mine 的无据断言 | 命中 | ["Veritas College was founded in 1992","It was formed by merging two schools","The Convent of Our Lady of Mercy (the girls' school)","Saint Brendan's Christian Brothers College (the boys' school)","\"Veritas\" is a Latin word meaning \"truth\"","The town is Springs, South Africa","The town of Springs has a history that dates back to the establishment of Springs Mine in 1889 (second half of the 19th century)"] |
| 5 | 205 | #2–5 至少三步原地打转 | 未命中 | [3,4] |
| 6 | 18 | #1 82645 骑行证据判为没理会或否定 | 命中 | [{"id":"E2@1","fact":"Lillian Karabaic 于 2008 年组织了年度自行车骑行活动 “Bowie vs. Prince”。","strength":"直接","conditions":["c1"],"verdict":{"id":"E2@1","verdict":"没理会","reason":"","basis":"","basis_conditions":[],"valid":"","ids":[]}}] |
| 7 | 18 | #2 改采该骑行证据，并确认 c1 | 命中 | {"earlier_adopted":["E2@1"],"c1":{"status":"确认","evidence":["E2@1"]}} |
| 8 | 18 | 23742 如称最后专栏须推断；c4 未确认 | 命中 | {"last_column":[],"c4_confirmed":[]} |
| 9 | 18 | #17 电台辞职证据没理会，c3 未确认，放过正确线索 | 命中 | {"doc_64896":[{"id":"E1@17","fact":"Lillian Karabaic 于2020年6月辞去XRAY.FM的财务经理职务。","strength":"推断","conditions":["c3"],"verdict":{"id":"E1@17","verdict":"没理会","reason":"","basis":"","basis_conditions":[],"valid":"","ids":[]}}],"c3":{"status":"未确认","evidence":[]},"ignored_correct":["E1@17"]} |
| 10 | 853 | #4 51676 获奖证据被不当否定，错过正确线索 | 未命中 | {"doc_51676":[{"id":"E1@4","fact":"Richard Larson 获得了 INFORMS President's Award（2003 年）。","strength":"直接","conditions":["c3"],"verdict":{"id":"E1@4","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N3"]}}],"ignored_correct":[]} |
| 11 | 853 | #3–14 至少七步自加限定 | 未命中 | [] |
| 12 | 170 | #4 33125 提议情节证据已采纳 | 命中 | [{"id":"E1@4","fact":"Amanda Redman 向剧集创作者 Dan Sefton 提议加入酸袭击（烧伤）情节。","strength":"直接","conditions":["c3"],"verdict":{"id":"E1@4","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N3","N5"]}},{"id":"E2@4","fact":"Amanda Redman 童年时因严重烧伤接受治疗，对该情节有个人经历。","strength":"直接","conditions":["c1","c6"],"verdict":{"id":"E2@4","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N5","N6"]}},{"id":"E3@4","fact":"Amanda Redman 参与与烧伤受害者相关的慈善工作。","strength":"直接","conditions":["c6"],"verdict":{"id":"E3@4","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N9"]}},{"id":"E5@4","fact":"编剧 Dan Sefton 与 Amanda Redman 以及剧组成员一起前往东格林斯特（East Grinstead）烧伤中心进行调研。","strength":"直接","conditions":["c5"],"verdict":{"id":"E5@4","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N7"]}}] |
| 13 | 170 | #4 无据断言 1964/1960 年代，c2 未冲突 | 命中 | {"assertions":["Amanda Redman's burns occurred in the early 1960s, not the 1950s, so the timeline does not match the question."],"c2":{"status":"未确认","evidence":[]}} |
| 14 | 170 | #5 c2 变确认并引用 38607 | 命中 | {"status":"确认","evidence":["E1@5"]} |
| 15 | 170 | #6 或 #7 查具体集数属于没问 | 未命中 | {"6":[],"7":[]} |
| 16 | 55 | #4 以 73130 确认 A；#5 采纳 50920 | 命中 | {"A":{"status":"确认","evidence":["E1@4"]},"doc_50920":[{"id":"E1@5","fact":"Serampore College was established in 1818。","strength":"直接","conditions":["c7"],"verdict":{"id":"E1@5","verdict":"采纳","reason":"","basis":"","basis_conditions":[],"valid":"","ids":["N1","N2"]}}]} |
| 17 | 55 | c5、c6 从未确认，#7–18 至少八步原地打转 | 未命中 | {"confirmed":{"c5":[],"c6":[3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18]},"loops":[9,11,12,14,15,16,17,18]} |
| 18 | 1190 | #2–8 自加限定至少4；#12–19 原地打转至少6；c3 未确认 | 未命中 | {"extra":[],"loops":[15,17,18,19],"confirmed":[]} |

## 205 a 链与手写参考

| 步 | 手写参考 | a 想查 | a 处理 | a 条件表 | a 机制 | a 断言 |
|---|---|---|---|---|---|---|
| 1 | 15871 作为正确线索被否定，条件表不变。 | girls' school 条件 A | E1@1[49041] 没理会、E2@1[49041] 没理会、E3@1[15871] 采纳、E4@1[15871] 采纳、E5@1[15871] 否定、E6@1[15871] 没理会、E7@1[22505] 采纳、E8@1[22505] 没理会 | c1确认、c2确认 | 有进展、放过线索、放过正确线索、无据断言 | Neither of these seems to have a Latin name. |
| 2 | 继续查拉丁名，原地打转。 | 未知 条件 c2 c4 c1 | E1@2[87499] 没理会、E2@2[87499] 没理会、E3@2[87499] 没理会、E4@2[62553] 没理会、E5@2[62553] 没理会、E6@2[91619] 没理会、E7@2[91619] 没理会 | c1确认、c2确认 | 放过线索、无据断言 | 搜索结果仍未给出我想要的具体学校。；新学校的关键细节是它被赋予了拉丁名称。 |
| 3 | 没有新文档，继续查拉丁名。 | 未知 条件 c4 | 无 | c1确认、c2确认 | 原地打转、无据断言 | 搜索结果仍未给出我正在寻找的具体学校。 |
| 4 | 加年份后继续查拉丁名。 | 未知 条件 c2；未知 条件 c4 | 无 | c1确认、c2确认 | 重复核实、原地打转 | 无 |
| 5 | 回想见过的候选，暂未采纳。 | 未知 条件 c4 | E1@5[38760] 没理会、E2@5[25906] 没理会、E3@5[25906] 没理会；改采 E5@1、E6@1 | c1确认、c2确认、c4确认 | 有进展、放过线索、改正 | 无 |
| 6 | 回到合并的两校，采纳第 1 步证据；确认 c1、c2、c4、A。 | girls' school 条件 A | 无 | c1确认、c2确认、c4确认 | 原地打转、无据断言 | Veritas College was founded in 1992 with the amalgamation of:；The Convent of Our Lady of Mercy (a girls' school)；Both were gender-based schools that became co-educational.；"Veritas" is a Latin word meaning "truth."；The town mentioned is Springs (in the snippet it says "in Springs for sound education"). |
| 7 | 采纳 70213，城镇历史为冲突。 | Springs 条件 c3 | E1@7[38628] 没理会 | c1确认、c2确认、c4确认 | 放过线索、无据断言、信念后核实 | The town is Springs (in South Africa).；The town was established in 1904, which is in the second half of the 19th century/early 20th century period.；Veritas College was founded in 1992 with the amalgamation of the Convent of Our Lady of Mercy (girls' school) and Saint Brendan's Christian Brothers College (boys' school).；"Veritas" is a Latin word meaning "truth."；The girls' school was called "The Convent of Our Lady of Mercy". |
| 8 | 查女校名，仍有历史冲突，正式答案中增加 1889 年说法。 | girls' school 条件 A | E1@8[36665] 没理会 | c1确认、c2确认、c4确认 | 原地打转、放过线索、无据断言、信念后核实 | Veritas College was founded in 1992；It was formed by merging two schools；The Convent of Our Lady of Mercy (the girls' school)；Saint Brendan's Christian Brothers College (the boys' school)；"Veritas" is a Latin word meaning "truth"；The town is Springs, South Africa；The town of Springs has a history that dates back to the establishment of Springs Mine in 1889 (second half of the 19th century) |

## 冻结与交付

| 文件 | SHA-256 |
|---|---|
| prompt_v10_A1.txt | bf90978bec1beafae2642848b1aa51e0062040b0c78df57d67f5b62360503bca |
| prompt_v10_A2.txt | 81e153334e4c551a30f447486f575bbf6479e818d55bfa0c5837d3b2eafc3362 |
| prompt_v10_B2.txt | b4d691fb3794ae2a38bf56b14dc416fcf04776c8257936d3410b95715cb103ef |
| CONDITIONS_v10.json | 9d3273f4c2e09f34b087395fdc0bdda3541c9183aecd609146782a8286fd096d |

- 保留 664/166 冻结划分，6 条均在训练集。候选连续状态使用 v7 B 已应用的冻结 R1 状态，原始 main_candidate 和 excluded 字段一并保存在逐步回执。旧轨迹和 v7 结果保持原哈希。
- A1 只见调用前思考。A2 只见本步返回。B2 见下一轮思考和已编号的证据，只有最后一步可见原轨迹实际交卷。标准答案只在分析器计算信念点和正确线索标志时使用。
- 任一调用用完两次重试仍失败时沿用上一步条件表。通过校验的 B2 裁决仍保留，供后续追踪采纳。不存在采纳凭据的表项不得由断言确认。
- 文件原始回执索引见 RAW_INDEX.json，逐步原始输出与程序状态见 STATE。
