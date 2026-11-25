# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Paella 的起源可以追溯到 15 世纪，早于 16 世纪之后的发现要求。（关于 Paella；c1−；直接）
  - E2@1 [83005] Tortilla de patatas（西班牙土豆蛋饼）首次在 1798 年被记载，属于 16 世纪之后的发现。（关于 Tortilla de patatas；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—（相连：tavern[c5]、inn[c5]、hotel[c5]、restaurant[c5]、bar[c5]、fried vegetable[c4]、city founded in the mid‑13th century[c2]、dish discovered after the 16th century[c1]、producer not in a culinary profession[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c5 c3 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [90849] Robert H. Cobb 是餐饮业者（餐馆老板），未满足‘非烹饪职业’的条件。（关于 Robert H. Cobb；c3−；直接）
  - E2@2 [60394] Lemuel Benedict 是股票经纪人，非烹饪职业，满足‘非烹饪职业’的条件。（关于 Lemuel Benedict；c3+；直接）
- 处理：E1@2 没理会；E2@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：Spanish）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：西班牙城市大约建于1250年。
- 机制：原地打转、自加限定、无据断言。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：Spanish）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] 菜名‘kapsalon’来源于荷兰语的‘hair salon’，即提供理发服务的场所，与配料无关。（关于 kapsalon（这道菜）；c5+；直接）
  - E2@4 [45139] Nataniël “Tati” Gomes 是理发店老板，而非烹饪专业人士，创作了kapsalon。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E3@4 [45139] kapsalon 的配料包括炸薯条，这是一种油炸蔬菜。（关于 kapsalon（这道菜）；c4+；直接）
  - E4@4 [45139] Nataniël “Tati” Gomes 去世时年仅47岁。（关于 Nataniël “Tati” Gomes；A+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会
- 答案链：—（相连：Nataniël “Tati” Gomes[c3 c6]、kapsalon（这道菜）[c1 c4 c5]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E3@4) c5 ✔(E1@4) c6 ○ A ○
- 机制：有进展、自加限定、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël ‘Tati’ Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël ‘Tati’ Gomes 在 47 岁时去世。（关于 Nataniël ‘Tati’ Gomes；A+；直接）
  - E2@5 [277] Nataniël ‘Tati’ Gomes 是理发师，而非烹饪专业人士。（关于 Nataniël ‘Tati’ Gomes；c3+；直接）
  - E3@5 [86578] Nataniël ‘Tati’ Gomes 于 2023 年去世，时间在 1500 年之后且在 2023 年 12 月 31 日之前。（关于 Nataniël ‘Tati’ Gomes；c6+；直接）
  - E4@5 [277] ‘kapsalon’ 这个名字来源于提供理发服务的发廊，而非食材。（关于 kapsalon；c5+；直接）
  - E5@5 [86578] kapsalon 的主要配料包括炸薯条（炸蔬菜）。（关于 kapsalon；c4+；直接）
  - E6@5 [86578] kapsalon 于 2003 年创制，时间在 16 世纪之后。（关于 kapsalon；c1+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳；E4@4 现在采纳
- 答案链：47（相连：kapsalon（这道菜）[c1 c4 c5]、Rotterdam[c2]、Fries[c4]）
- 状态：c1 ✔(E6@5) c2 ○ c3 ○ c4 ✔(E3@4,E5@5) c5 ✔(E1@4,E4@5) c6 ○ A ○
- 无据断言：鹿特丹于 1270 年建城。；该菜品在 1500 年之后被发现。
- 机制：有进展、改正、无据断言。档位 有进展

