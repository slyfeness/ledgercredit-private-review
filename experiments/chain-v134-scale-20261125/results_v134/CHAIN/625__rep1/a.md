# 625__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：Japanese anime sickness mutations heads episode 2000 2006 USA release
- 返回：新 5 旧 0
  - E1@1 [60954] 《Astro Boy》是一部基于同名漫画的动画。（关于 Astro Boy；c4+；直接）
  - E2@1 [60954] 《Astro Boy》改编自的漫画作者是大冢守（Osamu Tezuka）。（关于 Osamu Tezuka；c5+；直接）
  - E3@1 [6235] Elfen Lied 动画是改编自同名漫画。（关于 Elfen Lied 的动画；c4+；直接）
  - E4@1 [6235] Lynn Okamoto 是《Elfen Lied》漫画的作者。（关于 Lynn Okamoto；c5+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：放过线索、放过正确线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：anime head mutation sickness horns characters always together hurry home episode
- 返回：新 3 旧 2
  - E1@2 [87885] 《One-Punch Man》在美国的英文配音于 2016 年 7 月 17 日至 10 月 9 日播出，未在 2000–2006 年间首播。（关于 《One-Punch Man season 1》的动画；c1−；直接）
  - E2@2 [87885] 《One-Punch Man》是一部改编自同名漫画的日本动画。（关于 《One-Punch Man》动画；c4+；直接）
  - E3@2 [87885] 该动画改编的漫画由漫画家 Murata Yusuke 创作。（关于 《One-Punch Man》动画；c5+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E3@1 现在采纳
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ○ c6 ○ c7 ○ A ✔(E3@1)
- 机制：有进展、放过线索、改正。档位 有进展（两遍不一致，低置信）

## #3
- 想查：未知｜c1 c2 c3 c5 A
- 查询：anime always be together hurry home episode how long sickness mutation
- 返回：新 3 旧 2
- 处理：E4@1 现在采纳
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]、Lynn Okamoto[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：有进展、改正。档位 有进展

## #4
- 想查：Lynn Okamoto｜c1 c2 c3 c5
- 查询：Elfen Lied Lynn Okamoto influenced manga creator born 1950 1955
- 返回：新 4 旧 1
  - E1@4 [31958] Lynn Okamoto 是原作《Elfen Lied》漫画的作者，满足“该动漫改编自其创作的漫画”。（关于 Lynn Okamoto；c5+；直接）
  - E2@4 [23833] Lynn Okamoto 是该动漫所改编的漫画的作者。（关于 Lynn Okamoto；c5+；直接）
  - E3@4 [23833] 《Elfen Lied》是一部由 Lynn Okamoto 编写和绘制的日本漫画。（关于 Lynn Okamoto；c5+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：重复核实。档位 无进展

## #5
- 想查：Lynn Okamoto｜c4 c5 c6 c7；未知｜c1 c2 c3
- 查询：Lynn Okamoto influenced by manga creator born 1950 1955
- 返回：新 2 旧 3
- 处理：排除 Lynn Okamoto（search results didn't give specific information about his influences；依据 题外；理由不成立）
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实。档位 无进展（两遍不一致，低置信）

## #6
- 想查：Lynn Okamoto｜c2 c3 c5 A
- 查询：Elfen Lied episode number always together hurry home
- 返回：新 1 旧 4
- 处理：无
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]、Lynn Okamoto[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实。档位 无进展

## #7
- 想查：未知｜c2 c3 c5 A
- 查询：Elfen Lied episode transcript Lucy Kohta always together sick
- 返回：新 0 旧 5
- 处理：无
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c4]、Lynn Okamoto[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转。档位 无进展

## #8
- 想查：Lynn Okamoto｜c2 c3 c5 A
- 查询：Lynn Okamoto reading old manga 20 40 years 2016 influenced creator
- 返回：新 1 旧 4
- 处理：排除 Lynn Okamoto（Search results did not provide the specific information about his influences, so that line of inquiry was set aside.；依据 条件 c7；理由成立）
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]、Katsuhiro Otomo[c7]、Akira[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实。档位 无进展

## #9
- 想查：Lynn Okamoto｜c2 c3 c5
- 查询：Katsuhiro Otomo Akira Lynn Okamoto influence
- 返回：新 0 旧 5
- 处理：排除 Lynn Okamoto（search results didn't provide the specific information about his influences；依据 题外；理由不成立）
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]、Elfen Lied 的动画[c4]、Katsuhiro Otomo[c7]、Akira[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实。档位 无进展

## #10
- 想查：Elfen Lied (anime)｜c2 c3 A
- 查询：Elfen Lied episode 7 Kohta Lucy always together
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：—。档位 无进展（两遍不一致，低置信）

## #11
- 想查：Lynn Okamoto｜c2 c3 c5 A
- 查询：Elfen Lied episode 7 transcript Kohta Lucy hurry home sickness
- 返回：新 0 旧 5
- 处理：排除 Katsuhiro Otomo（He is only an influence, not the manga creator of the anime's source；依据 条件 c5；理由成立）；排除 Akira（It is the old manga being read, not the target manga creator；依据 条件 c6；理由不成立）
- 答案链：Lynn Okamoto（相连：Lynn Okamoto[c4 c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E1@4,E2@4,E3@4,E4@1)
- 机制：原地打转、重复核实。档位 无进展（两遍不一致，低置信）

## #12
- 想查：Lynn Okamoto｜c2 c3 c5 A
- 查询：Lynn Okamoto influenced Akira manga creator
- 返回：新 0 旧 5
- 处理：排除 Lynn Okamoto's specific influences（Search results did not provide the needed details about his influences, so this line of inquiry was abandoned.；依据 无依据；理由不成立）
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c4]、Elfen Lied episode 7[c2 c3]、Lynn Okamoto[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实。档位 无进展

## #13
- 想查：Lynn Okamoto｜c2 c3 c5 A
- 查询：Elfen Lied episode 7 Kohta Lucy scene always together
- 返回：新 0 旧 5
- 处理：排除 Katsuhiro Otomo（He is only an influence, not the manga author of Elfen Lied；依据 条件 c5；理由成立）
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]、Katsuhiro Otomo[c7]、Elfen Lied episode 7[c2 c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实、改正。档位 无进展

## #14
- 想查：Lynn Okamoto｜c1 c2 c3 c5 A
- 查询：Elfen Lied episode 7 Kohta Lucy hurry home always together scene
- 返回：新 0 旧 5
- 处理：无
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]、Lynn Okamoto[c5 c6 c7]、Katsuhiro Otomo[c7]、Elfen Lied episode 7[c2 c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实。档位 无进展

## #15
- 想查：Lynn Okamoto｜c2 c3 A
- 查询：Elfen Lied episode 7 transcript Kohta Lucy hurry home always together
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #16
- 想查：Lynn Okamoto｜c2 c3 c5 A
- 查询：Elfen Lied episode 7 summary Kohta Lucy
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、重复核实。档位 无进展（两遍不一致，低置信）

## #17
- 想查：Lynn Okamoto｜c2 c3 c5
- 查询：Elfen Lied episode 7 always together Kohta Lucy hurry home how long
- 返回：新 0 旧 5
- 处理：排除 Katsuhiro Otomo（He is only the influencer of the manga creator, not the author of the manga the anime is based on.；依据 条件 c7；理由成立）；排除 Akira（It is the old manga the creator read, not the manga whose author we need to name.；依据 条件 c5 c6；理由成立）
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1]、Lynn Okamoto[c4 c5]、Elfen Lied episode 7[c2 c3]、Katsuhiro Otomo[c7]、Akira[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实、改正。档位 无进展

## #18
- 想查：Lynn Okamoto｜c2 c3 c5 A
- 查询：Elfen Lied episode 7 Kohta Lucy how long will be doing this
- 返回：新 0 旧 0
- 处理：无
- 答案链：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5]、Elfen Lied episode 7[c2 c3]、Katsuhiro Otomo[c7]、Akira[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E3@1) c5 ✔(E1@4,E2@4,E3@4,E4@1) c6 ○ c7 ○ A ✔(E3@1)
- 机制：原地打转、重复核实。档位 无进展

