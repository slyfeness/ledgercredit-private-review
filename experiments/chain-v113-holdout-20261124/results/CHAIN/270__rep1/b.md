# 270__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4
- 查询：food dish discovered after 16th century city founded mid-13th century created by non-culinary professional fried vegetable
- 返回：新 5 旧 0
  - E1@1 [83005] Tortilla de patatas（马铃薯煎蛋卷）首次在1798年于西班牙的 Villanueva de la Serena（巴达霍斯）被提及。（关于 Tortilla de patatas；c1+；直接）
- 处理：E1@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c5 c3
- 查询：dish named after tavern inn hotel restaurant service money food created by non-chef
- 返回：新 4 旧 1
  - E1@2 [60394] Lemuel Benedict 是一名股票经纪人（非烹饪职业）。（关于 Lemuel Benedict；c3+；直接）
- 处理：E1@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c5 c4
- 查询：Spanish dish named after tavern inn hotel fried vegetable
- 返回：新 4 旧 1
  - E1@3 [66180] Pisto 在烹饪时会把茄子和西葫芦分别油炸。（关于 Pisto；c4+；直接）
- 处理：E1@3 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：未知｜c5 c3 c4
- 查询：Spanish dish named after tavern created by non-chef fried potato
- 返回：新 2 旧 3
  - E1@4 [45139] kapsalon 的名字来源于提供理发服务的 ‘hair salon’，即一种以金钱换取服务的场所。（关于 kapsalon（荷兰菜）；c5+；直接）
  - E2@4 [45139] 创作者 Nataniël “Tati” Gomes 是理发店老板，属于非烹饪职业。（关于 Nataniël “Tati” Gomes；c3+；直接）
  - E3@4 [45139] kapsalon 的配料包括炸薯条，即油炸土豆这种蔬菜。（关于 kapsalon（荷兰菜）；c4+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳
- 答案链：Nataniël “Tati” Gomes（相连：Nataniël “Tati” Gomes[c3]、fries (potato)[c4]、kapsalon（荷兰菜）[c5]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E3@4) c5 ✔(E1@4) c6 ○ A ✔(E2@4)
- 机制：有进展。档位 有进展

## #5
- 想查：Rotterdam｜c2（限定：founded in 1270）；Nataniël “Tati” Gomes｜c6 A
- 查询：kapsalon Nataniël Gomes Rotterdam city founded 1270 age at death
- 返回：新 4 旧 1
  - E1@5 [277] Nataniël “Tati” Gomes 在去世时年龄为 47 岁。（关于 Nataniël “Tati” Gomes；c6+、A+；直接）
- 处理：E1@5 采纳
- 答案链：47（相连：Nataniël “Tati” Gomes[c3]、fries (potato)[c4]、kapsalon（荷兰菜）[c5]、Rotterdam[c2]）
- 状态：c1 ○ c2 ○ c3 ✔(E2@4) c4 ✔(E3@4) c5 ✔(E1@4) c6 ✔(E1@5) A ○
- 无据断言：Rotterdam was founded in 1270 (mid-13th century)
- 机制：有进展、自加限定、无据断言。档位 有进展

