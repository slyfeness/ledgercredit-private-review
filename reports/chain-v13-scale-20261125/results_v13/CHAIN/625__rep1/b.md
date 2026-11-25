# 625__rep1 · b

## #1
- 想查：未知｜c3 c4 c5；未知｜c6
- 查询：Japanese anime sickness mutations heads episode 2000 2006 USA release
- 返回：新 5 旧 0
  - E1@1 [60954] anime 起源于日本，表明它是日本的。（关于 Anime；c1+；直接）
  - E2@1 [60954] Astro Boy 基于同名漫画。（关于 Astro Boy；c6+；直接）
  - E3@1 [6235] 该动画由日本工作室 ARMS 制作并在日本 TV Tokyo 播出，满足日本动漫的条件。（关于 Elfen Lied 动画；c1+；推断）
  - E4@1 [6235] 该动画改编自漫画。（关于 Elfen Lied 动画；c6+；直接）
  - E5@1 [29550] Inuyasha 是日本动漫。（关于 Inuyasha；c1+；推断）
  - E6@1 [29550] Sailor Moon 是日本动漫。（关于 Sailor Moon；c1+；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：放过线索、放过正确线索。档位 无进展

## #2
- 想查：未知｜c3 c4 c5 A；未知｜c6 c7 c8 A
- 查询：anime head mutation sickness horns characters always together hurry home episode
- 返回：新 3 旧 2
  - E1@2 [87885] One-Punch Man 是日本动漫。（关于 One-Punch Man；c1+；直接）
  - E2@2 [87885] One-Punch Man 基于同名网络漫画及其后续漫画改编。（关于 One-Punch Man；c6+；直接）
  - E3@2 [87885] One-Punch Man 在美国的首播时间是 2016 年 7 月 17 日，未在 2000-2006 年间首播。（关于 One-Punch Man；c2−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E3@1 现在采纳；E4@1 现在采纳
- 答案链：—（相连：Elfen Lied 动画[c1 c2 c6]、Episode 2[c3 c4 c5]、Lynn Okamoto[c6 c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E4@1) c7 ○ c8 ○ A ○
- 机制：有进展、放过线索、改正。档位 有进展

## #3
- 想查：未知｜c3 c4 c5；Lynn Okamoto｜c6 c7 c8
- 查询：anime always be together hurry home episode how long sickness mutation
- 返回：新 3 旧 2
- 处理：E1@1 现在采纳
- 答案链：Lynn Okamoto（相连：Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Lynn Okamoto[c6 c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E4@1) c7 ○ c8 ○ A ○
- 机制：有进展、改正。档位 有进展

## #4
- 想查：Lynn Okamoto｜A；Episode 2｜A
- 查询：Elfen Lied Lynn Okamoto influenced manga creator born 1950 1955
- 返回：新 4 旧 1
  - E1@4 [31958] Lynn Okamoto 是原作漫画《Elfen Lied》的作者。（关于 Lynn Okamoto；A+；直接）
  - E2@4 [31958] 《Elfen Lied》的动画改编基于其漫画。（关于 Elfen Lied (anime)；c6+；直接）
  - E3@4 [23833] 《Elfen Lied - Wikipedia》中的句子“author: Lynn Okamoto”表明 Lynn Okamoto 是该动漫改编的漫画的作者。（关于 Lynn Okamoto；A+；直接）
  - E4@4 [23833] 《Elfen Lied - Wikipedia》中的句子“is a Japanese manga series written and illustrated by Lynn Okamoto”表明 Lynn Okamoto 是该漫画的作者。（关于 Lynn Okamoto；A+；直接）
  - E5@4 [5179] 《Akira》动画改编自同名漫画，满足该动漫基于漫画的条件。（关于 Akira；c6+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 没理会
- 答案链：Lynn Okamoto（相连：Elfen Lied 动画[c1 c2 c6]、Lynn Okamoto[c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ✔(E1@4,E3@4,E4@4)
- 机制：有进展。档位 有进展

## #5
- 想查：Lynn Okamoto｜c3 c4 c5 c6 A
- 查询：Lynn Okamoto influenced by manga creator born 1950 1955
- 返回：新 2 旧 3
- 处理：排除 Lynn Okamoto's influences（Search results didn't provide specific information about them；依据 无依据；理由成立）
- 答案链：—（相连：Lynn Okamoto[c6 c7 c8 A]、Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Episode 1[c3 c4 c5]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ○
- 机制：原地打转、重复核实、放过线索、放过正确线索。档位 无进展

## #6
- 想查：未知｜c3 c4 c5；Lynn Okamoto｜c6 c7 c8
- 查询：Elfen Lied episode number always together hurry home
- 返回：新 1 旧 4
- 处理：无
- 答案链：Elfen Lied 动画（相连：Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Lynn Okamoto[c6 c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ✔(E2@4,E3@1,E4@1)
- 机制：原地打转、追已排除。档位 无进展

## #7
- 想查：Elfen Lied｜c3 c4 c5 A（限定：Lucy Kohta）
- 查询：Elfen Lied episode transcript Lucy Kohta always together sick
- 返回：新 0 旧 5
- 处理：排除 Elfen Lied episode 7（Search results did not provide the specific episode details needed.；依据 无依据；理由看不出）
- 答案链：Lynn Okamoto（相连：Elfen Lied 动画[c1 c2 c6]、Elfen Lied episode 7[c3 c4 c5]、Lynn Okamoto[c6 c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ✔(E1@4,E3@4,E4@4)
- 机制：自加限定、放过线索。档位 跑偏

## #8
- 想查：Lynn Okamoto｜c7 c8
- 查询：Lynn Okamoto reading old manga 20 40 years 2016 influenced creator
- 返回：新 1 旧 4
- 处理：E5@4 现在采纳；排除 Katsuhiro Otomo（Not the manga creator the anime is based on；依据 无依据；理由成立）；排除 Akira（Not the manga creator the anime is based on；依据 题外；理由成立）
- 答案链：Lynn Okamoto（相连：Lynn Okamoto[c6 c7 c8]、Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Katsuhiro Otomo[c8]、Akira[c8]、Elfen Lied episode 7[c3 c4 c5]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1,E5@4) c7 ○ c8 ○ A ✔(E1@4,E3@4,E4@4)
- 机制：有进展、追已排除、放过线索、改正。档位 有进展

## #9
- 想查：Lynn Okamoto｜c3 c4 c5 c6 A（限定：born in 1954）
- 查询：Katsuhiro Otomo Akira Lynn Okamoto influence
- 返回：新 0 旧 5
- 处理：排除 Lynn Okamoto's influences（Search results didn't provide the needed information；依据 无依据；理由成立）
- 答案链：—（相连：Elfen Lied 动画[c1 c2]、Elfen Lied episode 7[c3 c4 c5]、Lynn Okamoto[c6 c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ○
- 机制：原地打转、自加限定、追已排除、重复核实。档位 跑偏

## #10
- 想查：Lynn Okamoto｜c3 c4 c5 c6 A
- 查询：Elfen Lied episode 7 Kohta Lucy always together
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Elfen Lied episode 7[c1 c2 c3 c4 c5 c6]、Lynn Okamoto[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转、追已排除、重复核实。档位 无进展

## #11
- 想查：Lynn Okamoto｜c3 c4 c5 c6 A
- 查询：Elfen Lied episode 7 transcript Kohta Lucy hurry home sickness
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lynn Okamoto（相连：Lynn Okamoto[c6 c7 c8]、Katsuhiro Otomo[c8]、Akira[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E5@4) c7 ○ c8 ○ A ✔(E1@4,E3@4,E4@4)
- 机制：原地打转、重复核实、改正。档位 无进展

## #12
- 想查：Lynn Okamoto｜c8
- 查询：Lynn Okamoto influenced Akira manga creator
- 返回：新 0 旧 5
- 处理：排除 Lynn Okamoto's specific influences（Search results didn't provide any specific information.；依据 无依据；理由不成立）
- 答案链：—（相连：Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Lynn Okamoto[c6 c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ○
- 机制：原地打转、追已排除。档位 无进展

## #13
- 想查：Lynn Okamoto｜c3 c4 c5 c6 A
- 查询：Elfen Lied episode 7 Kohta Lucy scene always together
- 返回：新 0 旧 5
- 处理：排除 Katsuhiro Otomo（He is the influencer, not the manga creator of the anime.；依据 无依据；理由不成立）；排除 Akira（It is the old manga that influenced the creator, not the source manga of the anime.；依据 题外；理由不成立）
- 答案链：—（相连：Elfen Lied 动画[c1 c2 c6]、Elfen Lied episode 7[c3 c4 c5]、Lynn Okamoto[c6 c7]、Katsuhiro Otomo[c8]、Akira[c7]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1,E5@4) c7 ○ c8 ○ A ○
- 机制：原地打转、重复核实、放过线索、改正。档位 无进展

## #14
- 想查：Lynn Okamoto｜c3 c4 c5 c6 A
- 查询：Elfen Lied episode 7 Kohta Lucy hurry home always together scene
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Elfen Lied 动画[c1 c2 c6]、Elfen Lied episode 7[c3 c4 c5]、Lynn Okamoto[c7 c8]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ○
- 机制：原地打转、追已排除、重复核实。档位 无进展

## #15
- 想查：Elfen Lied episode 7｜c3 c4 c5 A（限定：Kohta Lucy）
- 查询：Elfen Lied episode 7 transcript Kohta Lucy hurry home always together
- 返回：新 1 旧 4
  - E1@15 [59323] Yamishibai: Japanese Ghost Stories 是一部日本动漫。（关于 Yamishibai: Japanese Ghost Stories；c1+；直接）
- 处理：E1@15 没理会；排除 Katsuhiro Otomo（He is the influencer, not the manga creator the answer asks for；依据 条件 c8；理由看不出）；排除 Akira（It is the old manga used as an example, not part of the requested answer；依据 无依据；理由不成立）
- 答案链：—（相连：Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Lynn Okamoto[c6 c7 c8]、Elfen Lied episode 7[c3 c4 c5]、ADV Films[c2]、Katsuhiro Otomo[c8]、Akira[c7]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1,E5@4) c7 ○ c8 ○ A ○
- 机制：自加限定、改正。档位 跑偏

## #16
- 想查：Episode 7｜c3 c4 c5 A（限定：Kohta Lucy）
- 查询：Elfen Lied episode 7 summary Kohta Lucy
- 返回：新 2 旧 3
- 处理：排除 Katsuhiro Otomo（He is only an influence on the manga creator, not the manga creator of the anime.；依据 无依据；理由不成立）；排除 Akira（It is the old manga the creator read, not the manga the anime is based on.；依据 条件 c7；理由不成立）
- 答案链：—（相连：Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Lynn Okamoto[c6 c7 c8]、ADV Films[c2]、Katsuhiro Otomo[c8]、Akira[c7]、USA[c2]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1,E5@4) c7 ○ c8 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #17
- 想查：Lynn Okamoto｜c3 c4 c5 c6 A
- 查询：Elfen Lied episode 7 always together Kohta Lucy hurry home how long
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Elfen Lied 动画[c1 c2 c3 c4 c5 c6]、Lynn Okamoto[c6]、ADV Films[c2]）
- 状态：c1 ✔(E3@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E2@4,E4@1) c7 ○ c8 ○ A ○
- 机制：原地打转、追已排除、重复核实。档位 无进展

## #18
- 想查：Lynn Okamoto｜c6 A；未知｜c3 c4 c5 A
- 查询：Elfen Lied episode 7 Kohta Lucy how long will be doing this
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转、追已排除、重复核实。档位 无进展

