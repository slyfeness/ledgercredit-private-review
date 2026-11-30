# 270__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] 该菜肴于 1798 年首次被提及。（关于 Tortilla de patatas；c1+；直接）
  - E2@1 [83005] 该菜肴由农民创造。（关于 Paella；c3+；直接）
  - E3@1 [83005] 该菜肴可追溯至 18 世纪。（关于 Pan con tomate；c1+；直接）
  - E4@1 [41130] 阿涅丝·索雷尔被认为亲自创作了 Woodcock salmis Agnès Sorel 这道菜，且她并非烹饪专业人士（1422–1450 年人物）。（关于 Agnès Sorel；c3+；推断）
  - E5@1 [41130] Poularde Adelina Patti 以 19 世纪歌剧演唱家命名，暗示该菜品发现于 16 世纪之后。（关于 Adelina Patti；c1+；推断）
  - E6@1 [41130] 阿尔伯特亲王（Prince Albert）生于 1819 年，卒于 1861 年，符合去世后 1500 年之后 2023 年之前的条件。（关于 Prince Albert；c6+；直接）
  - E7@1 [1500] 咖喱作为一道菜在印度始于 17 世纪。（关于 咖喱；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c3 c5（限定：tavern inn hotel restaurant）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [90849] 科布沙拉是以罗伯特·H·科布（Robert H. Cobb）的名字命名，而非提供服务的场所。（关于 Cobb salad；c5−；直接）
  - E2@2 [90849] 罗伯特·H·科布是一名餐馆老板（restaurateur），属于餐饮行业 profession。（关于 Robert H. Cobb；c3−；直接）
  - E3@2 [66622] 该菜肴由厨师 Escoffier 创作，属于烹饪职业。（关于 Melba Sauce；c3−；直接）
  - E4@2 [66622] 该菜肴以歌剧演唱家 Nellie Melba 命名，而非提供服务的场所。（关于 Melba Sauce；c5−；推断）
  - E5@2 [60394] 文中称其为 stockbroker（股票经纪人），不属于烹饪职业。（关于 Lemuel Benedict；c3+；直接）
  - E6@2 [60394] 文中提到该菜肴的起源订单发生在 Waldorf Hotel（酒店），符合 restriction 中的 hotel 类型，但文中未明确说明名字指代该地点。（关于 Eggs Benedict；c5+；推断）
  - E7@2 [60394] 文中提到订单下于 1894 年，晚于 16 世纪。（关于 Eggs Benedict；c1+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会；E7@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #3
- 想查：未知｜c4 c5（限定：Spanish）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 的制作包含茄子和西葫芦，且制作过程中会将它们单独炸过。（关于 Pisto；c4+；直接）
  - E2@3 [86901] 该菜肴包含茄子（蔬菜）并用橄榄油初炒（sauté）。（关于 Caponata Siciliana；c4+；推断）
  - E3@3 [86901] 名称起源理论称其来自一种叫"capone"的鱼，而非提供服务的地点。（关于 Caponata Siciliana；c5−；直接）
  - E4@3 [86901] 该菜肴为西西里式（地区），文中未提及发现于某座 13 世纪中叶建立的城市。（关于 Caponata Siciliana；c2−；推断）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #4
- 想查：未知｜c2 c3 c4 c5 A（限定：Spanish；tavern；fried potato）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] 他是理发店老板，不属于烹饪相关行业。（关于 Nataniël 'Tati' Gomes；c3+；推断）
  - E2@4 [45139] 菜名在荷兰语中意为“理发店”，指提供服务的场所而非食材。（关于 Kapsalon；c5+；推断）
  - E3@4 [45139] 去世时年龄为 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E4@4 [4480] 文中称其为 Michelin-starred chef，属于烹饪相关职业。（关于 Arturo Rivera Martínez；c3−；直接）
  - E5@4 [4480] 文中说明食材只有 tortilla, sauce, meat，不包含炸蔬菜。（关于 Tacos El Califa de León；c4−；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 没理会
- 答案链：Nataniël 'Tati' Gomes（相连：Kapsalon[c1 c4 c5]、Rotterdam[c2]、barbershop[c3 c5]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ○ c5 ✔(E2@4) c6 ○ A ✔(E3@4)
- 无据断言：鹿特丹建立于 1270 年。
- 机制：有进展、自加限定、无据断言。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜c2 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] 文中明确说明他去世时年仅 47 岁。（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [277] 文中指出他是鹿特丹的理发师并在此发明了该菜肴，但未提及鹿特丹的建立时间。（关于 Nataniël 'Tati' Gomes；c2+；推断）
  - E3@5 [277] 文中说明菜肴名为"kapsalon"是因为发明者拥有一家理发店（提供收费服务的场所）。（关于 Nataniël 'Tati' Gomes；c5+；直接）
  - E4@5 [86578] 他于 2023 年去世，享年 47 岁（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E5@5 [86578] 他创作的菜肴发现于鹿特丹（文中未说明该城市建城时间）（关于 Nataniël 'Tati' Gomes；c2+；推断）
  - E6@5 [86578] 他是一名理发师（文中未明说是否属于烹饪行业）（关于 Nataniël 'Tati' Gomes；c3+；推断）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳
- 答案链：Nataniël 'Tati' Gomes（相连：Kapsalon[c1 c5]、Rotterdam[c2]、Fries[c4]、barbershop[c5]）
- 状态：c1 ○ c2 ✔(E2@5,E5@5) c3 ✔(E1@4,E6@5) c4 ○ c5 ✔(E2@4,E3@5) c6 ○ A ✔(E1@5,E3@4,E4@5)
- 无据断言：鹿特丹建立于 1270 年。
- 机制：有进展、重复核实、无据断言。档位 有进展

