# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Pan con tomate 起源于18世纪，符合在16世纪之后被发现的条件。（关于 Pan con tomate；c1+；直接）
  - E2@1 [83005] Tortilla de patatas 首次被记录于1798年，属于16世纪之后被发现。（关于 Tortilla de patatas；c1+；直接）
  - E3@1 [83005] Paella 的起源可追溯到15世纪，未在16世纪之后被发现。（关于 Paella；c1−；直接）
  - E4@1 [83005] Rabo de toro 最受欢迎的版本起源于16世纪的科尔多瓦，未在16世纪之后被发现。（关于 Rabo de toro；c1−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：—（相连：tavern[c5]、inn[c5]、hotel[c5]、restaurant[c5]、bar[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：tavern[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 中的茄子和西葫芦是先油炸后再烹调的，属于油炸蔬菜。（关于 Pisto (Spanish Vegetable Stew)；c4+；直接）
- 处理：E1@3 没理会
- 答案链：—（相连：tavern[c1 c2 c3 c4 c5]、Spanish city founded in the mid‑13th century[c2]、Fried potato (as ingredient)[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：让我思考一下大约在1250年建立的西班牙城市。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël 'Tati' Gomes 是理发店老板，而非烹饪职业人士，满足条件c3。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E2@4 [45139] kapsalon 的配料包括炸薯条等油炸蔬菜，满足条件c4。（关于 kapsalon；c4+；直接）
  - E3@4 [45139] kapsalon 的名称来源于荷兰语的‘hair salon’，指提供理发服务的场所，满足条件c5。（关于 kapsalon；c5+；直接）
  - E4@4 [45139] Nataniël Gomes 于2023年去世，时间在1500年之后且在2023年12月31日之前，满足条件c6。（关于 Nataniël 'Tati' Gomes；c6+；推断）
  - E5@4 [45139] Nataniël Gomes 去世时年龄为47岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 没理会
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c3 c4 c5]、Rotterdam[c2]、Nataniël 'Tati' Gomes[c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ✔(E2@4) c5 ✔(E3@4) c6 ○ A ✔(E1@4)
- 机制：有进展、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜c1 c2 c3 c4 c5 c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 是一名理发师，而非烹饪专业人士，发明了 kapsalon。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E2@5 [277] Gomes 于 2003 年发明了 kapsalon，这在 16 世纪之后。（关于 Nataniël 'Tati' Gomes；c1+；直接）
  - E3@5 [86578] Gomes 于 2023 年去世，享年 47 岁，符合在 1500 年之后且 2023 年 12 月 31 日之前死亡的条件。（关于 Nataniël 'Tati' Gomes；c6+；直接）
  - E4@5 [277] kapsalon 的配料包括炸薯条（炸蔬菜），满足含有特定炸蔬菜的条件。（关于 de kapsalon；c4+；直接）
  - E5@5 [277] kapsalon 这个名字来源于‘hairdressing salon’，指代提供理发服务的场所，与配料无关。（关于 de kapsalon；c5+；直接）
  - E6@5 [277 / 86578] Gomes 去世时 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳；E4@4 现在采纳；E5@4 现在采纳
- 答案链：47（相连：Nataniël 'Tati' Gomes[c3 c6]、kapsalon[c1 c5]、Rotterdam[c2]、Fries[c4]）
- 状态：c1 ✔(E2@5) c2 ○ c3 ✔(E1@4,E1@5) c4 ✔(E2@4,E4@5) c5 ✔(E3@4,E5@5) c6 ✔(E3@5,E4@4) A ○
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、重复核实、改正、无据断言。档位 有进展

