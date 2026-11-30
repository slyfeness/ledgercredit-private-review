# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] tortilla de patatas（马铃薯蛋饼）首次在 1798 年于 Villanueva de la Serena 被提及。（关于 tortilla de patatas；c1+；直接）
  - E2@1 [83005] tortilla de patatas 的发明归功于约瑟夫·德·特纳（Joseph de Tena）和罗布莱多侯爵（Marquis of Robledo），他们并非烹饪专业人士。（关于 tortilla de patatas；c3+；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c5 c3（限定：tavern, inn, hotel, restaurant, bar 等提供付费服务的场所）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：自加限定、原地打转。档位 跑偏

## #3
- 想查：未知｜c5 c3 c4
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c5 c3 c4（限定：tavern (or inn, hotel, restaurant, bar)）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] 菜名 “kapsalon” 取自荷兰语的 “hair salon”，即提供付费理发服务的场所。（关于 kapsalon（这道菜）；c5+；直接）
  - E2@4 [45139] 该菜的创作者 Nataniël “Tati” Gomes 是一家理发店（barbershop）的老板，非烹饪专业人士。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E3@4 [45139] kapsalon 的配料包括炸薯条——一种油炸蔬菜。（关于 kapsalon（这道菜）；c4+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳
- 答案链：Nataniël “Tati” Gomes（相连：Nataniël “Tati” Gomes[c3]、kapsalon（这道菜）[c5]、fries[c4]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E3@4) c5 ✔(E1@4) c6 ○ A ✔(E2@4)
- 机制：有进展、自加限定。档位 有进展

## #5
- 想查：Rotterdam｜c2；Nataniël “Tati” Gomes｜c6 A；计划不符
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël “Tati” Gomes 在 47 岁时去世。（关于 Nataniël “Tati” Gomes；c6+、A+；直接）
  - E2@5 [86578] Nataniël “Tati” Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël “Tati” Gomes；c6+、A+；直接）
- 处理：E1@5 采纳；E2@5 采纳
- 答案链：47（相连：Nataniël “Tati” Gomes[c3 c6]、kapsalon（这道菜）[c5]、fries[c4]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E3@4) c5 ✔(E1@4) c6 ✔(E1@5,E2@5) A ○
- 无据断言：Rotterdam was founded in 1270
- 机制：有进展、无据断言、计划不符。档位 有进展

