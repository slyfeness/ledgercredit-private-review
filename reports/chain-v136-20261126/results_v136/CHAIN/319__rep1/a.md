# 319__rep1 · a

## #1
- 追：未知｜A
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 候选线：—；放弃 Wendy's（It is a fast‑food chain, whereas the target is described as a family restaurant chain.；依据 题外；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c6 A
- 查询：waiters removed object broken bone restaurant branch collapse victim
  - 拿到 E1@2 [41926] 在 2014 年 12 月 1 日，Silver Wolf Spur 餐厅的一个堆放的桌子隔板倒塌，导致 Oliver 骨折。（关于 Silver Wolf Spur；c6+；直接） ✓
  - 拿到 E2@2 [41926] 两名服务员把倒塌的隔板移走。（关于 Silver Wolf Spur；A+；直接） ✓
- 候选线：Silver Wolf Spur（相连：Oliver[c6]、Carnival Mall[c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔ A ✔
- 判定：有进展、放过正确线索

## #3
- 追：Silver Wolf Spur｜c1 c5 A
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
- 候选线：Spur Steak Ranches（相连：Spur Steak Ranches[c1 c2 c3 c4 c5]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：重复核实

## #4
- 追：未知｜c1（限定：South Africa）
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
  - 拿到 E1@4 [74488] Allen Ambor 曾是嬉皮服务员，并于 1967 年在南非创立了第一家 Spur 餐厅。（关于 Allen Ambor；c1+；直接） ✓
  - 拿到 E2@4 [32978] Spur 自称是南非最受欢迎的家庭餐厅（关于 Spur；c2+；直接） ✓
  - 拿到 E3@4 [88166] Spur Steak Ranches 是南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；直接） ✓
  - 拿到 E4@4 [88166] 几代孩子在 Spur Steak Ranches 的分店里庆祝生日。（关于 Spur Steak Ranches；c3+；直接） ✓
- 候选线：Spur Steak Ranches（相连：Spur Steak Ranches[c1 c2 c3]、A Taste for Life - How the Spur legend was born[c1]）
- 条件：c1 ○ c2 ✔ c3 ✔ c4 ○ c5 ○ c6 ○ A ✔
- 判定：有进展、自加限定

## #5
- 追：Spur Steak Ranches｜c4 c6 A
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
  - 拿到 E1@5 [75398] Spur Steak Ranches 在南非开设的首家得来速餐厅的菜单包括更多以小吃为主的项目，如手持早餐和牧场风格甜点。（关于 Spur Steak Ranches；c4+；直接） ✓
- 候选线：Spur Steak Ranches（相连：Allen Ambor[c1]、Spur Steak Ranches[c2 c3 c4 c5]、Silver Wolf Spur[c6]、A Taste for Life - How the Spur legend was born[c1]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ✔ A ✔
- 判定：有进展

