# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [41130] Agnes Sorel 于 1450 年去世，早于 1500 年，不满足条件 c6。（关于 Agnes Sorel；c6−；直接）
- 处理：E1@1 没理会
- 答案链：—（相连：tavern[c5]、inn[c5]、hotel[c5]、restaurant[c5]、bar[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [90849] Cobb 是一位中期美国餐馆业主，属于烹饪相关职业。（关于 Robert H. Cobb；c3−；直接）
  - E2@2 [66622] 澳大利亚歌剧女高音黛姆·梅尔巴是一名歌剧歌手，非烹饪职业，满足条件c3。（关于 Dame Nellie Melba；c3+；直接）
  - E3@2 [9297] John Cooke 在开设 Cooke's Tavern 时提供食物，他的职业是酒馆老板而非烹饪专业。（关于 John Cooke；c3+；推断）
  - E4@2 [60394] 该菜品在 1942 年被发现，满足“菜品在 16 世纪后被发现”的条件。（关于 Eggs Benedict（这道菜）；c1+；直接）
  - E5@2 [60394] Lemuel Benedict 是一名股票经纪人，非烹饪职业，满足“制作者非烹饪职业”的条件。（关于 Lemuel Benedict；c3+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：Spanish）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [88504] 文中指出自 1935 年起就已有“churros”，表明该菜在 16 世纪之后出现。（关于 Churros（这道菜）；c1+；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：Spanish）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël 'Tati' Gomes 是理发店老板，非烹饪职业。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E2@4 [45139] Nataniël 'Tati' Gomes 去世时间在 1500 年之后且在 2023 年 12 月 31 日之前。（关于 Nataniël 'Tati' Gomes；c6+；推断）
  - E3@4 [45139] Nataniël 'Tati' Gomes 去世时年龄为 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@4 采纳；E2@4 没理会；E3@4 没理会
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c4 c5]、Nataniël 'Tati' Gomes[c3 c6]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ c5 ○ c6 ○ A ✔(E1@4)
- 机制：有进展、自加限定、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜c2 c3 c4 c5 c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [277] 这道菜的配料包括炸薯条（炸马铃薯），符合含有炸蔬菜的要求。（关于 Nataniël 'Tati' Gomes；c4+；直接）
  - E3@5 [277] 菜名 “kapsalon” 来自发明者的理发店（提供理发服务的场所），与配料无关。（关于 Nataniël 'Tati' Gomes；c5+；直接）
  - E4@5 [86578] Nataniël ‘Tati’ Gomes 是一名发型师，而非烹饪专业人士。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E5@5 [86578] ‘Kapsalon’ 这个名字指的是发型店（提供理发服务的场所），而不是菜的原料。（关于 Nataniël 'Tati' Gomes；c5+；直接）
  - E6@5 [86578] Gomes 于2023年去世，享年47岁。（关于 Nataniël 'Tati' Gomes；c6+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳；E2@4 现在采纳；E3@4 现在采纳
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c5]、Rotterdam[c2]、Fries[c4]、Hairdresser/barber profession[c3]、Nataniël 'Tati' Gomes[c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4,E4@5) c4 ✔(E2@5) c5 ✔(E3@5,E5@5) c6 ✔(E2@4,E6@5) A ✔(E1@5,E3@4)
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、重复核实、改正、无据断言。档位 有进展

