# 270__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A（限定：tavern inn hotel restaurant）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
  - 拿到 E1@2 [9297] John Cooke 开设了 Cooke's Tavern，表明他从事的不是烹饪专业。（关于 John Cooke；c3+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、自加限定、放过线索

## #3
- 追：未知｜A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
  - 拿到 E1@4 [45139] Nataniël 'Tati' Gomes 去世时 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接） ✓
  - 拿到 E2@4 [45139] Nataniël 'Tati' Gomes 是理发店老板，而非烹饪职业人士。（关于 Nataniël 'Tati' Gomes；c3+；直接） ✓
  - 拿到 E3@4 [45139] ‘kapsalon’ 这个名字来源于荷兰语的‘hair salon’，指提供理发服务的场所。（关于 kapsalon（这道菜）；c5+；直接） ✓
- 候选线：Nataniël 'Tati' Gomes（相连：kapsalon（这道菜）[c1 c3 c4 c5]、Rotterdam[c2]、Nataniël 'Tati' Gomes[c6]）
- 条件：c1 ○ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ○ A ✔
- 判定：有进展

## #5
- 追：Nataniël “Tati” Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
  - 拿到 E1@5 [277] Nataniël ‘Tati’ Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接） ✓
  - 拿到 E2@5 [86578] Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël "Tati" Gomes；A+；直接） ✓
  - 拿到 E3@5 [86578] Nataniël Gomes 是一名发型师，而非烹饪专业人士，满足“非烹饪职业”条件。（关于 Nataniël "Tati" Gomes；c3+；直接） ✓
  - 拿到 E4@5 [86578] “Kapsalon” 这个名称指代提供理发服务的场所，而非食材，满足“名称与提供服务的地点有关”条件。（关于 Kapsalon；c5+；直接） ✓
- 候选线：Nataniël 'Tati' Gomes（相连：kapsalon（这道菜）[c1 c2 c4 c5]、Rotterdam[c2]、hairdresser/barber profession[c3]、fries (fried potatoes)[c4]、hair salon (place providing service for money)[c5]、Nataniël 'Tati' Gomes[c6]）
- 条件：c1 ○ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ○ A ✔
- 判定：重复核实

