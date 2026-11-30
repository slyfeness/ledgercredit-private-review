# 319__rep1 · b

## #1
- 想查：未知｜c1 c4 c5
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 返回：新 5 旧 0
  - E1@1 [24293] 该餐厅于1953年开业，由Richard和Maurice McDonald创立，不符合1960年代由前嬉皮服务员创立的条件。（关于 位于加利福尼亚州道尼的麦当劳；c1−；直接）
- 处理：E1@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：该餐厅在2020年代初开设了首个得来速。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜A
- 查询：waiters removed object broken bone restaurant branch collapse victim
- 返回：新 5 旧 0
  - E1@2 [41926] 据该文章记载，移除倒塌隔板的服务员有两名。（关于 Silver Wolf Spur 的服务员；A+；直接）
  - E2@2 [41926] 文章记载，物体倒塌导致 Oliver 骨折。（关于 Oliver；c6+；直接）
- 处理：E1@2 采纳；E2@2 采纳
- 答案链：Silver Wolf Spur 的服务员（相连：Silver Wolf Spur 的服务员[c1 c2 c3 c4 c5]、Two waiters[c6]、Carnival Mall[c6]、Oliver[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@2) A ✔(E1@2)
- 机制：有进展、放过正确线索。档位 有进展

## #3
- 想查：Silver Wolf Spur｜c1 c5
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
- 返回：新 4 旧 1
  - E1@3 [88910] 该餐厅被称为南非最受欢迎的家庭餐厅（关于 South Africa's most popular family restaurant；c2+；推断）
  - E2@3 [88910] 几代儿童在该餐厅的分店举办生日派对（关于 Spur 餐厅；c3+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：Spur Steak Ranches（相连：South Africa's most popular family restaurant[c2]）
- 状态：c1 ○ c2 ✔(E1@3) c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：Spur Steak Ranches｜c1
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
- 返回：新 4 旧 1
  - E1@4 [74488] 该男子曾是嬉皮服务员，并于1967年开设了第一家Spur餐厅，满足‘餐厅于1960年代由前嬉皮服务员创立’的条件。（关于 Spur Steak Ranches；c1+；直接）
  - E2@4 [32978] Spur opened in South Africa in 1967, which satisfies the condition that the restaurant was founded in the 1960s.（关于 Spur Steak Ranches；c1+；直接）
  - E3@4 [88166] Spur Steak Ranches 是南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；直接）
  - E4@4 [88166] 几代儿童在 Spur Steak Ranches 的分店举办生日派对。（关于 Spur Steak Ranches；c3+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 没理会
- 答案链：Spur Steak Ranches（相连：A Taste for Life - How the Spur legend was born[c1]、Spur Steak Ranches[c2]、South Africa's most popular family restaurant[c2]）
- 状态：c1 ✔(E1@4,E2@4) c2 ✔(E1@3,E3@4) c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@4,E2@4,E3@4)
- 机制：有进展、放过线索、漏采证据。档位 有进展

## #5
- 想查：Two waiters｜c6 A
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
- 返回：新 3 旧 2
  - E1@5 [75398] Spur 在 2020 年代初推出了首个得来速，且其菜单包括更多以早餐外带和牧场式甜点为主的零食类项目。（关于 Spur；c4+；推断）
- 处理：E1@5 采纳；E4@4 现在采纳
- 答案链：Spur Steak Ranches（相连：Allen Ambor[c1]、South Africa's most popular family restaurant[c2]、Spur branches[c3]、Karenspark, Pretoria[c4]、Spur management[c5]、Silver Wolf Spur 的服务员[c6]、Oliver[c6]、A Taste for Life - How the Spur legend was born[c1]、Spur Steak Ranches[c2]）
- 状态：c1 ✔(E1@4,E2@4) c2 ✔(E1@3,E3@4) c3 ✔(E4@4) c4 ○ c5 ○ c6 ✔(E2@2) A ✔(E1@4,E2@4,E3@4,E4@4)
- 机制：有进展、改正。档位 有进展

