# 319__rep1 · a

## #1
- 想查：未知｜c6 A
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：Denny's[c1 c2 c3 c4 c5]、IHOP[c1 c2 c3 c4 c5]、Wendy's[c1 c2 c3 c4 c5]、Applebee's[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：该餐厅在2020年代初开设了首个得来速。
- 机制：无据断言。档位 无进展

## #2
- 想查：未知｜c6 A
- 查询：waiters removed object broken bone restaurant branch collapse victim
- 返回：新 5 旧 0
  - E1@2 [41926] 桌子隔板在 Silver Wolf Spur 餐厅倒塌在受害者身上。（关于 Silver Wolf Spur；c6+；直接）
  - E2@2 [41926] Oliver 因此胫骨骨折。（关于 Oliver；c6+；直接）
  - E3@2 [41926] 两名服务员把倒塌的隔板移走。（关于 Silver Wolf Spur 的服务员；A+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳
- 答案链：Silver Wolf Spur（相连：Silver Wolf Spur[c1 c2 c3 c4 c5 c6]、Two waiters[A]、Oliver[c6]、Carnival Mall[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E1@2,E2@2) A ✔(E3@2)
- 机制：有进展、放过正确线索。档位 有进展

## #3
- 想查：Silver Wolf Spur｜c1 c5
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
- 返回：新 4 旧 1
  - E1@3 [40921] Werowocomoco 是一家美国原住民主题餐厅，其外观向美国原住民致敬。（关于 Werowocomoco；c5+；推断）
  - E2@3 [40921] 文中未提及 Werowocomoco 的管理层曾表示其外观向美国原住民致敬。（关于 Werowocomoco；c5−；推断）
  - E3@3 [88910] South Africa's most popular family restaurant（南非最受欢迎的家庭餐厅）（关于 Spur Steak Ranches（连锁餐厅）；c2+；直接）
  - E4@3 [88910] Generations of children have grown up having birthday parties at the restaurants（几代儿童在这些餐厅举办生日派对）（关于 Spur 餐厅（包括其分店）；c3+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 采纳；E4@3 采纳
- 答案链：Spur Steak Ranches（连锁餐厅）（相连：South Africa[c2]）
- 状态：c1 ○ c2 ✔(E3@3) c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E3@3)
- 机制：有进展。档位 有进展

## #4
- 想查：Spur Steak Ranches｜c1
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
- 返回：新 4 旧 1
  - E1@4 [74488] Spur Steak Ranches 于 1967 年由曾是嬉皮服务员的人创立。（关于 Spur Steak Ranches；c1+；直接）
  - E2@4 [32978] Spur 被称为南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；推断）
- 处理：E1@4 采纳；E2@4 采纳
- 答案链：Spur Steak Ranches（连锁餐厅）（相连：A Taste for Life - How the Spur legend was born[c1]、Spur Steak Ranches（连锁餐厅）[c2]、South Africa[c2]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4,E3@3) c3 ○ c4 ○ c5 ○ c6 ○ A ✔(E1@4,E2@4,E3@3)
- 机制：有进展。档位 有进展

## #5
- 想查：Spur Steak Ranches｜c4
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
- 返回：新 3 旧 2
  - E1@5 [75398] Spur 餐饮公司已推出其首家得来速餐厅（未说明开业时间是否在 2020 年代初）（关于 Spur；c4+；推断）
  - E2@5 [75398] Spur 的得来速菜单将包括更多以小吃为主的项目，如手持早餐和牧场式甜点（未说明该得来速是否为首家或开业时间）（关于 Spur；c4+；直接）
- 处理：E1@5 采纳；E2@5 采纳
- 答案链：Spur Steak Ranches（连锁餐厅）（相连：Allen Ambor[c1]、Spur Steak Ranches（连锁餐厅）[c2 c3 c4 c5]、Silver Wolf Spur[c6]、Oliver[c6]、A Taste for Life - How the Spur legend was born[c1]、South Africa[c2]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4,E3@3) c3 ○ c4 ○ c5 ○ c6 ✔(E1@2,E2@2) A ✔(E1@4,E2@4,E3@3)
- 机制：有进展。档位 有进展

