# 408__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：software developer solar-powered fridge hole in the map rustic lifestyle caving
- 返回：新 5 旧 0
  - E1@1 [15001] Joey Hess has designed, built and tested an off-grid, solar powered fridge, with no battery bank.（关于 Joey Hess；c1+；直接）
  - E2@1 [30743] Joey Hess 开发了 Fridge0 的概念并制造了第一台 Fridge0，表明他声称设计并创建了太阳能冰箱。（关于 Joey Hess；c1+；直接）
  - E3@1 [95401] Sebastien Kister 喜欢洞穴探险。（关于 Sebastien Kister；c4+；直接）
  - E4@1 [87812] Marcin Gala 在年轻时发现并热爱洞穴探险。（关于 Marcin Gala；c4+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 没理会；E4@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：Joey Hess｜c1 c2 c3 c4 A
- 查询：Joey Hess software developer "hole in the map" Edinburgh conference caving
- 返回：新 4 旧 1
  - E1@2 [24061] joeyh: Atari 130XE which came with BASIC and a boring word processor and not much else.（关于 Joey Hess；A+；直接）
  - E2@2 [48750] off-grid living experiences like yurt caving at night with lantern light.（关于 Joey Hess；c4+；直接）
- 处理：E1@2 采纳；E2@2 采纳
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]）
- 状态：c1 ✔(E1@1,E2@1) c2 ○ c3 ○ c4 ✔(E2@2) A ○
- 机制：有进展、重复核实。档位 有进展

## #3
- 想查：Joey Hess｜c3 A
- 查询：Joey Hess Edinburgh conference FOSDEM memories
- 返回：新 2 旧 3
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4 A]、Joey Hess[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ○ c3 ○ c4 ✔(E2@2) A ○
- 机制：原地打转、重复核实。档位 无进展

## #4
- 想查：Joey Hess｜A
- 查询：Joey Hess father computer 1980s Atari purchased together
- 返回：新 3 旧 2
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ○ c3 ○ c4 ✔(E2@2) A ○
- 机制：原地打转、重复核实。档位 冗余（两遍不一致，低置信）

## #5
- 想查：Joey Hess｜c2 A
- 查询：Joey Hess blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、重复核实。档位 无进展

## #6
- 想查：Joey Hess｜c3 A
- 查询：Joey Hess Edinburgh FOSDEM conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Joey Hess（相连：Joey Hess[c1 c2 c3 c4]、Atari computer[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ○ c3 ○ c4 ✔(E2@2) A ✔(E1@2)
- 机制：原地打转、重复核实。档位 无进展

## #7
- 想查：Joey Hess｜A（限定：Atari）
- 查询：Joey Hess childhood father Atari computer purchased together
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ○ c3 ○ c4 ✔(E2@2) A ○
- 机制：原地打转、自加限定、重复核实。档位 冗余（两遍不一致，低置信）

## #8
- 想查：Joey Hess｜c2 A
- 查询：Joey Hess joeyh.name blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ○ c3 ○ c4 ✔(E2@2) A ○
- 机制：原地打转、重复核实。档位 无进展

## #9
- 想查：Joey Hess｜c3 A
- 查询：Joey Hess Edinburgh FOSDEM FLOSS conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4 A]、DebConf[c3]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1,E2@1) c2 ○ c3 ○ c4 ✔(E2@2) A ○
- 机制：原地打转、重复核实。档位 无进展

