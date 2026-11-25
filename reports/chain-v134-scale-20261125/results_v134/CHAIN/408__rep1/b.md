# 408__rep1 · b

## #1
- 想查：未知｜A
- 查询：software developer solar-powered fridge hole in the map rustic lifestyle caving
- 返回：新 5 旧 0
  - E1@1 [15001] Joey Hess 声称自己设计并制造了一个离网太阳能冰箱。（关于 Joey Hess；c1+；直接）
  - E2@1 [30743] Joey Hess 开发了 Fridge0 概念并制作了第一台 Fridge0，符合他声称在 2010 年后至 2023 年前设计并制造了太阳能冰箱的条件。（关于 Joey Hess；c1+；直接）
  - E3@1 [95401] Sebastien Kister 是一名法国洞穴潜水教练，热衷于洞穴探险，表明他喜欢洞穴活动。（关于 Sebastien Kister；c4+；直接）
  - E4@1 [87812] Marcin Gala 在年轻时发现了洞穴探险，表明他对洞穴探险有兴趣。（关于 Marcin Gala；c4+；推断）
- 处理：E1@1 采纳；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Joey Hess｜c2 c3 c4
- 查询：Joey Hess software developer "hole in the map" Edinburgh conference caving
- 返回：新 4 旧 1
  - E1@2 [77742] Joey Hess 住在美国东部的离网太阳能小屋，过着质朴的生活。（关于 Joey Hess；c2+；直接）
  - E2@2 [48750] Joey Hess 有离网生活的经历，如在夜间用灯光在洞穴中的帐篷（yurt）里生活。（关于 Joey Hess；c2+；推断）
  - E3@2 [48750] Joey Hess 喜欢洞穴探险（caving）。（关于 Joey Hess；c4+；推断）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳；E2@1 现在采纳
- 答案链：Atari 130XE（相连：Atari 130XE[A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、改正。档位 有进展

## #3
- 想查：Joey Hess｜c3 A
- 查询：Joey Hess Edinburgh conference FOSDEM memories
- 返回：新 2 旧 3
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[A]、father[A]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E1@2,E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：Joey Hess｜A（限定：Atari）
- 查询：Joey Hess father computer 1980s Atari purchased together
- 返回：新 3 旧 2
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]、father[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E1@2,E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：Joey Hess｜c2（限定：blog）
- 查询：Joey Hess blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定、重复核实。档位 冗余

## #6
- 想查：Joey Hess｜c3
- 查询：Joey Hess Edinburgh FOSDEM conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Joey Hess（相连：Joey Hess[c1 c2 c3 c4]、Atari computer[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E1@2,E2@2) c3 ○ c4 ✔(E3@2) A ✔(E1@1,E1@2,E2@1,E2@2,E3@2)
- 机制：原地打转。档位 无进展

## #7
- 想查：Joey Hess｜A（限定：Atari）
- 查询：Joey Hess childhood father Atari computer purchased together
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E1@2,E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：Joey Hess｜c2
- 查询：Joey Hess joeyh.name blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E1@2,E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、重复核实。档位 冗余

## #9
- 想查：Joey Hess｜c3
- 查询：Joey Hess Edinburgh FOSDEM FLOSS conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、DebConf[c3]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E1@2,E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转。档位 无进展

