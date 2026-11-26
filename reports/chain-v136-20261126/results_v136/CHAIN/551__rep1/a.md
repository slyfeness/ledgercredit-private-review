# 551__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 over 300 appearances 2007 cup game saved substitute's shot | football player 2015 7 league appearances equalized added time 2016 1 appearance | football player retired 2020 testimonial match 2023
  - 拿到 E1@1 [87186] 文档中列出 Daniel Sturridge 的职业生涯出场次数为 160 次，未达到 300 次。（关于 Daniel Sturridge；c1−；直接）
  - 拿到 E2@1 [66830] 他在 2023/24 赛季首日完成第 550 场出场，表明他在 2020 年之后仍在踢球，未在 2020 年前退役。（关于 Craig Dundas；c1−；推断）
  - 拿到 E3@1 [20588] Gareth Bale 在 2025 年宣布退役，而不是在 2020 年前退役。（关于 Gareth Bale；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：放过正确线索

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2007 cup game saved substitute shot match report | football player 2011 substituted mistake led to goal | football player 2015 7 league appearances 2016 1 appearance retired 2020
  - 拿到 E1@2 [33675] Mark Schwarzer 在离开莱斯特城后于 2015‑16 赛季结束时退役，职业生涯出场超过 600 次，符合“截至 2020 年已退役且职业生涯出场超过 300 场”的条件。（关于 Mark Schwarzer；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6 A（限定：goalkeeper；2016）
- 查询：football player retired 2020 testimonial 2023 goalkeeper | football player 7 league appearances 2015 equalized added time | football player 2016 1 appearance club
  - 拿到 E1@3 [54073] Michael Bradley 在 2023 年才宣布退役，未在 2020 年前退役。（关于 Michael Bradley；c1−；直接）
  - 拿到 E2@3 [86315] 文中显示 Chiellini 于 2025 年宣布退役，未在 2020 年前退役。（关于 Giorgio Chiellini；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、自加限定

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6 A（限定：goalkeeper）
- 查询：football player 7 league appearances 2015 club 1 appearance 2016 | football player retired 2020 300 appearances testimonial 2023 goalkeeper | football player saved substitute's shot 2007 cup match report
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、自加限定、沿限定走

## #5
- 追：未知｜c2 c3 c4 A
- 查询：football player 2007 cup game saved substitute's shot match report goalkeeper | football player 2011 substituted mistake led to goal match report | football player 2015 7 league appearances equalized added time
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #6
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 career 300 appearances | football player testimonial match 2023 former player | football player 2015 joined club 7 league appearances
  - 拿到 E1@6 [52977] Robben 为切尔西、皇家马德里和拜仁慕尼黑共出场超过 300 次。（关于 Arjen Robben；c1+；直接）
  - 拿到 E2@6 [52977] 他在 2020 年复出前已退役，2020 年重新加盟格罗宁根。（关于 Arjen Robben；c1+；直接）
  - 拿到 E3@6 [25505] 截至2024年8月，Gareth Barry的职业生涯出场次数为653场，超过300场。（关于 Gareth Barry；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #7
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2015 joined club 7 league appearances one equalized added time | football player 2016 1 appearance club signed
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

