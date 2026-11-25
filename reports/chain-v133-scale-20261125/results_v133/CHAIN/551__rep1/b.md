# 551__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 over 300 appearances 2007 cup game saved substitute's shot | football player 2015 7 league appearances equalized added time 2016 1 appearance | football player retired 2020 testimonial match 2023
- 返回：新 15 旧 0
  - E1@1 [13118] 保罗·巴斯托克于2023年挂掉手套，未在2020年前退役，虽有超过300场出场但不符合c1条件。（关于 Paul Bastock；c1−；直接）
  - E2@1 [13118] 文中提到的 Fabio 在去年退役，累计出场295次，未达到300次且退役时间在2020年之后，故不符合c1条件。（关于 Fabio；c1−；直接）
  - E3@1 [23647] James Milner 在 2023 年 5 月 28 日仍有出场记录，说明他在 2020 年并未退役。（关于 James Milner；c1−；直接）
  - E4@1 [90409] 马克·施瓦泽职业生涯出场626场，超过300场。（关于 Mark Schwarzer；c1+；直接）
  - E5@1 [90409] 詹卢吉·布冯职业生涯出场超过600场，超过300场。（关于 Gianluigi Buffon；c1+；直接）
  - E6@1 [90409] 凯尔文·戴维斯职业生涯出场超过600场，超过300场。（关于 Kelvin Davis；c1+；直接）
  - E7@1 [87186] 文档中写道 Daniel Sturridge 的出场次数为 160 次，未达到 300 次以上的条件。（关于 Daniel Sturridge；c1−；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索、放过正确线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2007 cup game saved substitute shot match report | football player 2011 substituted mistake led to goal | football player 2015 7 league appearances 2016 1 appearance retired 2020
- 返回：新 9 旧 3
  - E1@2 [33675] 马克·施瓦泽在离开莱斯特城后于2015-16赛季结束时退役，职业生涯出场超过600次。（关于 Mark Schwarzer；c1+；直接）
- 处理：E1@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：goalkeeper；2016）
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
- 处理：无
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

