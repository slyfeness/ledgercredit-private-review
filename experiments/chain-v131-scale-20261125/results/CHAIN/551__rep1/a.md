# 551__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 over 300 appearances 2007 cup game saved substitute's shot | football player 2015 7 league appearances equalized added time 2016 1 appearance | football player retired 2020 testimonial match 2023
- 返回：新 15 旧 0
  - E1@1 [90409] 马克·施瓦泽在职业生涯中出场 626 场，超过 300 场。（关于 马克·施瓦泽；c1+；直接）
  - E2@1 [90409] 吉安路易吉·布冯在职业生涯中出场超过 600 场，超过 300 场。（关于 吉安路易吉·布冯；c1+；直接）
  - E3@1 [90409] 凯尔文·戴维斯在职业生涯中出场超过 600 场，超过 300 场。（关于 凯尔文·戴维斯；c1+；直接）
  - E4@1 [87186] 文档中列出的出场次数为160，未达到300次的要求。（关于 Daniel Sturridge；c1−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：2007 年的杯赛中，他在比赛报告中被记为扑出了一名替补的射门。
- 机制：放过线索、放过正确线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2007 cup game saved substitute shot match report | football player 2011 substituted mistake led to goal | football player 2015 7 league appearances 2016 1 appearance retired 2020
- 返回：新 9 旧 3
  - E1@2 [33675] Mark Schwarzer 在离开莱斯特城于 2015-16 赛季结束后退役，职业生涯在国内出场超过 600 次，满足超过 300 场的条件。（关于 Mark Schwarzer；c1+；直接）
- 处理：E1@2 没理会
- 答案链：—（相连：players who retired in 2020 and appeared in a testimonial match in 2023[c1 c6]、players with 7 league appearances in 2015, including a draw where the team equalized in added time[c4]、players who made only 1 appearance for a club in the following season (2016)[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c4 c5 c6 A（限定：goalkeeper）
- 查询：football player retired 2020 testimonial 2023 goalkeeper | football player 7 league appearances 2015 equalized added time | football player 2016 1 appearance club
- 返回：新 6 旧 9
  - E1@3 [82532] Amrinder Singh 只出场 150 次，不满足超过 300 次的条件（关于 Amrinder Singh；c1−；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：goalkeeper）
- 查询：football player 7 league appearances 2015 club 1 appearance 2016 | football player retired 2020 300 appearances testimonial 2023 goalkeeper | football player saved substitute's shot 2007 cup match report
- 返回：新 1 旧 14
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2007 cup game saved substitute's shot match report goalkeeper | football player 2011 substituted mistake led to goal match report | football player 2015 7 league appearances equalized added time
- 返回：新 2 旧 12
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #6
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 career 300 appearances | football player testimonial match 2023 former player | football player 2015 joined club 7 league appearances
- 返回：新 4 旧 10
  - E1@6 [52977] Robben 在 2020 年复出，说明他在 2020 年并未退休，未满足“截至 2020 年已退役”这一条件。（关于 Arjen Robben；c1−；直接）
- 处理：E1@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2015 joined club 7 league appearances one equalized added time | football player 2016 1 appearance club signed
- 返回：新 3 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

