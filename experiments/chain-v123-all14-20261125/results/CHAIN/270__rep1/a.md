# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Paella 的起源可追溯到15世纪，未在16世纪之后被发现。（关于 Paella；c1−；直接）
  - E2@1 [83005] Tortilla de patatas 于1798年首次被提及，满足在16世纪之后被发现的条件。（关于 Tortilla de patatas；c1+；直接）
  - E3@1 [83005] Pan con tomate 可追溯到18世纪，满足在16世纪之后被发现的条件。（关于 Pan con tomate；c1+；直接）
  - E4@1 [41130] 阿格尼丝·索雷尔于1450年去世，不满足‘该人死于1500年之后且在2023年12月31日之前’的条件。（关于 阿格尼丝·索雷尔；c6−；直接）
  - E5@1 [41130] 阿尔伯特王子于1861年去世，满足‘该人死于1500年之后且在2023年12月31日之前’的条件。（关于 阿尔伯特王子；c6+；直接）
  - E6@1 [41130] 路易·加布里埃尔·苏谢于1826年去世，满足‘该人死于1500年之后且在2023年12月31日之前’的条件。（关于 路易·加布里埃尔·苏谢；c6+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [66622] Melba sauce 在约 1892 年被创建，满足“该菜肴在 16 世纪之后被发现”的条件。（关于 Melba sauce；c1+；直接）
  - E2@2 [60394] Lemuel Benedict 是一名股票经纪人，满足非烹饪职业的条件。（关于 Lemuel Benedict；c3+；直接）
- 处理：E1@2 没理会；E2@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜A
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 在制作时会把茄子和西葫芦分别油炸，因而包含油炸蔬菜。（关于 Pisto（这道菜）；c4+；直接）
- 处理：E1@3 没理会
- 答案链：—（相连：Spanish dish named after a tavern (with fried potatoes)[c1 c2 c3 c4 c5]、Spanish city founded in the mid‑13th century[c2]、fried potatoes (fried vegetable ingredient)[c4]、Spanish dish named after a tavern (with fried potatoes)[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：西班牙城市大约在1250年左右成立。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël Gomes 去世时 47 岁。（关于 Nataniël Gomes；A+；直接）
  - E2@4 [45139] Nataniël Gomes 是理发店老板，而非烹饪职业人士。（关于 Nataniël Gomes；c3+；直接）
  - E3@4 [45139] kapsalon 的配料包括炸薯条（炸蔬菜）。（关于 kapsalon；c4+；直接）
- 处理：E1@4 没理会；E2@4 采纳；E3@4 采纳
- 答案链：—（相连：Nataniël Gomes[c3 c6]、kapsalon[c1 c4 c5]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E3@4) c5 ○ c6 ○ A ○
- 机制：有进展、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël Gomes 在 47 岁时去世。（关于 Nataniël Gomes；A+；直接）
  - E2@5 [277] Nataniël Gomes 是理发师（非烹饪职业），却创造了 kapsalon。（关于 Nataniël Gomes；c3+；直接）
  - E3@5 [277] 菜名 “kapsalon” 来自他拥有的理发店，指代提供理发服务的场所。（关于 Nataniël Gomes；c5+；直接）
  - E4@5 [86578] Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël Gomes；A+；直接）
  - E5@5 [86578] Nataniël Gomes 是一名理发师，而非烹饪专业人士。（关于 Nataniël Gomes；c3+；直接）
  - E6@5 [86578] ‘Kapsalon’ 这个名称来源于提供理发服务的理发店，而非食材。（关于 Kapsalon（这道菜）；c5+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳；E1@4 现在采纳
- 答案链：47（相连：kapsalon[c1 c5]、Rotterdam[c2]、Fries (fried potatoes)[c4]、Nataniël Gomes[c3 c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E2@5,E5@5) c4 ✔(E3@4) c5 ✔(E3@5,E6@5) c6 ○ A ○
- 无据断言：鹿特丹于 1270 年建城。
- 机制：有进展、改正、无据断言。档位 有进展

