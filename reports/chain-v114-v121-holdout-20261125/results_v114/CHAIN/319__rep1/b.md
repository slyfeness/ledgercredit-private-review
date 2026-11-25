# 319__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6（限定：1960年代；2020年代初；致敬美洲原住民的外观）
- 查询：restaurant founded 1960s hippy waiter Native American look tribute drive-thru 2020s
- 返回：新 5 旧 0
  - E1@1 [20092] Dick's Drive-In 于 1954 年 1 月 28 日在西雅图开业。（关于 Dick's Drive-In；c1−；直接）
  - E2@1 [20092] Dick's Drive-In 在 1953 年向当地银行申请贷款，表明其创立于 1950 年代而非 1960 年代。（关于 Dick's Drive-In；c1−；直接）
  - E3@1 [24293] 位于加州道恩的麦当劳于 1953 年 8 月开业，属于 1950 年代的创立。（关于 Downey McDonald's；c1−；直接）
  - E4@1 [50110] 麦当劳于 1940 年在加州圣贝纳迪诺成立。（关于 McDonald's；c1−；直接）
  - E5@1 [18875] Wahpepah's Kitchen 于 2021 年 11 月 13 日在奥克兰开业，既不是 2020 年代初的首家得来速，也是以正宗美洲原住民料理为主，而非致敬美洲原住民的外观。（关于 Wahpepah's Kitchen；c4−、c5−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；排除 Dick's Drive-In（属于快餐连锁，不是家庭餐厅；依据 条件 c2；理由成立）；排除 McDonald's（属于快餐连锁，不是家庭餐厅；依据 条件 c2；理由成立）；排除 Wahpepah's Kitchen（不是家庭餐厅而是原住民餐厅；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #2
- 想查：未知｜c6 A
- 查询：waiters removed object broken bone restaurant branch collapse victim
- 返回：新 5 旧 0
  - E1@2 [41926] 两名服务员迅速移走了导致事故的桌隔。（关于 Silver Wolf Spur 事故；c6+、A+；直接）
  - E2@2 [41926] 搬运该桌隔共用了两名服务员。（关于 Silver Wolf Spur 事故；A+；直接）
  - E3@2 [41926] Oliver 因事故导致胫骨骨折。（关于 Oliver（受伤儿童）；c6+；直接）
  - E4@2 [41926] 事故发生在 Silver Wolf Spur（Carnival Mall）分店。（关于 Silver Wolf Spur；c6+；直接）
  - E5@2 [41926] 文章发布日期为 2015-01-26，属于中期 2010 年代。（关于 该文章；c6+；直接）
  - E6@2 [41926] 堆放在走道的桌隔在儿童玩耍时倒塌并压在其身上。（关于 Silver Wolf Spur 事故；c6+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳；E4@2 采纳；E5@2 采纳；E6@2 采纳
- 答案链：2（相连：Silver Wolf Spur 事故[c6]、two waiters[A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E1@2,E4@2,E6@2) A ○
- 机制：有进展。档位 有进展

## #3
- 想查：Silver Wolf Spur｜c1 c2 c3 c4 c5
- 查询：Silver Wolf Spur restaurant founded 1960s hippy waiter founder Native American
- 返回：新 4 旧 1
  - E1@3 [88910] Spur Steak Ranches 是南非最受欢迎的家庭餐厅。（关于 Spur Steak Ranches；c2+；直接）
  - E2@3 [88910] 几代儿童在 Spur 餐厅举办生日派对。（关于 Spur Steak Ranches；c3+；直接）
  - E3@3 [88910] Spur 餐厅的主题是对“美洲原住民”文化的明显致敬，标志是一位戴羽毛头饰的酋长。（关于 Spur Steak Ranches；c5+；直接）
  - E4@3 [88910] Spur 餐厅的装饰包括帐篷、战斧和图腾柱等美洲原住民元素。（关于 Spur Steak Ranches；c5+；直接）
  - E5@3 [88910] Spur 品牌的每家餐厅都会使用真实或想象的部落名称，如 Golden Spear Spur、Running Brave Spur 或 Cherokee Spur。（关于 Spur Steak Ranches；c5+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳；E4@3 采纳；E5@3 采纳
- 答案链：2（相连：Spur Steak Ranches[c2 c3 c5]、Silver Wolf Spur 事故[c6]、two waiters[A]）
- 状态：c1 ○ c2 ✔(E1@3) c3 ✔(E2@3) c4 ○ c5 ✔(E3@3,E4@3,E5@3) c6 ✔(E1@2,E4@2,E6@2) A ○
- 机制：有进展。档位 有进展

## #4
- 想查：Spur Steak Ranches｜c1 c4
- 查询：Spur Steak Ranches founded 1960s founder hippy waiter South Africa
- 返回：新 4 旧 1
  - E1@4 [74488] Allen Ambor从嬉皮服务员转变为在1967年开设了第一家Spur餐厅。（关于 Allen Ambor；c1+；直接）
  - E2@4 [32978] Spur于1967年在南非开业。（关于 Spur Steak Ranches；c1+；直接）
  - E3@4 [88166] Spur餐厅的主题是对美洲原住民文化的致敬，标志是一位戴羽毛头饰的酋长。（关于 Spur Steak Ranches；c5+；直接）
- 处理：E1@4 采纳；E2@4 没理会；E3@4 没理会
- 答案链：2（相连：Spur Steak Ranches[c1 c2 c3 c5]、Silver Wolf Spur 事故[c6]、two waiters[A]）
- 状态：c1 ○ c2 ✔(E1@3) c3 ✔(E2@3) c4 ○ c5 ✔(E3@3,E4@3,E5@3) c6 ✔(E1@2,E4@2,E6@2) A ○
- 机制：有进展、放过线索、漏采证据。档位 有进展

## #5
- 想查：Spur Steak Ranches｜c4
- 查询：Spur Steak Ranches drive-thru 2020s breakfast roadhouse dessert
- 返回：新 3 旧 2
  - E1@5 [75398] Spur Steak Ranches 在南非推出了首家得来速餐厅。（关于 Spur Steak Ranches；c4+；直接）
  - E2@5 [75398] 该得来速位于比勒陀利亚的 Karenspark。（关于 Spur Steak Ranches；c4+；直接）
  - E3@5 [75398] 得来速菜单将增加更多以小吃为主的项目，包括手持早餐和路边风格甜点。（关于 Spur Steak Ranches；c4+；直接）
  - E4@5 [75398] 该新闻稿的发布日期为 2021 年 6 月 1 日，属于 2020 年代初。（关于 Spur Steak Ranches；c4+；直接）
  - E5@5 [75398] 在得来速旁边还有一家传统的 Spur 餐厅，提供坐下来用餐的服务。（关于 Spur Steak Ranches；c4+；直接）
- 处理：E1@5 采纳；E2@5 没理会；E3@5 采纳；E4@5 采纳；E5@5 没理会；E2@4 现在采纳
- 答案链：2（相连：Spur Steak Ranches[c1 c2 c3 c5]、Silver Wolf Spur 事故[c6]、two waiters[A]）
- 状态：c1 ✔(E2@4) c2 ✔(E1@3) c3 ✔(E2@3) c4 ✔(E1@5,E3@5,E4@5) c5 ✔(E3@3,E4@3,E5@3) c6 ✔(E1@2,E4@2,E6@2) A ○
- 无据断言：Spur is the "coolest place to eat out" in youth surveys.
- 机制：有进展、放过线索、漏采证据、改正、无据断言。档位 有进展

