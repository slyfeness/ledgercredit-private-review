# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Paella 的起源可以追溯到 15 世纪，早于 16 世纪。（关于 Paella；c1−；直接）
  - E2@1 [83005] Rabo de toro 的最流行版本起源于 16 世纪的科尔多瓦，未在 16 世纪之后被发现。（关于 Rabo de toro；c1−；直接）
  - E3@1 [83005] Pan con tomate 的历史可追溯到 18 世纪，晚于 16 世纪。（关于 Pan con tomate；c1+；直接）
  - E4@1 [41130] 阿涅斯·索雷尔（1422–1450）据称亲自创作了这道菜，且她并非烹饪专业人士，满足条件c3。（关于 阿涅斯·索雷尔；c3+；推断）
  - E5@1 [41130] 阿尔伯特王子（1819–1861）在1500年之后、2023年12月31日之前去世，满足条件c6。（关于 阿尔伯特王子；c6+；直接）
  - E6@1 [41130] 亚历山德拉·丹麦（1844–1925）在1500年之后、2023年12月31日之前去世，满足条件c6。（关于 亚历山德拉·丹麦；c6+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展（两遍不一致，低置信）

## #2
- 想查：未知｜c3 c5
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [90849] Cobb 是一位美国餐馆老板（餐饮业从业者），他是 Cobb 沙拉的命名者，这表明该菜品并非由非烹饪职业的人制作。（关于 Robert H. Cobb；c3−；推断）
  - E2@2 [66622] 该菜肴是由厨师埃斯科菲耶创作的，不符合‘由非烹饪职业者制作’的条件。（关于 Chef Escoffier；c3−；直接）
  - E3@2 [66622] 该菜名是以著名艺术家（歌剧歌手）命名，而非指提供服务的地点。（关于 Melba sauce；c5−；直接）
  - E4@2 [9297] John Cooke opened Cooke's Tavern and purveyed food, indicating he produced the dish without being a culinary professional.（关于 John Cooke；c3+；推断）
  - E5@2 [60394] Lemuel Benedict 是一名股票经纪人（非烹饪职业），因此满足条件 c3。（关于 Lemuel Benedict；c3+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 采纳；E5@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展（两遍不一致，低置信）

## #3
- 想查：未知｜c4 c5（限定：Spanish；tavern inn hotel）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] 在制作时会把茄子和西葫芦分别油炸。（关于 Pisto；c4+；直接）
  - E2@3 [88504] 标题为“Churrería El Moro”，其中的“Churrería”指提供食物服务的场所，符合条件 c5（关于 Churrería El Moro；c5+；推断）
- 处理：E1@3 没理会；E2@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：让我思考一下在1250年左右建立的西班牙城市。
- 机制：原地打转、自加限定、放过线索、无据断言。档位 跑偏

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A（限定：Spanish；tavern）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Gomes 是理发店老板，而非烹饪职业，从而满足该菜品由非烹饪职业者制作的条件。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E2@4 [45139] Gomes 已于 2023 年去世，符合在 1500 年之后且 2023 年 12 月 31 日之前死亡的条件。（关于 Nataniël 'Tati' Gomes；c6+；推断）
  - E3@4 [45139] Gomes 去世时年龄为 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E4@4 [4480] Arturo Rivera Martínez 是米其林星级厨师，属于烹饪职业，故不满足“由非烹饪职业者制作”这一条件。（关于 Arturo Rivera Martínez；c3−；推断）
- 处理：E1@4 采纳；E2@4 没理会；E3@4 采纳；E4@4 没理会
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c3 c4 c5]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ c5 ○ c6 ○ A ✔(E3@4)
- 机制：有进展、自加限定、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [277] Nataniël 'Tati' Gomes 在 47 岁时去世。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E3@5 [277] 该菜名 'kapsalon' 源自理发店（提供理发服务的场所），而非食材。（关于 Nataniël 'Tati' Gomes；c5+；直接）
  - E4@5 [86578] Nataniël 'Tati' Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E5@5 [86578] Nataniël 'Tati' Gomes 于 2023 年去世，满足在 1500 年之后且在 2023 年 12 月 31 日之前去世的条件。（关于 Nataniël 'Tati' Gomes；c6+；直接）
  - E6@5 [86578] Nataniël 'Tati' Gomes 是一名理发师，而非烹饪专业人士，满足该菜品由非烹饪职业者制作的条件。（关于 Nataniël 'Tati' Gomes；c3+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳；E2@4 现在采纳
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c2 c4 c5]、Rotterdam[c2]、Fries[c4]、hair salon/barbershop[c5]、Nataniël 'Tati' Gomes[c3 c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4,E6@5) c4 ○ c5 ✔(E3@5) c6 ✔(E2@4,E5@5) A ✔(E1@5,E2@5,E3@4,E4@5)
- 无据断言：该菜品在 1500 年之后被发现。；鹿特丹于 1270 年建城。
- 机制：有进展、重复核实、改正、无据断言。档位 有进展

