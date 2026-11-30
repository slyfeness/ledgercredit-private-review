# 261__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：research paper Harran University emotion 13.53 percent six tables 2012-2022
- 返回：新 5 旧 0
  - E1@1 [50424] 该研究论文的日期是 2022-03-10，落在 2012 至 2022 年之间。（关于 《Journal Top 100》；c1+；直接）
  - E2@1 [50424] 该研究论文的作者有三位（Mohammad Hemmat Esfe、S Ali Eftekhari、Davood Toghraie），而非两位。（关于 《Journal Top 100》；c2−；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—（相连：Harran University[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：在一张表格中，情绪的比例为13.53%。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：emotion 13.53 percent table research paper Harran University 2023
- 返回：新 4 旧 1
  - E1@2 [48605] 该文档的日期为 2018-03-12，位于 2012 至 2022 年之间。（关于 《The Best Books on Emotions》；c1+；直接）
  - E2@2 [48605] 该文档只有一位作者 Tiffany Watt Smith，不符合两位作者的条件。（关于 《The Best Books on Emotions》；c2−；直接）
  - E3@2 [30837] 该研究论文的日期为 1999-01-01，不在 2012‑2022 年之间。（关于 《Witnessing excellence in action: the 'other-praising' emotions of elevation, gratitude, and admiration》；c1−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会
- 答案链：—（相连：Harran University[c4]、Journal of Baltic Science Education[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c4 c5 A
- 查询：Harran University academic staff research paper 2012-2022 tables emotion
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：情绪的比例为13.53%。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询："13.53" percent emotion table research paper
- 返回：新 3 旧 2
  - E1@4 [30554] 该书仅有作者 Richard J Davidson，未满足两位作者的条件（关于 The Emotional Life of Your Brain；c2−；直接）
  - E2@4 [30554] 该书出版日期为 2012-12-24，符合 2012 至 2022 年之间的要求（关于 The Emotional Life of Your Brain；c1+；直接）
  - E3@4 [98140] 该论文的日期为 2017-04-06，位于 2012 至 2022 年之间。（关于 Good vibrations: A review of vocal expressions of positive emotions；c1+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
- 答案链：—（相连：Journal of Baltic Science Education[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c3
- 查询：Journal of Baltic Science Education 2016-2023 research paper
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：anger anxiety sadness happy）
- 查询：six tables research paper emotion anger anxiety sadness happy
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Harran University[c4]、Journal of Baltic Science Education[c3]、13.53 % emotion value[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：在搜索中使用了数字13.53。
- 机制：原地打转、自加限定、无据断言。档位 跑偏

## #7
- 想查：未知｜c5 A
- 查询："13.53" table emotion recognition study
- 返回：新 3 旧 2
  - E1@7 [49472] 该研究论文的出版日期为 2018-05-22，位于 2012 至 2022 年之间。（关于 Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study；c1+；直接）
  - E2@7 [49472] 该研究论文的作者有四位，而不是两位。（关于 Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study；c2−；直接）
- 处理：E1@7 没理会；E2@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：在一个表格中，一个情绪的比例为13.53%。
- 机制：原地打转、无据断言。档位 无进展

## #8
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：13.53 emotion research paper table percentage
- 返回：新 1 旧 4
  - E1@8 [48405] 该研究论文的出版日期为2020-01-30，位于2012至2022年之间。（关于 《National survey: Students' feelings about high school are mostly negative》；c1+；直接）
- 处理：E1@8 没理会
- 答案链：—（相连：Harran University[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #9
- 想查：未知｜c1 c4
- 查询：Harran University researchers publications 2012-2022
- 返回：新 2 旧 3
  - E1@9 [88698] Mehmet Diyaddin Yaşar 是 Harran 大学的教职员工（通过其 @harran.edu.tr 邮箱可推断）。（关于 Mehmet Diyaddin Yaşar；c4+；推断）
  - E2@9 [72996] Science and Diplomacy 于 2012 年 9 月出版，符合 2012‑2022 年间撰写的条件。（关于 《Science and Diplomacy》（2012年9月）；c1+；直接）
  - E3@9 [72996] Science and Diplomacy 于 2013 年 3 月出版，符合 2012‑2022 年间撰写的条件。（关于 《Science and Diplomacy》（2013年3月）；c1+；直接）
  - E4@9 [72996] Science and Diplomacy 于 2012 年 6 月出版，符合 2012‑2022 年间撰写的条件。（关于 《Science and Diplomacy》（2012年6月）；c1+；直接）
- 处理：E1@9 没理会；E2@9 没理会；E3@9 没理会；E4@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：在查询中使用了数值13.53%。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #10
- 想查：未知｜c5 A
- 查询：13.53% emotion research table six tables
- 返回：新 2 旧 3
- 处理：E1@9 现在采纳
- 答案链：—（相连：Harran University[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：搜索确切短语 "13.53"。
- 机制：有进展、改正、无据断言。档位 有进展

## #11
- 想查：未知｜c5 A（限定：anger）
- 查询："13.53" anger emotion table
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：Journal of Baltic Science Education[c3]、Harran University[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #12
- 想查：未知｜c3 c4 A
- 查询：Journal of Baltic Science Education Harran University researcher
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：未知｜c5 A
- 查询：emotion recognition table 13.53% study research
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Turkey[c4]、Harran University[c4]、emotion recognition[c5]、six tables[c5]、research paper (2012‑2022, two authors)[c1 c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #14
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：emotion recognition accuracy table six tables research paper Turkey
- 返回：新 3 旧 2
  - E1@14 [29803] 该论文的日期为 2011‑11‑29，不在 2012‑2022 范围内。（关于 该研究论文（VIEW Journal of European Television History and Culture）；c1−；直接）
  - E2@14 [58709] 该研究论文的日期为2022-08-23，位于2012至2022之间。（关于 该研究论文（《The influence of in-groups and out-groups on the theory-of-mind processing: evidence from different ethnic college students》）；c1+；直接）
  - E3@14 [58709] 作者列表包含四位作者（Tingyu Zhu、Lijin Zhang、Meiqiu Xiang、Xiujuan Wu），未满足仅两位作者的条件。（关于 该研究论文（《The influence of in-groups and out-groups on the theory-of-mind processing: evidence from different ethnic college students》）；c2−；直接）
- 处理：E1@14 没理会；E2@14 没理会；E3@14 没理会
- 答案链：—（相连：13.53% anger emotion reported in a table[c5]、Harran University[c4]、Journal of Baltic Science Education[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：搜索确切值“13.53”。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #15
- 想查：未知｜c5（限定：anger）
- 查询：13.53 percent anger emotion table research
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Harran University[c4]、《The Best Books on Emotions》[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：模型关注了数值 13.53%。；模型将 Harran University 作为作者所在的学术机构进行检索。
- 机制：原地打转、自加限定、无据断言。档位 跑偏

## #16
- 想查：未知｜c1 c4 A
- 查询：Harran University emotion research paper 2012-2022
- 返回：新 1 旧 4
  - E1@16 [62671] 文档中标注的日期为 2018-07-03，落在 2012‑2022 年之间。（关于 《Psychology Faculty Articles and Research》；c1+；直接）
  - E2@16 [62671] 文档中出现 “Submissions from 2020”，表明有论文在 2020 年提交，属于 2012‑2022 年区间。（关于 《Psychology Faculty Articles and Research》；c1+；直接）
- 处理：E1@16 没理会；E2@16 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：尝试搜索确切数值“13.53”。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #17
- 想查：未知｜c5 A
- 查询："13.53" research paper table emotion
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：搜索使用了数值13.53%。
- 机制：原地打转、无据断言。档位 无进展

## #18
- 想查：未知｜c5 A
- 查询：emotion recognition 13.53% study
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：在一张表格中，情绪的比例为13.53%。
- 机制：原地打转、无据断言。档位 无进展

## #19
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：13.53 emotion table six tables research paper
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

