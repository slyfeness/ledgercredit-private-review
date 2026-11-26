# 551__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 over 300 appearances 2007 cup game saved substitute's shot | football player 2015 7 league appearances equalized added time 2016 1 appearance | football player retired 2020 testimonial match 2023
  - 拿到 E1@1 [13118] Paul Bastock 在 2023 年才挂掉手套，未在 2020 年前退役，虽然出场次数超过 300 次。（关于 Paul Bastock；c1−；直接）
  - 拿到 E2@1 [13118] Fabio 在 2024 年左右退役，出场次数为 295 次，未达到 300 次且未在 2020 年前退役。（关于 Fabio；c1−；推断）
  - 拿到 E3@1 [23647] James Milner 的职业生涯累计出场 332 场，超过 300 场。（关于 James Milner；c1+；直接）
  - 拿到 E4@1 [23647] James Milner 的最后一次出场是 2023 年 5 月 28 日，说明他在 2020 年并未退役。（关于 James Milner；c1−；直接）
  - 拿到 E5@1 [66830] Craig Dundas在2023/24赛季首次出场，说明他在2020年之前并未退役。（关于 Craig Dundas；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：放过线索、放过正确线索

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2007 cup game saved substitute shot match report | football player 2011 substituted mistake led to goal | football player 2015 7 league appearances 2016 1 appearance retired 2020
  - 拿到 E1@2 [33675] Mark Schwarzer 在 2015‑16 赛季结束后退役，职业生涯在国内出场超过 600 次，符合“截至 2020 年已退役且职业生涯出场超过 300 场”的条件。（关于 Mark Schwarzer；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #3
- 追：未知｜c1 c4 c5 c6 A（限定：goalkeeper；2016）
- 查询：football player retired 2020 testimonial 2023 goalkeeper | football player 7 league appearances 2015 equalized added time | football player 2016 1 appearance club
  - 拿到 E1@3 [86315] Chiellini 于 2025 年宣布退役，未在 2020 年前退役。（关于 Giorgio Chiellini；c1−；直接）
  - 拿到 E2@3 [86315] Chiellini 是后卫而非守门员，未在 2007 年的杯赛中扑出替补的射门。（关于 Giorgio Chiellini；c2−；推断）
  - 拿到 E3@3 [86315] Chiellini 在洛杉矶FC 共出场 45 次，远超 2015 年仅 7 场联赛出场的要求。（关于 Giorgio Chiellini；c4−；推断）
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
- 追：未知｜c2 c3 c4 A（限定：goalkeeper）
- 查询：football player 2007 cup game saved substitute's shot match report goalkeeper | football player 2011 substituted mistake led to goal match report | football player 2015 7 league appearances equalized added time
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、自加限定、沿限定走

## #6
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player retired 2020 career 300 appearances | football player testimonial match 2023 former player | football player 2015 joined club 7 league appearances
  - 拿到 E1@6 [25505] Gareth Barry 在职业生涯中共出场 653 场，超过 300 场。（关于 Gareth Barry；c1+；直接）
  - 拿到 E2@6 [50686] 文档显示 Januzaj 在各俱乐部的出场次数分别为 50、6、25、132、10、11、18，累计仅 252 场，未达到 300 场的条件。（关于 Adnan Januzaj；c1−；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #7
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：football player 2015 joined club 7 league appearances one equalized added time | football player 2016 1 appearance club signed
  - 拿到 E1@7 [44642] Sandesh Jhingan截至2020仍在ATK Mohun Bagan有合同，未退休，也未达到职业生涯300场出场的条件。（关于 Sandesh Jhingan；c1−；直接）
  - 拿到 E2@7 [44642] Fredy Mascarenhas在28岁时退役，远早于2020年，且出场次数未达300场。（关于 Fredy Mascarenhas；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

