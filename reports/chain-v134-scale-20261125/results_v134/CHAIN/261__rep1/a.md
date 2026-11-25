# 261__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：research paper Harran University emotion 13.53 percent six tables 2012-2022
- 返回：新 5 旧 0
  - E1@1 [70244] 该研究论文的日期为 2017-03-15，满足写作时间在 2012 至 2022 年之间的条件。（关于 文档中的研究论文；c1+；直接）
  - E2@1 [50424] 该论文发表于2022年3月10日，符合2012至2022年之间撰写的条件。（关于 Journal Top 100；c1+；直接）
  - E3@1 [50424] 该论文的作者有三位：Mohammad Hemmat Esfe、S Ali Eftekhari、Davood Toghraie，未满足仅两位作者的条件。（关于 Journal Top 100；c2−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c4 c5 A
- 查询：emotion 13.53 percent table research paper Harran University 2023
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：文档中的研究论文｜c1 c4 c5
- 查询：Harran University academic staff research paper 2012-2022 tables emotion
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #4
- 想查：文档中的研究论文｜c5 A
- 查询："13.53" percent emotion table research paper
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：another paper in the Journal of Baltic Science Education (2016‑2023)｜c3
- 查询：Journal of Baltic Science Education 2016-2023 research paper
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #6
- 想查：文档中的研究论文｜c5 A（限定：anger anxiety sadness happy）
- 查询：six tables research paper emotion anger anxiety sadness happy
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：文档中的研究论文｜c5 A（限定：emotion recognition）
- 查询："13.53" table emotion recognition study
- 返回：新 3 旧 2
  - E1@7 [49472] 该研究论文发表于 2018 年 5 月 22 日，满足 2012–2022 年间撰写的条件。（关于 《Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study》；c1+；直接）
  - E2@7 [49472] 该研究论文有四位作者（Tahnée Engelen、Minye Zhan、Alexander T Sack、Beatrice de Gelder），不符合仅两位作者的条件。（关于 《Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study》；c2−；直接）
  - E3@7 [49472] 文档中给出的标题即为研究论文的名称：Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study。（关于 《Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study》；A+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c5 A
- 查询：13.53 emotion research paper table percentage
- 返回：新 1 旧 4
  - E1@8 [48405] 该研究论文的日期为 2020-01-30，符合 2012 至 2022 年之间撰写的条件。（关于 《National survey: Students' feelings about high school are mostly negative》的研究论文；c1+；直接）
- 处理：E1@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c1 c4
- 查询：Harran University researchers publications 2012-2022
- 返回：新 2 旧 3
  - E1@9 [88698] Mehmet Diyaddin Yaşar 是 Harran University 的教职员工（邮件地址为 mdiyaddinyasar@harran.edu.tr，且所属单位为 Fen Bilgisi Eğitimi）。（关于 Mehmet Diyaddin Yaşar；c4+；直接）
  - E2@9 [72996] 《Science and Diplomacy》于 2012 年 9 月发表，符合“2012–2022 年间撰写”的条件。（关于 《Science and Diplomacy》；c1+；直接）
- 处理：E1@9 没理会；E2@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #10
- 想查：未知｜A
- 查询：13.53% emotion research table six tables
- 返回：新 2 旧 3
- 处理：E1@9 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、改正。档位 有进展（两遍不一致，低置信）

## #11
- 想查：未知｜c5 A（限定：anger）
- 查询："13.53" anger emotion table
- 返回：新 4 旧 1
  - E1@11 [93114] 文中作者为 Elizabeth Dougherty，只有一位作者。（关于 Elizabeth Dougherty；c2−；直接）
  - E2@11 [93114] 文中日期为 2025-01-01，超出 2012–2022 年的写作时间范围。（关于 《Anger Management》；c1−；直接）
- 处理：E1@11 没理会；E2@11 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #12
- 想查：未知｜c3 c4 A
- 查询：Journal of Baltic Science Education Harran University researcher
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：未知｜c5 A（限定：emotion recognition）
- 查询：emotion recognition table 13.53% study research
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #14
- 想查：未知｜A（限定：Turkey；emotion recognition accuracy）
- 查询：emotion recognition accuracy table six tables research paper Turkey
- 返回：新 3 旧 2
  - E1@14 [29803] 该论文的日期是 2011-11-29，不在 2012 至 2022 年之间。（关于 VIEW Journal of European Television History and Culture；c1−；直接）
  - E2@14 [58709] 该论文的出版日期为 2022‑08‑23，落在 2012–2022 年之间。（关于 《The influence of in-groups and out-groups on the theory-of-mind processing: evidence from different ethnic college students》；c1+；直接）
  - E3@14 [58709] 该论文的作者列为 Tingyu Zhu、Lijin Zhang、Meiqiu Xiang、Xiujuan Wu，共四人，而不是两人。（关于 《The influence of in-groups and out-groups on the theory-of-mind processing: evidence from different ethnic college students》；c2−；直接）
- 处理：E1@14 没理会；E2@14 没理会；E3@14 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #15
- 想查：未知｜c5 A（限定：anger）
- 查询：13.53 percent anger emotion table research
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #16
- 想查：未知｜A
- 查询：Harran University emotion research paper 2012-2022
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #17
- 想查：未知｜c5 A
- 查询："13.53" research paper table emotion
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：未知｜c5（限定：emotion recognition）
- 查询：emotion recognition 13.53% study
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #19
- 想查：未知｜c5 A
- 查询：13.53 emotion table six tables research paper
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

