# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] paella 的起源在15世纪，早于16世纪之后的发现要求。（关于 paella；c1−；直接）
  - E2@1 [83005] tortilla de patatas 于1798年首次被提及，晚于16世纪。（关于 tortilla de patatas；c1+；直接）
  - E3@1 [83005] Rabo de toro 的最流行版本起源于16世纪的科尔多瓦，未在16世纪之后被发现。（关于 Rabo de toro；c1−；直接）
  - E4@1 [41130] Prince Albert (1819–1861) died after 1500（关于 Prince Albert；c6+；直接）
  - E5@1 [41130] Prince Albert lived 42 years (1819–1861)（关于 Prince Albert；A+；直接）
  - E6@1 [41130] Agnès Sorel (1422–1450) died before 1500（关于 Agnès Sorel；c6−；直接）
  - E7@1 [1500] Curry as a dish in India began occurring in the 17th century, i.e., after the 16th century.（关于 Curry（印度咖喱）；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] 在制作 Pisto 时会把茄子和西葫芦分别油炸。（关于 Pisto；c4+；直接）
- 处理：E1@3 没理会
- 答案链：—（相连：Spanish dish named after tavern[c1 c2 c3 c4 c5]、Spanish city founded in mid-13th century[c2]、Fried potatoes[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：西班牙城市大约在1250年建立。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël 'Tati' Gomes died at age 47, which is after 1500 and before 31 December 2023.（关于 Nataniël 'Tati' Gomes；c6+；直接）
  - E2@4 [45139] Gomes was a barbershop owner, a profession not related to the culinary arts.（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E3@4 [45139] Kapsalon contains fries, a fried vegetable.（关于 kapsalon；c4+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳
- 答案链：—（相连：Nataniël 'Tati' Gomes[c3 c6]、kapsalon[c1 c4 c5]、Rotterdam[c2]、fries (potato)[c4]、barbershop/hair salon[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E3@4) c5 ○ c6 ○ A ○
- 机制：有进展、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [277] Nataniël 'Tati' Gomes 是一名理发师，而非烹饪专业人士。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E3@5 [277] ‘kapsalon’ 这个名字来源于理发店，而不是食材。（关于 kapsalon（菜名）；c5+；直接）
  - E4@5 [86578] Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E1@4 现在采纳
- 答案链：47（相连：kapsalon[c1 c4 c5]、Rotterdam[c2]、Nataniël 'Tati' Gomes[c3 c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E2@5) c4 ✔(E3@4) c5 ✔(E3@5) c6 ✔(E1@4) A ○
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、改正、无据断言。档位 有进展

