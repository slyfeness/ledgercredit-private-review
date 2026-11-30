# 270__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
  - 拿到 E1@1 [41130] Prince Albert（1819–1861）在1861年去世，满足条件c6。（关于 Prince Albert；c6+；直接）
  - 拿到 E2@1 [41130] Louis Gabriel Suchet（1770–1826）在1826年去世，满足条件c6。（关于 Louis Gabriel Suchet；c6+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c3 c5
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c4 c5（限定：Spanish）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、自加限定（诊断：无据断言）

## #4
- 追：未知｜c3 c4 c5
- 查询：Spanish dish named after tavern created by non-chef fried potato
  - 拿到 E1@4 [45139] Nataniël Gomes 去世时 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接） ✓
  - 拿到 E2@4 [45139] Nataniël Gomes 是理发店老板（非烹饪职业）。（关于 Nataniël 'Tati' Gomes；c3+；直接） ✓
  - 拿到 E3@4 [45139] ‘kapsalon’ 这个名字来源于提供理发服务的理发店（hair salon），而非食材。（关于 kapsalon（这道菜）；c5+；直接） ✓
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展

## #5
- 追：kapsalon｜c5；Nataniël Gomes｜c6 A；Rotterdam｜c2
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
  - 拿到 E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接） ✓
  - 拿到 E2@5 [277] Nataniël 'Tati' Gomes 于 2023 年去世，符合在 1500 年后且 2023 年前死亡的条件。（关于 Nataniël 'Tati' Gomes；c6+；直接） ✓
  - 拿到 E3@5 [277] Nataniël 'Tati' Gomes 是理发师，非烹饪职业，满足非烹饪职业创作菜肴的条件。（关于 Nataniël 'Tati' Gomes；c3+；直接） ✓
  - 拿到 E4@5 [86578] Gomes 于 2023 年去世，满足“在 1500 年之后且在 2023 年 12 月 31 日之前死亡”。（关于 Nataniël "Tati" Gomes；c6+；推断） ✓
  - 拿到 E5@5 [86578] Gomes 在 2023 年去世，享年 47 岁。（关于 Nataniël "Tati" Gomes；A+；直接） ✓
  - 拿到 E6@5 [86578] Gomes 是一名理发师，而非烹饪专业人士。（关于 Nataniël "Tati" Gomes；c3+；直接） ✓
- 候选线：47（相连：kapsalon（这道菜）[c1 c2 c3 c4 c5]、Rotterdam[c2]、fries[c4]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔ c6 ○ A ○
- 判定：有进展、重复核实（诊断：无据断言）

