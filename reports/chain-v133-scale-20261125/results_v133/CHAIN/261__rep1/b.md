# 261__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：research paper Harran University emotion 13.53 percent six tables 2012-2022
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c4 c5 A
- 查询：emotion 13.53 percent table research paper Harran University 2023
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：Harran University academic staff research paper 2012-2022 tables emotion
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜A
- 查询："13.53" percent emotion table research paper
- 返回：新 3 旧 2
  - E1@4 [30554] 该书出版于2012年12月24日，符合2012至2022年的写作时间范围。（关于 The Emotional Life of Your Brain；c1+；直接）
  - E2@4 [30554] 该书仅有作者Richard J Davidson一人，不符合两位作者的条件。（关于 The Emotional Life of Your Brain；c2−；直接）
  - E3@4 [98140] 该研究论文的标题是《Good vibrations: A review of vocal expressions of positive emotions》。（关于 该研究论文；A+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
- 答案链：—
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
- 想查：未知｜c5 A（限定：anger anxiety sadness happy）
- 查询：six tables research paper emotion anger anxiety sadness happy
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：未知｜c5 A（限定：emotion recognition）
- 查询："13.53" table emotion recognition study
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c5 A
- 查询：13.53 emotion research paper table percentage
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c1 c4 A
- 查询：Harran University researchers publications 2012-2022
- 返回：新 2 旧 3
  - E1@9 [88698] 邮件地址为 mdiyaddinyasar@harran.edu.tr，且所属单位为 Fen Bilgisi Eğitimi，表明他是 Harran University 的学术人员。（关于 Mehmet Diyaddin Yaşar；c4+；推断）
  - E2@9 [72996] 该论文发表于 2012 年，符合 2012‑2022 年间撰写的条件。（关于 Science and Diplomacy（September 2012）；c1+；直接）
  - E3@9 [72996] 该论文发表于 2013 年，符合 2012‑2022 年间撰写的条件。（关于 Science and Diplomacy（March 2013）；c1+；直接）
  - E4@9 [72996] 该论文发表于 2013 年，符合 2012‑2022 年间撰写的条件。（关于 Science and Diplomacy（June 2013）；c1+；直接）
- 处理：E1@9 没理会；E2@9 没理会；E3@9 没理会；E4@9 没理会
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
- 机制：有进展、改正。档位 有进展

## #11
- 想查：未知｜c5 A（限定：anger）
- 查询："13.53" anger emotion table
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #12
- 想查：未知｜c3 c4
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
- 想查：未知｜c5 A（限定：Turkey）
- 查询：emotion recognition accuracy table six tables research paper Turkey
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #15
- 想查：未知｜c5 A（限定：anger）
- 查询：13.53 percent anger emotion table research
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #16
- 想查：未知｜c1 c4 c5 A
- 查询：Harran University emotion research paper 2012-2022
- 返回：新 1 旧 4
  - E1@16 [62671] 该研究论文的标题为 Psychology Faculty Articles and Research。（关于 该研究论文；A+；直接）
- 处理：E1@16 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #17
- 想查：未知｜c5 A
- 查询："13.53" research paper table emotion
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #18
- 想查：未知｜c5 A（限定：recognition）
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

