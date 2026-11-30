# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [41130] Prince Albert（1819–1861）在1861年去世，满足条件c6。（关于 Prince Albert；c6+；直接）
  - E2@1 [41130] Louis Gabriel Suchet（1770–1826）在1826年去世，满足条件c6。（关于 Louis Gabriel Suchet；c6+；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #3
- 想查：未知｜A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：西班牙城市大约在1250年左右成立。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël Gomes 去世时 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@4 [45139] Nataniël Gomes 是理发店老板（非烹饪职业）。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E3@4 [45139] ‘kapsalon’ 这个名字来源于提供理发服务的理发店（hair salon），而非食材。（关于 kapsalon（这道菜）；c5+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索、放过正确线索。档位 有进展（两遍不一致，低置信）

## #5
- 想查：Nataniël 'Tati' Gomes｜c1 c2 c3 c4 c5 c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [277] Nataniël 'Tati' Gomes 于 2023 年去世，符合在 1500 年后且 2023 年前死亡的条件。（关于 Nataniël 'Tati' Gomes；c6+；直接）
  - E3@5 [277] Nataniël 'Tati' Gomes 是理发师，非烹饪职业，满足非烹饪职业创作菜肴的条件。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E4@5 [86578] Gomes 于 2023 年去世，满足“在 1500 年之后且在 2023 年 12 月 31 日之前死亡”。（关于 Nataniël "Tati" Gomes；c6+；推断）
  - E5@5 [86578] Gomes 在 2023 年去世，享年 47 岁。（关于 Nataniël "Tati" Gomes；A+；直接）
  - E6@5 [86578] Gomes 是一名理发师，而非烹饪专业人士。（关于 Nataniël "Tati" Gomes；c3+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳；E1@4 现在采纳
- 答案链：47（相连：kapsalon（这道菜）[c1 c2 c3 c4 c5]、Rotterdam[c2]、fries[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E3@4) c6 ○ A ○
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、重复核实、改正、无据断言。档位 有进展（两遍不一致，低置信）

