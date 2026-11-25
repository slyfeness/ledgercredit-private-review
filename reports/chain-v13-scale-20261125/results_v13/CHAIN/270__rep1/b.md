# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Paella 的起源在 15 世纪，未在 16 世纪之后被发现。（关于 Paella；c1−；直接）
  - E2@1 [41130] Agnès Sorel（1422–1450）被认为亲自创作了这道菜，满足该菜由非烹饪职业者制作的条件。（关于 Agnès Sorel；c3+；推断）
  - E3@1 [41130] Prince Albert（1819–1861）去世于1861年，满足在1500年后去世的条件。（关于 Prince Albert；c6+；直接）
  - E4@1 [41130] Louis Gabriel Suchet（1770–1826）去世于1826年，满足在1500年后去世的条件。（关于 Louis Gabriel Suchet；c6+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；排除 tavern（No dish named after a tavern matches all clues；依据 无依据；理由不成立）；排除 inn（No dish named after an inn matches all clues；依据 无依据；理由不成立）；排除 hotel（No dish named after a hotel matches all clues；依据 无依据；理由不成立）；排除 restaurant（No dish named after a restaurant matches all clues；依据 条件 c5；理由不成立）；排除 bar（No dish named after a bar matches all clues；依据 条件 c5；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：未知｜c3 c5（限定：tavern inn hotel restaurant）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [90849] Cobb 沙拉的名字是以人物 Robert H. Cobb 命名，而不是以提供服务的地点命名，故不满足‘名字指代提供服务的地点’的条件。（关于 Cobb salad；c5−；直接）
  - E2@2 [90849] Robert H. Cobb 是餐馆老板（restaurateur），属于烹饪相关职业，故不满足‘制作人非烹饪职业’的条件。（关于 Robert H. Cobb；c3−；直接）
  - E3@2 [66622] Melba sauce 是在约 1892 年由厨师 Escoffier 在伦敦的 Savoy 酒店创制的。（关于 Chef Escoffier；c3−；直接）
  - E4@2 [66622] Melba sauce 的名字来源于一位歌剧演员，而不是某个提供服务的场所。（关于 Melba sauce；c5−；直接）
  - E5@2 [9297] John Cooke 在开设 Cooke's Tavern 时提供食物，但他不是烹饪专业人士（需推断）（关于 John Cooke；c3+；推断）
  - E6@2 [60394] Lemuel Benedict 是一名股票经纪人，他点的早餐后来被称为 Eggs Benedict，说明该菜品是由非烹饪职业的人制作的。（关于 Lemuel Benedict；c3+；直接）
  - E7@2 [60394] 文中描述 Lemuel Benedict 为绅士而未提及其烹饪职业，暗示他不是厨师，满足非烹饪职业的条件。（关于 Lemuel Benedict；c3+；推断）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会；E7@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #3
- 想查：未知｜c4 c5 A（限定：Spanish）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 在烹饪时会把茄子和西葫芦分别油炸作为配料。（关于 Pisto；c4+；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：西班牙城市大约在1250年建立。
- 机制：原地打转、自加限定、放过线索、无据断言。档位 跑偏

## #4
- 想查：未知｜c3 c4 c5（限定：tavern）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël 'Tati' Gomes 是理发店老板，非烹饪职业，满足条件 c3。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E2@4 [45139] kapsalon 含有炸薯条（炸蔬菜），满足条件 c4。（关于 kapsalon；c4+；直接）
  - E3@4 [45139] kapsalon 的名称来源于‘hair salon’（理发店），该名称指代提供理发服务的场所，满足条件 c5。（关于 kapsalon；c5+；推断）
  - E4@4 [4480] Arturo Rivera Martínez 是一名米其林星级厨师，制作了该菜品。（关于 Arturo Rivera Martínez；c3−；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c3 c4 c5]、Rotterdam[c2]、Nataniël 'Tati' Gomes[c3 c6]、hair salon[c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ✔(E2@4) c5 ✔(E3@4) c6 ○ A ✔(E1@4)
- 机制：有进展、自加限定、放过线索。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜c1 c2 c3 c4 c5 c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 是理发师而非厨师，满足非烹饪职业的条件。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E2@5 [277] ‘kapsalon’ 这个名字来源于理发店（提供付费服务的场所），而不是食材，满足名称与提供服务的地点相关的条件。（关于 kapsalon；c5+；直接）
  - E3@5 [277] Nataniël 'Tati' Gomes 去世时年仅 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E4@5 [86578] Nataniël Gomes 是一名理发师，而非烹饪专业人士。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E5@5 [86578] 他于 2023 年去世，满足在 1500 年后且在 2023 年 12 月 31 日前去世。（关于 Nataniël 'Tati' Gomes；c6+；直接）
  - E6@5 [86578] 他去世时享年 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c2 c4 c5]、Rotterdam[c2]、fries[c4]、hair salon[c5]、Nataniël 'Tati' Gomes[c3 c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4,E1@5,E4@5) c4 ✔(E2@4) c5 ✔(E2@5,E3@4) c6 ✔(E5@5) A ✔(E3@5,E6@5)
- 无据断言：该菜在 1500 年后被发现。
- 机制：有进展、重复核实、无据断言。档位 有进展

