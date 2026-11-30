# 319__rep1 · a

## #1
- 追：未知｜c1 c4 c5
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 候选线：—；放弃 Wendy's（It is a fast‑food chain, whereas the target is described as a family restaurant chain.；依据 题外；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c6 A
- 查询：waiters removed object broken bone restaurant branch collapse victim
  - 拿到 E1@2 [41926] 据该文章记载，事发时有两名服务员把倒塌的桌隔板移走。（关于 Silver Wolf Spur；c6+；直接） ✓
- 候选线：Silver Wolf Spur（相连：Oliver[c6]、Carnival Mall[c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔ A ✔
- 判定：有进展、放过正确线索

## #3
- 追：Silver Wolf Spur restaurant｜c1 c5
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
- 候选线：Spur Steak Ranches（相连：Spur Steak Ranches[c1 c2 c3 c4 c5]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #4
- 追：Spur Steak Ranches｜c1
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
  - 拿到 E1@4 [56760] Spur的标志展示了戴羽毛头饰的印第安酋长，表明其外观向美洲原住民致敬。（关于 Spur；c5+；直接） ✓
  - 拿到 E2@4 [74488] Spur 餐厅于 1967 年由曾是嬉皮服务员的创始人开设，符合“1960 年代由前嬉皮服务员创立”的条件。（关于 Spur；c1+；直接） ✓
  - 拿到 E3@4 [32978] Spur 自称是南非最受欢迎的家庭餐厅。（关于 Spur；c2+；直接） ✓
- 候选线：Spur Steak Ranches（相连：Spur Steak Ranches[c1 c2 c3]、A Taste for Life - How the Spur legend was born[c1]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展

## #5
- 追：Spur Steak Ranches｜c4
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
  - 拿到 E1@5 [75398] Spur公司在南非推出了其首个驱车通道餐厅，旨在为顾客提供更广泛的吸引力和便利。（关于 Spur Steak Ranches；c4+；直接） ✓
  - 拿到 E2@5 [75398] 该驱车通道的菜单将包括更多以小吃为主的项目，包括手持早餐和牧场风格的甜点。（关于 Spur Steak Ranches；c4+；直接） ✓
- 候选线：Spur Steak Ranches（相连：Allen Ambor[c1]、Spur Steak Ranches[c2 c3 c4 c5]、Silver Wolf Spur[c6]、A Taste for Life - How the Spur legend was born[c1]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ○ c6 ✔ A ✔
- 判定：有进展

