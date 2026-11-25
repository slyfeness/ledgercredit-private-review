# 551__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 over 300 appearances 2007 cup game saved substitute's shot | football player 2015 7 league appearances equalized added time 2016 1 appearance | football player retired 2020 testimonial match 2023
- 返回：新 15 旧 0
  - E1@1 [13118] 文中指出 Bastock 于 2023 年才挂掉手套，已超过 2020 年退休的要求，因此不满足条件 c1。（关于 Paul Bastock；c1−；直接）
  - E2@1 [13118] 文中说明 Fabio 在 2024 年左右退役且仅有 295 场出场，未达到 300 场且也未在 2020 年前退役，故不满足条件 c1。（关于 Fabio；c1−；直接）
  - E3@1 [66830] Craig Dundas 在 2023/24 赛季仍在出场，未在 2020 年前退役，且出场次数超过 300 次。（关于 Craig Dundas；c1−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过正确线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2007 cup game saved substitute shot match report | football player 2011 substituted mistake led to goal | football player 2015 7 league appearances 2016 1 appearance retired 2020
- 返回：新 9 旧 3
  - E1@2 [33675] Mark Schwarzer 在离开莱斯特城后于 2015-16 赛季结束时退役，职业生涯国内出场超过 600 次，满足超过 300 次出场且在 2020 年前退役的条件。（关于 Mark Schwarzer；c1+；直接）
- 处理：E1@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c4 c5 c6 A（限定：goalkeeper；2016）
- 查询：football player retired 2020 testimonial 2023 goalkeeper | football player 7 league appearances 2015 equalized added time | football player 2016 1 appearance club
- 返回：新 6 旧 9
- 处理：无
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
- 想查：未知｜c2 c3 c4 A（限定：goalkeeper）
- 查询：football player 2007 cup game saved substitute's shot match report goalkeeper | football player 2011 substituted mistake led to goal match report | football player 2015 7 league appearances equalized added time
- 返回：新 2 旧 12
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 career 300 appearances | football player testimonial match 2023 former player | football player 2015 joined club 7 league appearances
- 返回：新 4 旧 10
  - E1@6 [25505] Gareth Barry 的职业生涯出场次数为 653 场，超过 300 场。（关于 Gareth Barry；c1+；直接）
- 处理：E1@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2015 joined club 7 league appearances one equalized added time | football player 2016 1 appearance club signed
- 返回：新 3 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

