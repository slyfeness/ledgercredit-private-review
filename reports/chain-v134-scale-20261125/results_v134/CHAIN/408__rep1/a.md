# 408__rep1 · a

## #1
- 想查：未知｜A
- 查询：software developer solar-powered fridge hole in the map rustic lifestyle caving
- 返回：新 5 旧 0
  - E1@1 [15001] Joey Hess 声称设计并制造了太阳能冰箱。（关于 Joey Hess；c1+；推断）
  - E2@1 [95401] Sebastien Kister 是一名法国洞穴潜水教练，文中提到他对 cenotes（洞穴）充满热情，表明他喜欢洞穴探险。（关于 Sebastien Kister；c4+；直接）
  - E3@1 [87812] Marcin Gala 发现并热衷于洞穴探险（caving）。（关于 Marcin Gala；c4+；直接）
- 处理：E1@1 采纳；E2@1 没理会；E3@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：Joey Hess｜c1 c2 c3 c4 A
- 查询：Joey Hess software developer "hole in the map" Edinburgh conference caving
- 返回：新 4 旧 1
  - E1@2 [48750] 文中提到离网生活经验包括在洞穴里夜间使用灯笼的洞穴活动，表明 Joey Hess 喜欢洞穴探险。（关于 Joey Hess；c4+；直接）
- 处理：E1@2 采纳
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Edinburgh developer's conference[c3]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) A ○
- 机制：有进展。档位 有进展

## #3
- 想查：Joey Hess｜c3 A（限定：FOSDEM）
- 查询：Joey Hess Edinburgh conference FOSDEM memories
- 返回：新 2 旧 3
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]、Edinburgh developer's conference[c3]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #4
- 想查：Joey Hess｜A（限定：Atari）
- 查询：Joey Hess father computer 1980s Atari purchased together
- 返回：新 3 旧 2
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]、Edinburgh developer's conference[c3]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) A ○
- 机制：原地打转、自加限定。档位 跑偏

## #5
- 想查：Joey Hess｜c2 A
- 查询：Joey Hess blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #6
- 想查：Joey Hess｜c3 A
- 查询：Joey Hess Edinburgh FOSDEM conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Joey Hess（相连：Joey Hess[c1 c2 c3 c4]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) A ✔(E1@1,E1@2)
- 机制：原地打转。档位 无进展

## #7
- 想查：Joey Hess｜A（限定：Atari）
- 查询：Joey Hess childhood father Atari computer purchased together
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Atari 130XE[A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：Joey Hess｜c2（限定：joeyh.name blog）
- 查询：Joey Hess joeyh.name blog "hole in the map" site
- 返回：新 1 旧 4
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #9
- 想查：Joey Hess｜c3（限定：FOSDEM；FLOSS）
- 查询：Joey Hess Edinburgh FOSDEM FLOSS conference memories
- 返回：新 0 旧 5
- 处理：无
- 答案链：Atari 130XE（相连：Joey Hess[c1 c2 c3 c4]、Atari 130XE[A]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ✔(E1@2) A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

