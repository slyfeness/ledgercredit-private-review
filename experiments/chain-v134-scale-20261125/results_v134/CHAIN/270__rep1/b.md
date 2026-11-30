# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：tavern inn hotel restaurant）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [90849] 罗伯特·H·科布是一名中世纪美国餐馆业主，属于烹饪相关职业，因此不满足“非烹饪职业”的条件。（关于 罗伯特·H·科布；c3−；直接）
  - E2@2 [60394] Lemuel Benedict 是一名股票经纪人，职业与烹饪无关。（关于 Lemuel Benedict；c3+；直接）
- 处理：E1@2 没理会；E2@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #3
- 想查：未知｜A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 中的茄子和西葫芦是先分别油炸的，说明该菜包含油炸蔬菜。（关于 Pisto (Spanish Vegetable Stew)；c4+；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：让我考虑一下大约在1250年建立的西班牙城市。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël “Tati” Gomes 去世时 47 岁。（关于 Nataniël “Tati” Gomes；A+；直接）
  - E2@4 [45139] Nataniël “Tati” Gomes 是理发店老板，非烹饪职业。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E3@4 [45139] kapsalon 的名称来源于理发店（提供理发服务的场所），而非食材。（关于 kapsalon（荷兰菜）；c5+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳
- 答案链：Nataniël “Tati” Gomes（相连：kapsalon（荷兰菜）[c1 c3 c4 c5]、Rotterdam[c2]、Nataniël “Tati” Gomes[c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ○ c5 ✔(E3@4) c6 ○ A ✔(E2@4)
- 机制：有进展、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël “Tati” Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [86578] Nataniël “Tati” Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël “Tati” Gomes；A+；直接）
  - E3@5 [86578] Nataniël “Tati” Gomes 是一名理发师，而非烹饪专业人士，满足“非烹饪职业”的条件。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E4@5 [86578] “Kapsalon” 这个名称来源于荷兰语的 “hairdressing salon”，指代提供理发服务的场所，满足名称与提供服务的地点有关的条件。（关于 Kapsalon；c5+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E1@4 现在采纳
- 答案链：Nataniël “Tati” Gomes（相连：kapsalon（荷兰菜）[c1 c2 c4 c5]、Rotterdam[c2]、hairdresser/barber profession[c3]、fries (fried potatoes)[c4]、hair salon (place providing service for money)[c5]、Nataniël “Tati” Gomes[c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E3@5) c4 ○ c5 ✔(E3@4,E4@5) c6 ○ A ✔(E1@4,E1@5,E2@5)
- 机制：有进展、改正。档位 有进展

