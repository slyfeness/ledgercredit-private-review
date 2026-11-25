# 408__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：software developer solar-powered fridge hole in the map rustic lifestyle caving
- 返回：新 5 旧 0
  - E1@1 [15001] Joey Hess 声称在 2010 年后、2023 年前设计并制造了太阳能冰箱。（关于 Joey Hess；c1+；直接）
  - E2@1 [30743] Joey Hess 开发了 fridge0 概念并制造了第一台 fridge0，表明他声称设计并创建了太阳能冰箱。（关于 Joey Hess；c1+；直接）
  - E3@1 [87812] Marcin Gala 在年轻时发现了洞穴探险，表明他喜欢洞穴探险。（关于 Marcin Gala；c4+；推断）
- 处理：E1@1 采纳；E2@1 没理会；E3@1 没理会
- 答案链：—（相连：Joey Hess[c1 c2 c3 c4]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、放过线索、漏采证据。档位 有进展

## #2
- 想查：Joey Hess｜c1 c2 c3 c4 A
- 查询：Joey Hess software developer "hole in the map" Edinburgh conference caving
- 返回：新 4 旧 1
  - E1@2 [24061] Joey Hess 在 1980 年代与父亲共同购买的第一台电脑是 Atari 130XE。（关于 Joey Hess；A+；直接）
  - E2@2 [48750] Joey Hess 有离网（off‑grid）生活经历，暗示其过着乡村式的生活方式。（关于 Joey Hess；c2+；推断）
  - E3@2 [48750] Joey Hess 进行过洞穴（caving）活动，如夜间在灯笼光下的洞穴探险。（关于 Joey Hess；c4+；推断）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳；E2@1 现在采纳
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：有进展、重复核实、改正。档位 有进展

## #3
- 想查：Joey Hess｜c3 A
- 查询：Joey Hess Edinburgh conference FOSDEM memories
- 返回：新 2 旧 3
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[A]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、重复核实。档位 无进展

## #4
- 想查：Joey Hess｜A
- 查询：Joey Hess father computer 1980s Atari purchased together
- 返回：新 3 旧 2
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、重复核实。档位 冗余

## #5
- 想查：Joey Hess｜c2 A
- 查询：Joey Hess blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：Joey Hess（相连：Joey Hess[c1 c2 c3 c4]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ✔(E1@2)
- 机制：原地打转、重复核实。档位 无进展

## #6
- 想查：Joey Hess｜c3
- 查询：Joey Hess Edinburgh FOSDEM conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Joey Hess（相连：Joey Hess[c1 c2 c3 c4]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ✔(E1@2)
- 机制：原地打转。档位 无进展

## #7
- 想查：Joey Hess｜A（限定：Atari）
- 查询：Joey Hess childhood father Atari computer purchased together
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、自加限定、重复核实。档位 冗余

## #8
- 想查：Joey Hess｜c2 A
- 查询：Joey Hess joeyh.name blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、重复核实。档位 无进展

## #9
- 想查：Joey Hess｜c3 A
- 查询：Joey Hess Edinburgh FOSDEM FLOSS conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ✔(E2@2) c3 ○ c4 ✔(E3@2) A ○
- 机制：原地打转、重复核实。档位 无进展

