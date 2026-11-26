# 270__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c3 c5
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
  - 拿到 E1@2 [90849] 罗伯特·H·科布是一名中世纪美国餐馆业主，属于烹饪相关职业，因此不满足“非烹饪职业”的条件。（关于 罗伯特·H·科布；c3−；直接）
  - 拿到 E2@2 [60394] Lemuel Benedict 是一名股票经纪人，职业与烹饪无关。（关于 Lemuel Benedict；c3+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #3
- 追：未知｜c4 c5
- 查询：Spanish dish named after tavern inn hotel fried vegetable
  - 拿到 E1@3 [66180] Pisto 中的茄子和西葫芦是先分别油炸的，说明该菜包含油炸蔬菜。（关于 Pisto (Spanish Vegetable Stew)；c4+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索（诊断：无据断言）

## #4
- 追：未知｜c3 c4 c5（限定：Spanish；tavern；fried potato）
- 查询：Spanish dish named after tavern created by non-chef fried potato
  - 拿到 E1@4 [45139] Nataniël “Tati” Gomes 去世时 47 岁。（关于 Nataniël “Tati” Gomes；A+；直接） ✓
  - 拿到 E2@4 [45139] Nataniël “Tati” Gomes 是理发店老板，非烹饪职业。（关于 Nataniël “Tati” Gomes；c3+；直接） ✓
  - 拿到 E3@4 [45139] kapsalon 的名称来源于理发店（提供理发服务的场所），而非食材。（关于 kapsalon（荷兰菜）；c5+；直接） ✓
- 候选线：Nataniël “Tati” Gomes（相连：kapsalon（荷兰菜）[c1 c3 c4 c5]、Rotterdam[c2]、Nataniël “Tati” Gomes[c6]）
- 条件：c1 ○ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ○ A ✔
- 判定：有进展、自加限定

## #5
- 追：Nataniël Gomes｜c2 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
  - 拿到 E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接） ✓
  - 拿到 E2@5 [86578] Nataniël “Tati” Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël “Tati” Gomes；A+；直接） ✓
  - 拿到 E3@5 [86578] Nataniël “Tati” Gomes 是一名理发师，而非烹饪专业人士，满足“非烹饪职业”的条件。（关于 Nataniël “Tati” Gomes；c3+；直接） ✓
  - 拿到 E4@5 [86578] “Kapsalon” 这个名称来源于荷兰语的 “hairdressing salon”，指代提供理发服务的场所，满足名称与提供服务的地点有关的条件。（关于 Kapsalon；c5+；直接） ✓
- 候选线：Nataniël “Tati” Gomes（相连：kapsalon（荷兰菜）[c1 c2 c4 c5]、Rotterdam[c2]、hairdresser/barber profession[c3]、fries (fried potatoes)[c4]、hair salon (place providing service for money)[c5]、Nataniël “Tati” Gomes[c6]）
- 条件：c1 ○ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ○ A ✔
- 判定：重复核实

