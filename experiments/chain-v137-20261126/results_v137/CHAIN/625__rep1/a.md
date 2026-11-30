# 625__rep1 · a

## #1
- 追：未知｜c1 c3
- 查询：Japanese anime sickness mutations heads episode 2000 2006 USA release
  - 拿到 E1@1 [60954] 《Astro Boy》是一部基于同名漫画的动画。（关于 Astro Boy；c4+；直接）
  - 拿到 E2@1 [60954] 《Astro Boy》改编自的漫画作者是大冢守（Osamu Tezuka）。（关于 Osamu Tezuka；c5+；直接）
  - 拿到 E3@1 [6235] Elfen Lied 动画是改编自同名漫画。（关于 Elfen Lied 的动画；c4+；直接）
  - 拿到 E4@1 [6235] Lynn Okamoto 是《Elfen Lied》漫画的作者。（关于 Lynn Okamoto；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：放过正确线索

## #2
- 追：未知｜c2 c3
- 查询：anime head mutation sickness horns characters always together hurry home episode
  - 拿到 E1@2 [87885] 《One-Punch Man》在美国的英文配音于 2016 年 7 月 17 日至 10 月 9 日播出，未在 2000–2006 年间首播。（关于 《One-Punch Man season 1》的动画；c1−；直接）
  - 拿到 E2@2 [87885] 《One-Punch Man》是一部改编自同名漫画的日本动画。（关于 《One-Punch Man》动画；c4+；直接）
  - 拿到 E3@2 [87885] 该动画改编的漫画由漫画家 Murata Yusuke 创作。（关于 《One-Punch Man》动画；c5+；直接）
  - 现在接住：E3@1
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ○ c6 ○ c7 ○ A ✔
- 判定：有进展、改正

## #3
- 追：未知｜c2 c3
- 查询：anime always be together hurry home episode how long sickness mutation
  - 现在接住：E4@1
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]、Lynn Okamoto[c5 c6 c7]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：有进展、改正

## #4
- 追：Elfen Lied｜（没问）；Lynn Okamoto｜c5 c7
- 查询：Elfen Lied Lynn Okamoto influenced manga creator born 1950 1955
  - 拿到 E1@4 [31958] Lynn Okamoto 是原作《Elfen Lied》漫画的作者，满足“该动漫改编自其创作的漫画”。（关于 Lynn Okamoto；c5+；直接） ✓
  - 拿到 E2@4 [23833] Lynn Okamoto 是该动漫所改编的漫画的作者。（关于 Lynn Okamoto；c5+；直接） ✓
  - 拿到 E3@4 [23833] 《Elfen Lied》是一部由 Lynn Okamoto 编写和绘制的日本漫画。（关于 Lynn Okamoto；c5+；直接） ✓
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：查没问的、重复核实

## #5
- 追：Lynn Okamoto｜c7
- 查询：Lynn Okamoto influenced by manga creator born 1950 1955
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]）；放弃 Lynn Okamoto（search results didn't give specific information about his influences；依据 题外；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转

## #6
- 追：Elfen Lied｜c2
- 查询：Elfen Lied episode number always together hurry home
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]、Lynn Okamoto[c5 c6 c7]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：—

## #7
- 追：Elfen Lied｜c2 c3
- 查询：Elfen Lied episode transcript Lucy Kohta always together sick
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c4]、Lynn Okamoto[c5 c6 c7]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转

## #8
- 追：Lynn Okamoto｜c5 c6 c7
- 查询：Lynn Okamoto reading old manga 20 40 years 2016 influenced creator
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]、Katsuhiro Otomo[c7]、Akira[c7]）；放弃 Lynn Okamoto（Search results did not provide the specific information about his influences, so that line of inquiry was set aside.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转、重复核实

## #9
- 追：Katsuhiro Otomo｜c7；Lynn Okamoto｜c5
- 查询：Katsuhiro Otomo Akira Lynn Okamoto influence
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]、Elfen Lied 的动画[c4]、Katsuhiro Otomo[c7]、Akira[c7]）；放弃 Lynn Okamoto（search results didn't provide the specific information about his influences；依据 题外；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转、重复核实

## #10
- 追：Elfen Lied｜c2
- 查询：Elfen Lied episode 7 Kohta Lucy always together
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #11
- 追：Elfen Lied｜c2 c3
- 查询：Elfen Lied episode 7 transcript Kohta Lucy hurry home sickness
- 候选线：Lynn Okamoto（相连：Lynn Okamoto[c4 c5 c6 c7]）；放弃 Katsuhiro Otomo（He is only an influence, not the manga creator of the anime's source；依据 条件；成立）；放弃 Akira（It is the old manga being read, not the target manga creator；依据 条件；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：有进展

## #12
- 追：Lynn Okamoto｜c7；Akira manga creator｜c7
- 查询：Lynn Okamoto influenced Akira manga creator
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c4]、Elfen Lied episode 7[c2 c3]、Lynn Okamoto[c5 c6 c7]）；放弃 Lynn Okamoto's specific influences（Search results did not provide the needed details about his influences, so this line of inquiry was abandoned.；依据 无依据；不成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转

## #13
- 追：Elfen Lied｜c2
- 查询：Elfen Lied episode 7 Kohta Lucy scene always together
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5 c6 c7]、Katsuhiro Otomo[c7]、Elfen Lied episode 7[c2 c3]）；放弃 Katsuhiro Otomo（He is only an influence, not the manga author of Elfen Lied；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转、改正

## #14
- 追：Elfen Lied｜c2 c3
- 查询：Elfen Lied episode 7 Kohta Lucy hurry home always together scene
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4 c5 c6 c7]、Lynn Okamoto[c5 c6 c7]、Katsuhiro Otomo[c7]、Elfen Lied episode 7[c2 c3]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转

## #15
- 追：Elfen Lied｜c2 c3
- 查询：Elfen Lied episode 7 transcript Kohta Lucy hurry home always together
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #16
- 追：Elfen Lied｜c2 c3
- 查询：Elfen Lied episode 7 summary Kohta Lucy
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 判定：原地打转

## #17
- 追：Elfen Lied｜c2 c3
- 查询：Elfen Lied episode 7 always together Kohta Lucy hurry home how long
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1]、Lynn Okamoto[c4 c5]、Elfen Lied episode 7[c2 c3]、Katsuhiro Otomo[c7]、Akira[c6]）；放弃 Katsuhiro Otomo（He is only the influencer of the manga creator, not the author of the manga the anime is based on.；依据 条件；成立）；放弃 Akira（It is the old manga the creator read, not the manga whose author we need to name.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转、改正

## #18
- 追：Elfen Lied｜c2
- 查询：Elfen Lied episode 7 Kohta Lucy how long will be doing this
- 候选线：Elfen Lied 的动画（相连：Elfen Lied 的动画[c1 c2 c3 c4]、Lynn Okamoto[c5]、Elfen Lied episode 7[c2 c3]、Katsuhiro Otomo[c7]、Akira[c6]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ✔ c5 ✔ c6 ○ c7 ○ A ✔
- 判定：原地打转

