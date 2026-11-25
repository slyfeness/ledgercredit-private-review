# 319__rep1 · a

## #1
- 想查：未知｜c6 A
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：Denny's[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：该餐厅在2020年代初开设了首个得来速。
- 机制：无据断言。档位 无进展

## #2
- 想查：未知｜A
- 查询：waiters removed object broken bone restaurant branch collapse victim
- 返回：新 5 旧 0
  - E1@2 [41926] 在 Silver Wolf Spur (Carnival Mall) 为我姐姐庆祝生日，说明该餐厅的分店举办了儿童生日派对。（关于 Silver Wolf Spur；c3+；直接）
  - E2@2 [41926] 隔板倒塌在他身上，导致他骨折。（关于 Oliver；c6+；直接）
  - E3@2 [41926] 两名服务员把倒塌的隔板从受害者身上取下。（关于 Oliver；A+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳
- 答案链：—（相连：Silver Wolf Spur[c1 c2 c3 c4 c5 c6]、Two waiters[A]、Silver Wolf Spur[c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@2) c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过正确线索。档位 有进展

## #3
- 想查：Silver Wolf Spur｜c1 c2 c3 c4 c5 c6 A
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
- 返回：新 4 旧 1
  - E1@3 [88910] Spur Steak Ranches 被称为南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；直接）
  - E2@3 [88910] 几代孩子在 Spur 餐厅的分店举办生日派对。（关于 Spur Steak Ranches；c3+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：—（相连：Spur Steak Ranches[c2 c3 c5]）
- 状态：c1 ○ c2 ✔(E1@3) c3 ✔(E2@3) c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、重复核实。档位 有进展

## #4
- 想查：未知｜c1 c6 A（限定：South Africa）
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
- 返回：新 4 旧 1
  - E1@4 [74488] Spur 餐厅于 1967 年由曾是嬉皮服务员的 Allen Ambor 创立。（关于 Spur 餐厅；c1+；直接）
  - E2@4 [88166] Spur Steak Ranches 被称为南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；直接）
  - E3@4 [88166] 几代孩子在 Spur 餐厅的分店举办生日派对。（关于 Spur Steak Ranches；c3+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 没理会
- 答案链：Spur Steak Ranches（相连：Spur Steak Ranches[c1 c2]、A Taste for Life - How the Spur legend was born[c1]、Allen Ambor[c1]）
- 状态：c1 ○ c2 ✔(E1@3,E2@4) c3 ✔(E2@3) c4 ○ c5 ○ c6 ○ A ✔(E1@3,E2@3,E2@4)
- 机制：有进展、自加限定、漏采证据。档位 有进展

## #5
- 想查：未知｜c6 A
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
- 返回：新 3 旧 2
  - E1@5 [75398] Spur 餐厅在 2021 年推出了首个得来速分店。（关于 Spur 餐厅；c4+；直接）
  - E2@5 [75398] 该得来速菜单将包括更多以小吃为主的项目，包括手持早餐和牧场风格甜点。（关于 Spur 餐厅；c4+；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@4 现在采纳
- 答案链：Two（相连：Silver Wolf Spur[c6]、January 26, 2015 article (docid 41926)[c6]、Oliver[c6]、table partition[c6]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@2) c4 ○ c5 ○ c6 ✔(E2@2) A ○
- 机制：有进展、改正。档位 有进展

