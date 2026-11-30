# 261__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：research paper Harran University emotion 13.53 percent six tables 2012-2022
  - 拿到 E1@1 [50424] 该研究论文的出版日期为 2022-03-10，符合 2012 至 2022 年之间的要求。（关于 Journal Top 100；c1+；直接）
  - 拿到 E2@1 [50424] 该研究论文的作者有 Mohammad Hemmat Esfe、S Ali Eftekhari、Davood Toghraie，共三人，不符合仅两位作者的条件。（关于 Journal Top 100；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c4 c5 A
- 查询：emotion 13.53 percent table research paper Harran University 2023
  - 拿到 E1@2 [48605] 《The Best Books on Emotions》出版于 2018 年，落在 2012–2022 年之间。（关于 《The Best Books on Emotions》；c1+；推断）
  - 拿到 E2@2 [48605] 《The Best Books on Emotions》只有一位作者 Tiffany Watt Smith，未达到两位作者的要求。（关于 《The Best Books on Emotions》；c2−；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #3
- 追：文档中的研究论文｜c1 c4 c5
- 查询：Harran University academic staff research paper 2012-2022 tables emotion
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #4
- 追：文档中的研究论文｜c5 A
- 查询："13.53" percent emotion table research paper
  - 拿到 E1@4 [30554] 该书的出版日期为 2012‑12‑24，落在 2012 至 2022 年之间。（关于 《The Emotional Life of Your Brain: How Its Unique Patterns Affect the Way You Think, Feel, and Live--and How You Can Change Them》；c1+；直接）
  - 拿到 E2@4 [30554] 该书仅列出一位作者 Richard J. Davidson，未满足两位作者的要求。（关于 《The Emotional Life of Your Brain: How Its Unique Patterns Affect the Way You Think, Feel, and Live--and How You Can Change Them》；c2−；直接）
  - 拿到 E3@4 [98140] 该研究论文的日期为 2017-04-06，位于 2012 至 2022 年之间。（关于 Good vibrations: A review of vocal expressions of positive emotions；c1+；直接）
  - 现在接住：E1@1、E2@1
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #5
- 追：another paper in the Journal of Baltic Science Education (2016‑2023)｜c3
- 查询：Journal of Baltic Science Education 2016-2023 research paper
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #6
- 追：文档中的研究论文｜c5 A（限定：anger anxiety sadness happy）
- 查询：six tables research paper emotion anger anxiety sadness happy
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #7
- 追：文档中的研究论文｜c5 A（限定：emotion recognition）
- 查询："13.53" table emotion recognition study
  - 拿到 E1@7 [9705] 该研究论文的日期是 2000-02-04，不在 2012–2022 年之间。（关于 文档中的研究论文；c1−；直接） ✓
  - 拿到 E2@7 [49472] 该研究论文的出版日期为 2018‑05‑22，符合“写作时间在 2012 至 2022 年之间”。（关于 Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study；c1+；直接）
  - 拿到 E3@7 [49472] 该研究论文的作者列出为 Tahnée Engelen、Minye Zhan、Alexander T Sack、Beatrice de Gelder，共四位作者，未满足“由两人共同撰写”。（关于 Dynamic Interactions between Emotion Perception and Action Preparation for Reacting to Social Threat: A Combined cTBS-fMRI Study；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、自加限定

## #8
- 追：未知｜c5 A
- 查询：13.53 emotion research paper table percentage
  - 拿到 E1@8 [48405] 标题为 “National survey: Students' feelings about high school are mostly negative”。（关于 该研究论文；A+；直接）
  - 拿到 E2@8 [48405] 文中提到至少两位合著者（Brita Belli、Zorana Ivcevic、Marc Brackett）。（关于 该研究论文；c2+；直接）
  - 拿到 E3@8 [48405] 发表日期为 2020-01-30，位于 2012‑2022 区间。（关于 该研究论文；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #9
- 追：未知｜c1 c4
- 查询：Harran University researchers publications 2012-2022
  - 拿到 E1@9 [88698] Mehmet Diyaddin Yaşar 的电子邮件地址是 mdiyaddinyasar@harran.edu.tr，表明他是 Harran University 的教职员工。（关于 Mehmet Diyaddin Yaşar；c4+；推断）
  - 拿到 E2@9 [72996] Science and Diplomacy 于 2012 年 9 月发表，符合 2012–2022 年间撰写的条件。（关于 Science and Diplomacy（2012年9月）；c1+；直接）
  - 拿到 E3@9 [72996] Science and Diplomacy 于 2013 年 3 月发表，符合 2012–2022 年间撰写的条件。（关于 Science and Diplomacy（2013年3月）；c1+；直接）
  - 拿到 E4@9 [72996] Science and Diplomacy 于 2012 年 3 月发表，符合 2012–2022 年间撰写的条件。（关于 Science and Diplomacy（2012年3月）；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #10
- 追：未知｜A
- 查询：13.53% emotion research table six tables
  - 拿到 E1@10 [42696] 该文的日期为 2008‑04‑01，未在 2012‑2022 之间。（关于 《Who is in this study, anyway? Guidelines for a useful Table 1》的作者；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #11
- 追：未知｜c5 A（限定：anger）
- 查询："13.53" anger emotion table
  - 拿到 E1@11 [64807] 文中作者标注为 “The ProWritingAid Team”，不是两位具体作者。（关于 《Emotion: Distress》的作者；c2−；直接）
  - 拿到 E2@11 [64807] 文档日期为 2024-03-14，超出 2012–2022 的写作时间范围。（关于 《Emotion: Distress》；c1−；直接）
  - 拿到 E3@11 [93114] 《Anger Management》的日期是 2025-01-01，不在 2012–2022 之间。（关于 《Anger Management》；c1−；直接）
  - 拿到 E4@11 [93114] 《Anger Management》只有一位作者 Elizabeth Dougherty，未满足两位作者的条件。（关于 《Anger Management》；c2−；直接）
  - 拿到 E5@11 [85747] 该文的日期为 2020‑12‑17，写作时间落在 2012–2022 年之间。（关于 《Body language master list for writers》；c1+；直接）
  - 拿到 E6@11 [85747] 文中仅列出一位作者 Maria Korolov，未达到两位作者的要求。（关于 《Body language master list for writers》；c2−；直接）
  - 拿到 E7@11 [82242] Joy Rains by Joy Rains with Eno Jerry 的作者是 Joy Rains 与 Eno Jerry，两位作者。（关于 Joy Rains by Joy Rains with Eno Jerry；c2+；直接）
  - 拿到 E8@11 [82242] Joy Rains by Joy Rains with Eno Jerry 于 2018-04-17 发布，属于 2012–2022 年间。（关于 Joy Rains by Joy Rains with Eno Jerry；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #12
- 追：未知｜c3 c4 A
- 查询：Journal of Baltic Science Education Harran University researcher
  - 现在接住：E2@7、E3@7、E1@10
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #13
- 追：未知｜c5 A（限定：emotion recognition）
- 查询：emotion recognition table 13.53% study research
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #14
- 追：未知｜A（限定：Turkey；emotion recognition accuracy）
- 查询：emotion recognition accuracy table six tables research paper Turkey
  - 拿到 E1@14 [29803] 该论文的日期为 2011-11-29，不在 2012–2022 区间。（关于 《VIEW Journal of European Television History and Culture》；c1−；直接）
  - 拿到 E2@14 [58709] 该研究论文的日期为 2022‑08‑23，符合 2012–2022 年之间撰写的条件。（关于 《The influence of in-groups and out-groups on the theory-of-mind processing: evidence from different ethnic college students》；c1+；直接） ✓
  - 拿到 E3@14 [58709] 该论文的作者列为 Tingyu Zhu、Lijin Zhang、Meiqiu Xiang、Xiujuan Wu，共四位作者，不符合仅两位作者的条件。（关于 《The influence of in-groups and out-groups on the theory-of-mind processing: evidence from different ethnic college students》；c2−；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、自加限定

## #15
- 追：未知｜c5 A（限定：anger）
- 查询：13.53 percent anger emotion table research
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #16
- 追：未知｜A
- 查询：Harran University emotion research paper 2012-2022
  - 拿到 E1@16 [62671] 该研究论文的日期是 2018-07-03，符合 2012‑2022 年之间的要求。（关于 该研究论文；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #17
- 追：未知｜c5 A
- 查询："13.53" research paper table emotion
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #18
- 追：未知｜c5（限定：emotion recognition）
- 查询：emotion recognition 13.53% study
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #19
- 追：未知｜c5 A
- 查询：13.53 emotion table six tables research paper
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

