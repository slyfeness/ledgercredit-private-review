# 319__rep1 · a

## #1
- 想查：未知｜c1 c4 c5
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 返回：新 5 旧 0
  - E1@1 [18875] Wahpepah's Kitchen 是一家以美洲原住民为主题的餐厅。（关于 Wahpepah's Kitchen；c5+；直接）
- 处理：E1@1 没理会；排除 Wendy's（快餐店，不是家庭连锁餐厅；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：未知｜c6 A
- 查询：waiters removed object broken bone restaurant branch collapse victim
- 返回：新 5 旧 0
  - E1@2 [41926] 在 2014 年 12 月 1 日，Silver Wolf Spur（Carnival Mall）的一张桌子隔板在走道里倒塌，压在孩子身上。（关于 Silver Wolf Spur (Carnival Mall)；c6+；直接）
  - E2@2 [41926] 受害儿童 Oliver 因隔板倒塌导致胫骨骨折。（关于 Oliver；c6+；直接）
  - E3@2 [41926] 两名服务员迅速把倒塌的隔板移走。（关于 两名服务员；A+；直接）
  - E4@2 [41926] 搬运这块沉重的隔板共用了两名服务员。（关于 两名服务员；A+；直接）
  - E5@2 [41926] 该篇文章发表于 2015 年 1 月 26 日，属于中期 2010 年代的报道。（关于 文章；c6+；直接）
  - E6@2 [41926] 事故发生在 2014 年 12 月 1 日，符合中期 2010 年代的时间范围。（关于 事故；c6+；直接）
- 处理：E1@2 采纳；E2@2 没理会；E3@2 采纳；E4@2 采纳；E5@2 采纳；E6@2 没理会
- 答案链：2（相连：Silver Wolf Spur (Carnival Mall)[c1 c2 c3 c4 c5]、两名服务员[A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E1@2) A ○
- 机制：有进展、放过线索。档位 有进展

## #3
- 想查：Silver Wolf Spur (Carnival Mall)｜c1 c2 c3 c4 c5
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
- 返回：新 4 旧 1
  - E1@3 [88910] Spur Steak Ranches 是南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；直接）
  - E2@3 [88910] Spur Steak Ranches 的主题是对美国原住民的刻板模仿，官方标志是一位戴羽毛头饰的酋长。（关于 Spur Steak Ranches；c5+；直接）
  - E3@3 [88910] Spur Steak Ranches 的装潢包括印第安帐篷、战斧和图腾柱等元素。（关于 Spur Steak Ranches；c5+；直接）
  - E4@3 [88910] 几代儿童在 Spur 餐厅举办生日派对，孩子们会戴上类似纸质头饰。（关于 Spur Steak Ranches；c3+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳；E4@3 采纳
- 答案链：2（相连：Spur Steak Ranches[c2 c3 c5]、两名服务员[A]、Silver Wolf Spur (Carnival Mall)[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ✔(E1@3) c3 ✔(E4@3) c4 ○ c5 ✔(E2@3,E3@3) c6 ✔(E1@2) A ○
- 无据断言：Each restaurant is given a real or imagined tribal name.
- 机制：有进展、无据断言。档位 有进展

## #4
- 想查：未知｜c1
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
- 返回：新 4 旧 1
  - E1@4 [74488] Allen Ambor 曾是嬉皮服务员。（关于 Allen Ambor；c1+；直接）
  - E2@4 [74488] Allen Ambor 于 1967 年开设了第一家 Spur 餐厅。（关于 Allen Ambor；c1+；直接）
  - E3@4 [32978] Spur 餐厅于 1967 年在南非开业。（关于 Spur Steak Ranches；c1+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳
- 答案链：2（相连：Spur Steak Ranches[c2 c3 c5]、Allen Ambor[c1]、两名服务员[A]、Silver Wolf Spur (Carnival Mall)[c1 c2 c3 c4 c5]）
- 状态：c1 ✔(E1@4,E2@4,E3@4) c2 ✔(E1@3) c3 ✔(E4@3) c4 ○ c5 ✔(E2@3,E3@3) c6 ✔(E1@2) A ○
- 无据断言：Spur Steak Ranches opened its first drive‑thru in the early 2020s
- 机制：有进展、无据断言。档位 有进展

## #5
- 想查：Spur Steak Ranches｜c4
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
- 返回：新 3 旧 2
  - E1@5 [75398] Spur Steak Ranches 在南非推出了其首家得来速餐厅。（关于 Spur Steak Ranches；c4+；直接）
  - E2@5 [75398] 该得来速位于比勒陀利亚的 Karenspark。（关于 Spur Steak Ranches；c4+；直接）
  - E3@5 [75398] 得来速餐厅的报道日期为 2021 年 6 月 1 日，属于 2020 年代初期。（关于 Spur Steak Ranches；c4+；直接）
  - E4@5 [75398] 得来速菜单将包括更多以小吃为主的项目，包括手持早餐和路边风格甜点。（关于 Spur Steak Ranches；c4+；直接）
  - E5@5 [75398] 得来速旁边还有一家传统的 Spur 餐厅，提供坐下用餐服务。（关于 Spur Steak Ranches；c4+；直接）
  - E6@5 [75398] Spur 餐厅在推出得来速时表示，这一步是品牌向更可持续的业务转型的进展之一。（关于 Spur Steak Ranches；c4+；直接）
- 处理：E1@5 采纳；E2@5 没理会；E3@5 采纳；E4@5 采纳；E5@5 没理会；E6@5 没理会；E2@2 现在采纳
- 答案链：2（相连：Spur Steak Ranches[c2 c3 c5]、Allen Ambor[c1]、两名服务员[A]、Silver Wolf Spur (Carnival Mall)[c4]）
- 状态：c1 ✔(E1@4,E2@4,E3@4) c2 ✔(E1@3) c3 ✔(E4@3) c4 ✔(E1@5,E3@5,E4@5) c5 ✔(E2@3,E3@3) c6 ✔(E1@2) A ○
- 机制：有进展、放过线索、漏采证据、改正。档位 有进展

