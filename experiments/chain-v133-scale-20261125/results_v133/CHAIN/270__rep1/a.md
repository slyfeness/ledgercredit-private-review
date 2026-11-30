# 270__rep1 · a

## #1
- 想查：未知｜A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [41130] Prince Albert (1819–1861) 满足在1500年后去世的条件（关于 Prince Albert；c6+；直接）
- 处理：E1@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c4 c5 A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël 'Tati' Gomes 去世时年仅 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@4 没理会
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c3 c4 c5]、Rotterdam[c2]、Nataniël 'Tati' Gomes[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索、放过正确线索、漏采证据。档位 无进展（两遍不一致，低置信）

## #5
- 想查：Nataniël 'Tati' Gomes｜c2 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 是鹿特丹的理发师，发明了这道菜。（关于 Nataniël 'Tati' Gomes；c2+；直接）
  - E2@5 [277] Nataniël 'Tati' Gomes 在去世时年仅47岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E3@5 [86578] The dish was conceived in 2003 by Nataniël Gomes, who was a Cape Verdean hairdresser in the Rotterdam district of Delfshaven…（关于 Nataniël "Tati" Gomes；c3+；直接）
  - E4@5 [86578] Gomes reached a measure of international popularity; he died in 2023, aged 47.（关于 Nataniël "Tati" Gomes；A+；直接）
  - E5@5 [86578] The term kapsalon is Dutch for "hairdressing salon" or barber shop, alluding to the inventor's place of work.（关于 Kapsalon；c5+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E1@4 现在采纳
- 答案链：47（相连：kapsalon[c1 c4 c5]、Rotterdam[c2]、fries[c4]、Nataniël 'Tati' Gomes[c3 c6]）
- 状态：c1 ○ c2 ✔(E1@5) c3 ✔(E3@5) c4 ○ c5 ✔(E5@5) c6 ○ A ○
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、改正、无据断言。档位 有进展（两遍不一致，低置信）

