# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] 该菜肴于 1798 年首次被提及。（关于 Tortilla de patatas；c1+；直接）
  - E2@1 [83005] 该菜肴是一种土豆煎蛋卷，含有土豆这种蔬菜。（关于 Tortilla de patatas；c4+；推断）
  - E3@1 [83005] 该菜肴的发明者包括罗布莱多侯爵。（关于 Tortilla de patatas；c3+；推断）
  - E4@1 [41130] Adelina Patti 是 19 世纪歌剧歌手，非烹饪专业。（关于 Adelina Patti；c3+；直接）
  - E5@1 [41130] Prince Albert 是维多利亚女王的配偶，非烹饪专业。（关于 Prince Albert；c3+；直接）
  - E6@1 [41130] Alexandertorte 据称于 1818 年在赫尔辛基创作，晚于 16 世纪。（关于 Alexandertorte；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c3 c5（限定：tavern inn hotel restaurant）
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [90849] 该菜肴以 Robert H. Cobb 命名，他是人物而非提供服务的场所（如 tavern inn hotel restaurant）。（关于 Cobb salad；c5−；直接）
  - E2@2 [90849] 该菜肴由 Robert Cobb 制作，他是 restaurateur（餐饮业者），属于餐饮相关职业。（关于 Cobb salad；c3−；直接）
  - E3@2 [66622] 名称源于歌剧歌手，而非提供服务的场所。（关于 Melba Sauce；c5−；直接）
  - E4@2 [66622] 由厨师 Escoffier 创作，属于烹饪职业。（关于 Melba Sauce；c3−；直接）
  - E5@2 [66622] 创作于 1892 年，在 16 世纪之后。（关于 Melba Sauce；c1+；直接）
  - E6@2 [60394] Lemuel Benedict was a stockbroker, which is not a culinary profession.（关于 Lemuel Benedict；c3+；直接）
  - E7@2 [60394] The dish's origin story involves the Waldorf Hotel, a place providing service for money, though the name refers to the person Lemuel Benedict.（关于 Eggs Benedict；c5+；推断）
  - E8@2 [60394] The dish's origins are traced to 1894 or 1942, which is after the 16th century.（关于 Eggs Benedict；c1+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会；E7@2 没理会；E8@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #3
- 想查：未知｜c4 c5（限定：Spanish）
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 的原料包含茄子和西葫芦，且制作时需要将它们单独炸过。（关于 Pisto；c4+；直接）
  - E2@3 [86901] 文中列出食材包含茄子（蔬菜）并使用橄榄油进行初炒，符合含有油炸蔬菜的特征。（关于 Caponata siciliana；c4+；推断）
  - E3@3 [86901] 文中提到名字起源理论之一称其来自鱼"capone"（食材），与条件要求的“名字与食材无关”相悖。（关于 Caponata siciliana；c5−；推断）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #4
- 想查：未知｜c2 c3 c4 c5（限定：Spanish；tavern）
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] Gomes 是理发店老板，不属于烹饪行业。（关于 Nataniël 'Tati' Gomes；c3+；推断）
  - E2@4 [45139] 菜品包含薯条，属于炸蔬菜。（关于 kapsalon；c4+；推断）
  - E3@4 [45139] 菜名在荷兰语中意为“理发店”，指提供服务的场所。（关于 kapsalon；c5+；推断）
  - E4@4 [4480] 文中明确称其为米其林星级厨师，属于烹饪职业。（关于 Arturo Rivera Martínez；c3−；直接）
  - E5@4 [4480] 文中说明其 taco 仅包含玉米饼、酱汁和肉类，未提及炸蔬菜。（关于 Tacos El Califa de León；c4−；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会；E5@4 没理会
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1 c4 c5]、Rotterdam[c2]、barbershop[c3]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@4) c4 ✔(E2@4) c5 ✔(E3@4) c6 ○ A ✔(E1@4)
- 机制：有进展、自加限定。档位 有进展

## #5
- 想查：Nataniël 'Tati' Gomes｜c2 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] 去世时 47 岁（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E2@5 [277] 发明菜肴的城市是鹿特丹（文中未提及建城时间）（关于 Nataniël 'Tati' Gomes；c2+；推断）
  - E3@5 [277] 名称来源于发明者的理发店（提供收费服务的场所）（关于 kapsalon；c5+；直接）
  - E4@5 [86578] 文中明确记载他去世时 47 岁（关于 Nataniël 'Tati' Gomes；A+；直接）
  - E5@5 [86578] 他在鹿特丹创造了这道菜（文中未提及鹿特丹建城时间）（关于 Nataniël 'Tati' Gomes；c2+；推断）
  - E6@5 [86578] 他于 2023 年去世（关于 Nataniël 'Tati' Gomes；c6+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳；E4@5 采纳；E5@5 采纳；E6@5 采纳
- 答案链：Nataniël 'Tati' Gomes（相连：kapsalon[c1]、Rotterdam[c2]、Hairdresser/Barber[c3]、Fries[c4]、barbershop[c5]）
- 状态：c1 ○ c2 ✔(E2@5,E5@5) c3 ✔(E1@4) c4 ✔(E2@4) c5 ✔(E3@4,E3@5) c6 ✔(E6@5) A ✔(E1@5,E4@5)
- 无据断言：鹿特丹建立于 1270 年。
- 机制：有进展、无据断言。档位 有进展

