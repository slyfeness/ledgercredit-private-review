# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [41130] Prince Albert 于 1861 年去世，时间在 1500 年之后且在 2023 年 12 月 31 日之前。（关于 Prince Albert；c6+；直接）
  - E2@1 [41130] Agnes Sorel 于 1450 年去世，早于 1500 年。（关于 Agnes Sorel；c6−；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—（相连：tavern[c5]、inn[c5]、hotel[c5]、restaurant[c5]、bar[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜A c3 c4 c5
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [60394] 莱缪尔·本尼迪克特是一名股票经纪人，非烹饪职业。（关于 Lemuel Benedict；c3+；直接）
  - E2@2 [66622] 埃斯科菲耶是厨师，属于烹饪职业。（关于 Chef Escoffier；c3−；直接）
  - E3@2 [90849] 罗伯特·H·科布是一位餐馆业主，属于烹饪职业。（关于 Robert H. Cobb；c3−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会
- 答案链：—（相连：tavern[c1 c2 c3 c4 c5]、person credited with the dish (not yet identified)[c6 A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：tavern[c1 c2 c3 c4 c5]、Spanish city founded in the mid‑13th century[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] In the early 2000s, barbershop owner Gomes, regularly ordered the same thing at his nearby snack shop — the dish yet to be known as kapsalon.（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E2@4 [45139] Layers of fries, shoarma meat, tomato, lettuce, tons of cheese, sambal, and garlic sauce.（关于 kapsalon（这道菜）；c4+；直接）
  - E3@4 [45139] Ever wondered why the deliciously greasy meal consisting of fries, meat, veggies, cheese, and sauces thrown together on a plate, is called a 'hair salon' in Dutch?（关于 kapsalon（这道菜）；c5+；直接）
  - E4@4 [45139] The creator of the mouth-wateringly delicious Dutch dish kapsalon has passed away at the age of 47.（关于 Nataniël 'Tati' Gomes；c6+；推断）
  - E5@4 [45139] The creator of the mouth-wateringly delicious Dutch dish kapsalon has passed away at the age of 47.（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 没理会
- 答案链：—（相连：Nataniël 'Tati' Gomes[c3 c6]、kapsalon（这道菜）[c1 c4 c5]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E2@4) c5 ✔(E3@4) c6 ○ A ○
- 机制：有进展、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [86578] Nataniël 'Tati' Gomes 于2023年去世。（关于 Nataniël 'Tati' Gomes；c6+；直接）
  - E2@5 [86578] Nataniël 'Tati' Gomes 去世时年龄为47岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E3@5 [277] Nataniël 'Tati' Gomes 去世时年龄为47岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E1@4 现在采纳；E4@4 现在采纳；E5@4 现在采纳
- 答案链：47（相连：kapsalon（这道菜）[c1 c4 c5]、Rotterdam[c2]、fries[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E2@4) c5 ✔(E3@4) c6 ○ A ○
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、改正、无据断言。档位 有进展

