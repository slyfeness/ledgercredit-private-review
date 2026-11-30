# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] tortilla de patatas 首次被提及于 1798 年，满足‘该菜品在 16 世纪之后被发现’的条件。（关于 tortilla de patatas；c1+；直接）
  - E2@1 [41130] Prince Albert (1819–1861) 去世时 42 岁。（关于 Prince Albert；A+；推断）
  - E3@1 [41130] Louis Gabriel Suchet (1770–1826) 去世时 56 岁。（关于 Louis Gabriel Suchet；A+；推断）
  - E4@1 [41130] Alexandra of Denmark (1844–1925) 去世时 81 岁。（关于 Alexandra of Denmark；A+；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：—（相连：tavern[c5]、inn[c5]、hotel[c5]、restaurant[c5]、bar[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [9297] 约翰·库克开设了库克酒馆，属于非烹饪职业的酒馆经营者。（关于 John Cooke；c3+；推断）
  - E2@2 [9297] 库克酒馆是提供食物和住宿等服务以换取金钱的场所。（关于 Cooke's Tavern；c5+；直接）
- 处理：E1@2 没理会；E2@2 没理会
- 答案链：—（相连：tavern[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索、漏采证据。档位 无进展

## #3
- 想查：未知｜c4 c5 A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
- 处理：排除 fried onions（Not the specific fried vegetable mentioned in the dish.；依据 条件 c4；理由看不出）；排除 fried peppers（Not the specific fried vegetable mentioned in the dish.；依据 条件 c4；理由看不出）；排除 fried eggplant（Not the specific fried vegetable mentioned in the dish.；依据 条件 c4；理由看不出）；排除 fried zucchini（Not the specific fried vegetable mentioned in the dish.；依据 条件 c4；理由不成立）
- 答案链：—（相连：tavern[c5]、fried potatoes[c4]、Spanish city founded in the mid‑13th century[c2]、dish discovered after the 16th century[c1]、person not in a culinary profession[c3]、person who died after 1500 and before 31 December 2023[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：西班牙城市大约在1250年左右建立。
- 机制：原地打转、放过线索、无据断言。档位 无进展（两遍不一致，低置信）

## #4
- 想查：未知｜A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël 'Tati' Gomes 去世时年龄为 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@4 [45139] Gomes 是一名理发店（barbershop）老板，职业与烹饪无关。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E3@4 [45139] kapsalon 这个名字来源于‘hair salon’（理发店），是一种提供付费服务的场所。（关于 kapsalon（这道菜）；c5+；推断）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳
- 答案链：Nataniël 'Tati' Gomes（相连：Nataniël 'Tati' Gomes[c3 c5 c6]、kapsalon（这道菜）[c1 c4 c5]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ○ c5 ✔(E3@4) c6 ○ A ✔(E1@4)
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、无据断言。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [277] 该菜名为 “kapsalon”，因为发明者拥有一家理发店（提供付费理发服务的场所）。（关于 Nataniël 'Tati' Gomes；c5+；直接）
  - E3@5 [277] 这道菜的配料包括炸薯条（patat），即炸蔬菜。（关于 Nataniël 'Tati' Gomes；c4+；直接）
  - E4@5 [86578] Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E5@5 [86578] Nataniël Gomes 是一名开普弗德的理发师，而非烹饪专业人士。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E6@5 [86578] ‘Kapsalon’ 这个名字来源于荷兰语的‘hairdressing salon’或‘理发店’，指的是提供付费服务的场所。（关于 Kapsalon；c5+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon（这道菜）[c1 c2 c4 c5]、Rotterdam[c2]、Fries (fried potatoes)[c4]、Hair salon/barbershop (place referenced in the name)[c5]、Nataniël 'Tati' Gomes[c3 c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E5@5) c4 ✔(E3@5) c5 ✔(E2@5,E3@4,E6@5) c6 ○ A ✔(E1@4,E1@5,E4@5)
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、重复核实、无据断言。档位 有进展

