# 270__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
  - 拿到 E1@1 [41130] Prince Albert (1819–1861) died after 1500 and before 31 December 2023。（关于 Prince Albert；c6+；直接）
  - 拿到 E2@1 [41130] Louis Gabriel Suchet (1770–1826) died after 1500 and before 31 December 2023。（关于 Louis Gabriel Suchet；c6+；直接）
  - 拿到 E3@1 [41130] Agnès Sorel (1422–1450) died before 1500，因而不满足条件 c6。（关于 Agnès Sorel；c6−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
  - 拿到 E1@2 [60394] Lemuel Benedict 是一名股票经纪人，而非烹饪职业人士。（关于 Lemuel Benedict；c3+；直接）
  - 拿到 E2@2 [60394] 文中描述 Lemuel Benedict 为“dashing ladies' man”，暗示其职业与烹饪无关。（关于 Lemuel Benedict；c3+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #3
- 追：未知｜A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
  - 拿到 E1@3 [66180] Pisto 的做法中会把茄子和西葫芦分别油炸。（关于 Pisto；c4+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
  - 拿到 E1@4 [45139] Nataniël ‘Tati’ Gomes 去世时年纪 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接） ✓
  - 拿到 E2@4 [45139] Nataniël ‘Tati’ Gomes 是理发店（barbershop）老板，非烹饪职业。（关于 Nataniël 'Tati' Gomes；c3+；直接） ✓
  - 拿到 E3@4 [45139] Nataniël ‘Tati’ Gomes 已在 2023 年去世，符合 1500 年后且 2023 年 12 月 31 日前去世的条件。（关于 Nataniël 'Tati' Gomes；c6+；推断） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展

## #5
- 追：Nataniël 'Tati' Gomes｜c1 c2 c3 c4 c5 c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
  - 拿到 E1@5 [277] Nataniël 'Tati' Gomes 是一名理发师，非烹饪职业。（关于 Nataniël 'Tati' Gomes；c3+；直接） ✓
  - 拿到 E2@5 [277] “kapsalon” 这个名字来源于他拥有的理发店（提供理发服务的场所）。（关于 Nataniël 'Tati' Gomes；c5+；直接） ✓
  - 拿到 E3@5 [277] Nataniël 'Tati' Gomes 去世时 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接） ✓
  - 拿到 E4@5 [86578] Gomes died in 2023, aged 47。（关于 Nataniël 'Tati' Gomes；c6+；直接） ✓
  - 拿到 E5@5 [86578] Nataniël Gomes 是一名理发师，而非烹饪专业人士。（关于 Nataniël 'Tati' Gomes；c3+；直接） ✓
  - 拿到 E6@5 [86578] “kapsalon”一词指的是理发店（提供付费服务的场所），而非菜品原料。（关于 Kapsalon（这道菜）；c5+；直接） ✓
- 候选线：47（相连：kapsalon[c1 c2 c3 c4 c5]、Rotterdam[c2]、fries[c4]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔ c6 ○ A ○
- 判定：有进展、重复核实（诊断：无据断言）

