# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Tortilla de patatas（马铃薯煎蛋卷）首次在1798年于西班牙巴达霍斯省的Villanueva de la Serena被记载。（关于 Tortilla de patatas；c1+；直接）
  - E2@1 [83005] 该菜肴的发明归功于约瑟夫·德·特纳（Joseph de Tena）和罗布莱多侯爵（Marquis of Robledo）。（关于 Tortilla de patatas；c3+；直接）
  - E3@1 [83005] Tortilla de patatas是一道以马铃薯为主要原料的煎蛋卷，暗示使用了马铃薯（可油炸的蔬菜）。（关于 Tortilla de patatas；c4+；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c5 c3（限定：places such as tavern, inn, hotel, restaurant, bar）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [60394] Lemuel Benedict 是一名股票经纪人。（关于 Lemuel Benedict；c3+；直接）
  - E2@2 [60394] “Eggs Benedict” 这道菜的名称来源于 Lemuel Benedict 本人。（关于 Eggs Benedict；c5−；直接）
  - E3@2 [60394] “Eggs Benedict” 起源于一次在老 Waldorf 酒店的点单。（关于 Eggs Benedict；c5−；直接）
  - E4@2 [60394] Waldorf 酒店是一家提供付费住宿与餐饮服务的酒店。（关于 Waldorf Hotel；c5+；直接）
  - E5@2 [90849] Robert H. Cobb 是一位餐馆业主（restaurateur）。（关于 Robert H. Cobb；c3−；直接）
  - E6@2 [90849] Cobb 沙拉的名称来源于餐馆业主 Robert H. Cobb。（关于 Cobb salad；c5−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #3
- 想查：未知｜c5 c3 c4（限定：places such as tavern, inn, hotel, restaurant, bar）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 在烹饪时会将茄子油炸。（关于 Pisto；c4+；直接）
  - E2@3 [97588] Churrería El Moro 是一家提供油炸甜点的店铺。（关于 Churrería El Moro；c5+；直接）
  - E3@3 [97588] Churros 的主要原料是面粉、水和盐，不含蔬菜。（关于 Churros；c4−；直接）
  - E4@3 [97588] Churros 的名称与其原料或烹饪方式无关，而是指一种油炸甜点。（关于 Churros；c5−；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 没理会；E3@1 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、放过线索、改正。档位 有进展

## #4
- 想查：未知｜c5 c3 c4（限定：places such as tavern, inn, hotel, restaurant, bar）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Nataniël “Tati” Gomes 是一名理发店（barbershop）老板，非烹饪职业。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E2@4 [45139] 这道菜的名称 “kapsalon” 指的是理发店——一种以金钱换取服务的场所。（关于 kapsalon；c5+；直接）
  - E3@4 [45139] kapsalon 的配料中包含炸薯条（fries），即油炸土豆。（关于 kapsalon；c4+；直接）
  - E4@4 [45139] Nataniël Gomes 于 2023 年去世，享年 47 岁。（关于 Nataniël “Tati” Gomes；c6+；直接）
  - E5@4 [45139] kapsalon 起源于 2000 年代初期。（关于 kapsalon；c1+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 没理会
- 答案链：—（相连：kapsalon[c4 c5]、Nataniël “Tati” Gomes[c3 c6]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ✔(E3@4) c5 ✔(E2@4) c6 ○ A ○
- 机制：有进展、自加限定、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：Rotterdam｜c2（限定：founded in 1270）；Nataniël “Tati” Gomes｜c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277 / 86578] Nataniël “Tati” Gomes 去世时享年 47 岁。（关于 Nataniël “Tati” Gomes；c6+、A+；直接）
  - E2@5 [86578] Nataniël Gomes 是一名理发师（非烹饪职业）。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E3@5 [86578] “kapsalon” 一词在荷兰语中意为“理发店”，指代以金钱换取服务的场所。（关于 kapsalon（菜名）；c5+；直接）
  - E4@5 [86578] Kapsalon 的主要配料包括炸薯条（fries），即油炸土豆。（关于 Kapsalon；c4+；直接）
  - E5@5 [86578] Kapsalon 于 2003 年在荷兰创制，时间在 16 世纪之后。（关于 Kapsalon；c1+；直接）
- 处理：E1@5 采纳；E2@5 没理会；E3@5 采纳；E4@5 采纳；E5@5 采纳
- 答案链：47（相连：kapsalon[c4 c5]、Nataniël “Tati” Gomes[c3 c6]、Rotterdam[c2]）
- 状态：c1 ✔(E5@5) c2 ○ c3 ✔(E1@4) c4 ✔(E3@4,E4@5) c5 ✔(E2@4,E3@5) c6 ✔(E1@5) A ○
- 机制：有进展、自加限定、放过线索、漏采证据。档位 有进展

