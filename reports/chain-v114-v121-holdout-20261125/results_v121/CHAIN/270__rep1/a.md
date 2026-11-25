# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] tortilla de patatas（土豆蛋饼）首次被提及于1798年，属于16世纪之后被发现的菜肴。（关于 tortilla de patatas；c1+；直接）
  - E2@1 [83005] paella的起源可以追溯到15世纪，早于16世纪之后的发现时间。（关于 paella；c1−；直接）
  - E3@1 [83005] Rabo de toro的最流行版本起源于16世纪的科尔多瓦，未在16世纪之后被发现。（关于 Rabo de toro；c1−；直接）
  - E4@1 [41130] Prince Albert（1819–1861）在1500年之后且在2023年12月31日之前去世。（关于 Prince Albert；c6+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：—（相连：tavern[c5]、inn[c5]、hotel[c5]、restaurant[c5]、bar[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：Spanish）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：西班牙城市大约在公元1250年建立。
- 机制：原地打转、自加限定、无据断言。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] In the early 2000s, barbershop owner Gomes, regularly ordered the same thing at his nearby snack shop — the dish yet to be known as kapsalon.（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E2@4 [45139] Layers of fries, shoarma meat, tomato, lettuce, tons of cheese, sambal, and garlic sauce.（关于 kapsalon（这道菜）；c4+；直接）
  - E3@4 [45139] Ever wondered why the deliciously greasy meal … is called a 'hair salon' in Dutch?（关于 kapsalon（这道菜）；c5+；直接）
  - E4@4 [45139] The creator of the mouth‑wateringly delicious Dutch dish kapsalon has passed away at the age of 47.（关于 Nataniël “Tati” Gomes；A+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会
- 答案链：Nataniël “Tati” Gomes（相连：kapsalon（这道菜）[c1 c3 c4 c5]、Rotterdam[c2]、Nataniël “Tati” Gomes[c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ✔(E2@4) c5 ✔(E3@4) c6 ○ A ✔(E1@4)
- 机制：有进展、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël “Tati” Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [86578] Kapsalon 于 2003 年创制，满足在 16 世纪之后被发现的条件。（关于 Kapsalon；c1+；直接）
  - E2@5 [277] Nataniël “Tati” Gomes 是理发师，非烹饪职业，满足条件。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E3@5 [86578] Kapsalon 的主要配料包括炸薯条，满足含有油炸蔬菜的条件。（关于 Kapsalon；c4+；直接）
  - E4@5 [86578] Kapsalon 这个名称来源于理发店（提供理发服务的场所），而非食材。（关于 Kapsalon；c5+；直接）
  - E5@5 [86578] Nataniël “Tati” Gomes 于 2023 年去世，满足在 1500 年后且在 2023 年 12 月 31 日前去世的条件。（关于 Nataniël “Tati” Gomes；c6+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E4@4 现在采纳
- 答案链：47（相连：kapsalon（这道菜）[c1 c4 c5]、Rotterdam[c2]、Nataniël “Tati” Gomes[c6]、hairdresser/barber profession[c3]、fries (fried potatoes)[c4]）
- 状态：c1 ✔(E1@5) c2 ○ c3 ✔(E1@4,E2@5) c4 ✔(E2@4,E3@5) c5 ✔(E3@4,E4@5) c6 ✔(E5@5) A ○
- 机制：有进展、改正。档位 有进展

