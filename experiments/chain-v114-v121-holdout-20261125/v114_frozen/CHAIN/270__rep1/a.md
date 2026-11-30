# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Paella 的起源可以追溯到 15 世纪。（关于 Paella；c1−；直接）
  - E2@1 [83005] Tortilla de patatas（西班牙土豆蛋饼）首次在 1798 年于 Villanueva de la Serena（巴达霍斯）被提及。（关于 Tortilla de patatas；c1+；直接）
  - E3@1 [83005] Tortilla de patatas 的发明归功于 Joseph de Tena 与 Robledo 公爵夫人，他们并非厨师职业。（关于 Tortilla de patatas；c3+；直接）
  - E4@1 [83005] Rabo de toro（牛尾炖菜）在 16 世纪的科尔多瓦出现了最流行的版本。（关于 Rabo de toro；c1−；直接）
  - E5@1 [83005] Pan con tomate（番茄面包）可追溯到 18 世纪的加泰罗尼亚农民时期。（关于 Pan con tomate；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：这种提供金钱换取服务的场所可能是酒馆、旅店、酒店、餐厅、酒吧等。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c5 c3（限定：places such as tavern, inn, hotel, restaurant, bar）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #3
- 想查：未知｜c5 c3 c4
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 在烹饪时会把茄子和西葫芦分别油炸后再与其他蔬菜混合。（关于 Pisto；c4+；直接）
  - E2@3 [97588] Churros 的配方只包含面粉、水和盐，没有任何蔬菜成分。（关于 Churros；c4−；直接）
  - E3@3 [97588] “Churrería El Moro” 这个名称指的是一家提供油炸甜点的店铺，属于提供付费服务的场所。（关于 Churros；c5+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #4
- 想查：未知｜c5 c3 c4（限定：tavern）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Kapsalon 的配料包括油炸薯条。（关于 Kapsalon；c4+；直接）
  - E2@4 [45139] Nataniël 'Tati' Gomes 是理发店老板，非烹饪职业。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E3@4 [45139] Kapsalon 的名称来源于理发店（提供付费服务的场所），而非其配料。（关于 Kapsalon；c5+；直接）
  - E4@4 [45139] Nataniël Gomes 于 2023 年 7 月去世，享年 47 岁。（关于 Nataniël Gomes；c6+；直接）
  - E5@4 [45139] Kapsalon 是荷兰菜。（关于 Kapsalon；无条件；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 没理会
- 答案链：—（相连：Kapsalon[c4 c5]、Nataniël 'Tati' Gomes[c3]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E1@4) c5 ✔(E3@4) c6 ○ A ○
- 机制：有进展、自加限定、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Rotterdam｜c2；Nataniël 'Tati' Gomes｜c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël 'Tati' Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël 'Tati' Gomes；c6+、A+；直接）
  - E2@5 [86578] Nataniël 'Tati' Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël 'Tati' Gomes；c6+、A+；直接）
  - E3@5 [86578] Nataniël 'Tati' Gomes 是 Kapsalon 的创作者。（关于 Nataniël 'Tati' Gomes；c3+；直接）
  - E4@5 [86578] Kapsalon 的名称来源于理发店（提供付费服务的场所），而非其配料。（关于 Kapsalon；c5+；直接）
  - E5@5 [86578] Kapsalon 的主要配料包括油炸薯条。（关于 Kapsalon；c4+；直接）
  - E6@5 [86578] Kapsalon 的地区标注为 Rotterdam。（关于 Rotterdam；无条件；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳
- 答案链：47（相连：Kapsalon[c4 c5]、Nataniël 'Tati' Gomes[c3 c6]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4,E3@5) c4 ✔(E1@4,E5@5) c5 ✔(E3@4,E4@5) c6 ✔(E1@5,E2@5) A ○
- 无据断言：Rotterdam was founded in 1270
- 机制：有进展、无据断言。档位 有进展

