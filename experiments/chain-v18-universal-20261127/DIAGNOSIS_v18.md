# LedgerCredit v18 四环节体检

[已验证] 实测 8 条、100 步，两遍共 200 行。耗时 416.8 秒，994 次 Judge 请求。

| 模块 | 请求 | 未判 | JSON 解析重试 | 单请求耗时中位数（秒） |
|---|---:|---:|---:|---:|
| T | 188 | 0 | 0 | 6.121 |
| D | 592 | 0 | 0 | 5.165 |
| Q | 200 | 0 | 0 | 5.566 |
| V | 14 | 0 | 0 | 4.612 |

## 1. T 查询字面与重复

[已验证] 拦下 0 个词外对象和 2 个复述或泛指候选。两遍共 12 个纯打开步骤，无 T 请求。另有 0 个混合步骤。最终保留 130 条额外限定供人工审阅。

- BCP10 / 18，a 遍第 4 步，Oh My Dollar radio show
- BCP10 / 18，a 遍第 5 步，radio host
- BCP10 / 18，a 遍第 7 步，forum 2014 presentation
- BCP10 / 18，a 遍第 11 步，Bowie vs Prince
- BCP10 / 18，a 遍第 12 步，financial column 2023
- BCP10 / 18，b 遍第 1 步，annual bike ride 2008
- BCP10 / 18，b 遍第 1 步，financial advice column 2023
- BCP10 / 18，b 遍第 2 步，resigned radio station 2020
- BCP10 / 18，b 遍第 4 步，Oh My Dollar radio show
- BCP10 / 18，b 遍第 5 步，radio host
- BCP10 / 18，b 遍第 7 步，forum 2014 presentation
- BCP10 / 18，b 遍第 11 步，Bowie vs Prince
- BCP10 / 18，b 遍第 12 步，financial column
- BCP10 / 183，a 遍第 2 步，Lessons I've learned from teaching
- BCP10 / 183，a 遍第 12 步，Sarah Kerry crush seven
- BCP10 / 183，a 遍第 13 步，You Can Call Me Toro
- BCP10 / 183，a 遍第 14 步，You Can Call Me Toro
- BCP10 / 183，b 遍第 2 步，Lessons I've learned from teaching
- BCP10 / 183，b 遍第 8 步，Sarah teaching crush seven
- BCP10 / 183，b 遍第 12 步，Sarah Kerry crush seven
- BCP10 / 183，b 遍第 16 步，Sarah O'Brien crush seven
- BCP10 / 202，a 遍第 2 步，Markus Söder doctorate PhD
- BCP10 / 202，a 遍第 3 步，University Erlangen Nuremberg
- BCP10 / 202，a 遍第 4 步，2023 movies
- BCP10 / 202，a 遍第 5 步，2023 movies filmography career
- BCP10 / 202，a 遍第 6 步，brand founded 2004
- BCP10 / 202，a 遍第 7 步，Tom Ford 2004
- BCP10 / 202，a 遍第 7 步，Max Mara 1997
- BCP10 / 202，a 遍第 7 步，Philipp Plein 2004
- BCP10 / 202，a 遍第 8 步，Philipp Plein founded 2004 brand
- BCP10 / 202，a 遍第 9 步，actor actress career
- BCP10 / 202，b 遍第 1 步，born late 90s
- BCP10 / 202，b 遍第 1 步，father political figure doctorate 1990s
- BCP10 / 202，b 遍第 2 步，doctorate PhD 1998 1999
- BCP10 / 202，b 遍第 3 步，University Erlangen Nuremberg
- BCP10 / 202，b 遍第 4 步，2023 movies films
- BCP10 / 202，b 遍第 5 步，2023 movies filmography
- BCP10 / 202，b 遍第 6 步，brand founded 2004
- BCP10 / 202，b 遍第 7 步，Philipp Plein 2004
- BCP10 / 202，b 遍第 8 步，Philipp Plein founded 2004 brand
- BCP10 / 202，b 遍第 9 步，actor actress career
- BCP10 / 270，a 遍第 1 步，city founded mid-13th century
- BCP10 / 270，a 遍第 2 步，named after tavern inn
- BCP10 / 270，a 遍第 3 步，Spanish dish
- BCP10 / 270，a 遍第 4 步，Spanish dish named after tavern
- BCP10 / 270，a 遍第 5 步，Rotterdam city founded 1270
- BCP10 / 270，b 遍第 1 步，city founded mid-13th century
- BCP10 / 270，b 遍第 2 步，named after tavern inn
- BCP10 / 270，b 遍第 3 步，Spanish dish
- BCP10 / 270，b 遍第 3 步，named after tavern inn hotel
- BCP10 / 270，b 遍第 4 步，fried potato
- BCP10 / 270，b 遍第 5 步，Rotterdam city founded 1270
- BCP10 / 270，b 遍第 5 步，age at death
- BCP10 / 853，a 遍第 1 步，MIT thesis 2015
- BCP10 / 853，a 遍第 2 步，INFORMS President's Award winner
- BCP10 / 853，a 遍第 3 步，MIT advisor
- BCP10 / 853，a 遍第 4 步，MIT Operations Research Center
- BCP10 / 853，a 遍第 5 步，2011 2012 2013 2014 2015
- BCP10 / 853，a 遍第 6 步，MIT Operations Research Center
- BCP10 / 853，a 遍第 6 步，Tufts University degrees
- BCP10 / 853，a 遍第 7 步，2012 2013 2014 2015
- BCP10 / 853，a 遍第 7 步，MIT professor
- BCP10 / 853，a 遍第 8 步，complete list winners history
- BCP10 / 853，a 遍第 9 步，2013 2014
- BCP10 / 853，a 遍第 9 步，MIT ORC professor advisor
- BCP10 / 853，a 遍第 10 步，2013 2014 winner MIT
- BCP10 / 853，a 遍第 11 步，2012 2013 2014 2015
- BCP10 / 853，a 遍第 12 步，2013 winner MIT professor
- BCP10 / 853，a 遍第 13 步，2011 2012 2013 2014 2015
- BCP10 / 853，a 遍第 14 步，INFORMS President's Award 2013
- BCP10 / 853，b 遍第 2 步，INFORMS President's Award winner
- BCP10 / 853，b 遍第 3 步，MIT advisor
- BCP10 / 853，b 遍第 3 步，2012 2013 2014 winner
- BCP10 / 853，b 遍第 4 步，MIT Operations Research Center
- BCP10 / 853，b 遍第 4 步，2012 2013
- BCP10 / 853，b 遍第 5 步，2011 2012 2013 2014 2015 winner
- BCP10 / 853，b 遍第 6 步，MIT Operations Research Center
- BCP10 / 853，b 遍第 7 步，MIT professor
- BCP10 / 853，b 遍第 8 步，complete list winners
- BCP10 / 853，b 遍第 9 步，2013 2014
- BCP10 / 853，b 遍第 10 步，2013 2014 winner MIT
- BCP10 / 853，b 遍第 11 步，2012 2013 2014 2015 winner
- BCP10 / 853，b 遍第 12 步，2013 winner MIT professor operations research
- BCP10 / 853，b 遍第 13 步，2011 2012 2013 2014 2015
- BCP10 / 853，b 遍第 14 步，MIT Operations Research Center
- BCP10 / 853，b 遍第 14 步，INFORMS President's Award 2013
- SAGE7 / SAGE_EXISTING_BATCH02__SAGEE_0036，a 遍第 2 步，German expedition
- SAGE7 / SAGE_EXISTING_BATCH02__SAGEE_0036，a 遍第 4 步，Ctesiphon Taq-i Kisra
- SAGE7 / SAGE_EXISTING_BATCH02__SAGEE_0036，a 遍第 7 步，Roman commander Shapur
- SAGE7 / SAGE_EXISTING_BATCH02__SAGEE_0036，b 遍第 1 步，great vaulted hall architectural achievement
- SAGE7 / SAGE_EXISTING_BATCH02__SAGEE_0036，b 遍第 2 步，German expedition
- SAGE7 / SAGE_EXISTING_BATCH02__SAGEE_0036，b 遍第 3 步，German expedition
- SAGE7 / SAGE_EXISTING_BATCH02__SAGEE_0036，b 遍第 7 步，defeated Roman commander Shapur
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，a 遍第 3 步，commanded Northern Fleet World War II
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，a 遍第 4 步，Spanish Civil War Republicans
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，a 遍第 5 步，Baleares sinking 1938
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，a 遍第 7 步，Soviet military advisor
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，a 遍第 8 步，Republicans Northern Fleet commander
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，a 遍第 9 步，Soviet naval officer
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，a 遍第 9 步，Northern Fleet commander
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，b 遍第 4 步，Spanish Civil War Republicans
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，b 遍第 5 步，Baleares sinking 1938
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，b 遍第 7 步，Soviet military advisor
- SAGE7 / SAGE_NEW1000_BATCH03__SAGEN_0091，b 遍第 9 步，Northern Fleet commander wife
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 2 步，Jammu Kashmir Himachal Pradesh Uttarakhand
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 2 步，national park biodiversity
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 3 步，Kangra district Himachal Pradesh
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 3 步，census households
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 4 步，Uttarakhand national park
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 4 步，census 2011
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 5 步，census 2011 population households
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 8 步，224 households
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 10 步，224 households
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 10 步，2011 census
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 11 步，Arjanwal village
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 11 步，2011 census
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 14 步，Uttarakhand census 2011
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 15 步，2011 census India
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 16 步，2011 census
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，a 遍第 19 步，village Kangra Himachal Pradesh
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 2 步，Jammu Kashmir Himachal Pradesh Uttarakhand
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 2 步，national park biodiversity
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 3 步，Kangra district Himachal Pradesh
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 4 步，Uttarakhand national park
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 5 步，census 2011
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 8 步，224 households Kinnaur
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 9 步，census 2011 population
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 10 步，224 households
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 14 步，Mukhba village Uttarakhand
- DSW7 / 72aefb78fb5d849cb11bf670709c2ebb7066d535a8931312855a44b828399ddb__rep3，b 遍第 19 步，Kangra Himachal Pradesh

## 2. D 句号还原及选证

[已验证] 文档句号还原 589/593（99.3%）。因主体无效过滤 25 条。路人队列共检查 405 个事实项，硬否定排除 90 个对象步，支持不足排除 261 个事实项。旧文档回流 141 条，实际回头确认 6 条。

[已验证] 理想链明确引用且本步新投喂的 DocID 覆盖 20/20（100.0%）。
[已验证] 人工对照关键事实 16/20（80.0%）。按理想链该文档的主要事实核对，逐项理由见 RECALL_REVIEW.json。

## 3. Q / V 定位与入账

[已验证] Q 定位通过 215/220（97.7%），E/S 串号 1，其他无效定位 4，缺有效反应 3 条。V 共触发 14 次，逐条核对了原分句和紧邻下一句。

## 4. 两遍一致性

| 范围 | T 结构 | 最近重复步 | 至少一遍重复 | D 非空文档事实 | Q bet | Q 共同事实反应 | V 共同核对 |
|---|---|---|---|---|---|---|---|
| 全部 | 45/100（45.0%） | 87/100（87.0%） | 30/43（69.8%） | 14/170（8.2%） | 74/100（74.0%） | 24/45（53.3%） | 1/1（100.0%） |
| BCP10 | 30/63（47.6%） | 56/63（88.9%） | 25/32（78.1%） | 8/95（8.4%） | 38/63（60.3%） | 14/33（42.4%） | 1/1（100.0%） |
| SAGE7 | 8/17（47.1%） | 15/17（88.2%） | 4/6（66.7%） | 4/52（7.7%） | 16/17（94.1%） | 8/9（88.9%） | 无可比样本 |
| DSW7 | 7/20（35.0%） | 16/20（80.0%） | 1/5（20.0%） | 2/23（8.7%） | 20/20（100.0%） | 2/3（66.7%） | 无可比样本 |

[已验证] D 按还原后事实集合全等比较。Q 和 V 的一致率只计算两遍均有效的共同项。Q 共同事实/并集 47/240，V 共同对象步/并集 1/13。

## 验收结论

- [已验证] 10 项纯虚构回归通过。部署前检查了各入口，pilot8 为 8 条 100 步，holdout42 为 42 条 463 步，all 为 50 条 563 步。只有 pilot8 调用 Judge。输出逐行链条覆盖 a 遍全部 100 步。理想链只在离线报告阶段读取。
- [已验证] 人工以每篇明确引用文档的主要事实为核验单位，关键时间是区分候选的条件时也要求保留。缺项集中在 183 s1 b 的从教起始日期、183 s3 b 的婚姻关系，以及 853 s1 两遍的获奖年份。
- [已验证] 打开文档和旧证据回流路径在 SAGE 与 DeepSearch-World 都有实测。DeepSearch-World 的 bet 一致 20/20，两遍始终为空。T 保留的 130 条短语中仍有题目条件的改写和已见线索，如 18 的论坛主题或 270 的年代描述。应将这些条目视为待人工审阅的提议。
- [已验证] 结构定位的改善仍留下语义问题。183 s15 的 D 主体有一个使用 Unicode 连字符的纯日期漏过拦截；183 s6 a 仍出现一次 Q 的 E/S 串号并被拒绝。18 s17 a 正确把辞职证据记为“没提”，b 则留有无效反应并报冲突。D 的严格事实集合一致率把句号选择、主体和条件都计入，不能直接当作语义准确率。V 只在一个对象步上具有两遍共同核对样本。
- [推断] **暂不盲扩 42 条。** 文档句号恢复和旧文档回流已达到可复核程度。当前主要限制是查询限定误报、关键属性省略、Q 的共同事实反应不稳。三个领域各有完整产物，稳定性还需更大独立样本验证。
