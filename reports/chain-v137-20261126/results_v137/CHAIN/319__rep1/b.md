# 319__rep1 · b

## #1
- 追：未知｜c1 c4 c5
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 候选线：Denny's（相连：Denny's[c1 c2 c3 c4 c5 c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c6 A
- 查询：waiters removed object broken bone restaurant branch collapse victim
  - 拿到 E1@2 [41926] 据2015年1月26日的文章，Silver Wolf Spur一家分店的物体倒塌导致儿童骨折，文中称有两名服务员迅速移走了倒塌的隔板。（关于 Silver Wolf Spur；c6+；直接） ✓
  - 拿到 E2@2 [41926] 文章中说明移走倒塌隔板用了两名服务员。（关于 Silver Wolf Spur；A+；直接） ✓
- 候选线：Silver Wolf Spur（相连：Silver Wolf Spur[c1 c2 c3 c4 c5]、Silver Wolf Spur[c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔ A ✔
- 判定：有进展、放过正确线索

## #3
- 追：Silver Wolf Spur｜c1 c5
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
  - 拿到 E1@3 [88910] Spur Steak Ranches 被称为南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；直接） ✓
  - 拿到 E2@3 [88910] Spur Steak Ranches 的装潢和标志采用了对美洲原住民的致敬元素。（关于 Spur Steak Ranches；c5+；直接） ✓
  - 拿到 E3@3 [88910] 几代孩子在 Spur 餐厅的分店里举办生日派对。（关于 Spur 餐厅；c3+；直接） ✓
- 候选线：Spur Steak Ranches（相连：Spur Steak Ranches[c2 c3 c5]、South Africa[c2]）；放弃 Silver Wolf Spur（Did not match the described South African chain and failed to satisfy the given criteria；依据 题外；不成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ c6 ○ A ✔
- 判定：有进展、放过线索、放过正确线索

## #4
- 追：Spur Steak Ranches｜c1
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
  - 拿到 E1@4 [74488] 《NB Publishers》中的句子表明，创始人曾是嬉皮服务员，并于1967年在1960年代创立了第一家Spur餐厅，满足c1条件。（关于 Spur Steak Ranches；c1+；直接） ✓
- 候选线：Spur Steak Ranches（相连：Spur Steak Ranches[c1 c2]、A Taste for Life - How the Spur legend was born[c1 c2]、Allen Ambor[c1 c2]、South Africa[c2]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ c5 ✔ c6 ○ A ✔
- 判定：有进展

## #5
- 追：Spur Steak Ranches｜c4
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
- 候选线：Spur Steak Ranches（相连：Allen Ambor[c1]、South Africa[c2]、birthday parties for generations of children[c3]、first drive‑thru (June 2021)[c4]、drive‑thru menu with snack‑focused items (breakfasts in‑hand, roadhouse‑style desserts)[c4]、management’s Native American tribute (logo, décor)[c5]、Silver Wolf Spur[c6]、two waiters[A]、Spur Steak Ranches[c1 c2]、A Taste for Life - How the Spur legend was born[c1 c2]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ c5 ✔ c6 ✔ A ✔
- 判定：改正

