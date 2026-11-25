# 551__rep1 · b

## #1
- 想查：未知｜c1 c3 c5 c6 c7 c9
- 查询：football player retired 2020 over 300 appearances 2007 cup game saved substitute's shot | football player 2015 7 league appearances equalized added time 2016 1 appearance | football player retired 2020 testimonial match 2023
- 返回：新 15 旧 0
  - E1@1 [44342] 史蒂文·杰拉德在2015年结束职业生涯，累计出场710次，满足c1（截至2020年已退役且出场超过300次）（关于 Steven Gerrard；c1+；推断）
  - E2@1 [13118] Bastock 于 2023 年退役，未在 2020 年前退役，因而不满足“截至 2020 年已退役”这一条件。（关于 Paul Bastock；c1−；直接）
  - E3@1 [13118] Fabio 在 2024 年（文章写作时间 2025 年的“去年”）退役，且仅有 295 场出场，未达到 300 场的要求，因而不满足该条件。（关于 Fabio；c1−；直接）
  - E4@1 [23647] James Milner 在 2023 年 5 月 28 日仍有出场记录，表明他在 2020 年并未退役。（关于 James Milner；c1−；推断）
  - E5@1 [87186] Daniel Sturridge 的职业生涯出场次数为 160，未达到 300 次。（关于 Daniel Sturridge；c1−；推断）
  - E6@1 [87186] Daniel Sturridge 的职业生涯在 2019 年结束，已在 2020 年前退役。（关于 Daniel Sturridge；c1−；推断）
  - E7@1 [66830] Craig Dundas 在 2023/24 赛季首日第 550 场出场，表明他在 2020 年后仍在踢球，不满足退休于 2020 年的条件。（关于 Craig Dundas；c1−；推断）
  - E8@1 [20588] Gareth Bale 在 2025 年宣布退役，而非 2020 年。（关于 Gareth Bale；c1−；推断）
  - E9@1 [20588] Gareth Bale 于 2022 年加入 LAFC，而非 2015 年。（关于 Gareth Bale；c5−；直接）
  - E10@1 [20588] Gareth Bale 在美国的 LAFC 退役，结束职业生涯于不同的洲。（关于 Gareth Bale；c8+；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会；E8@1 没理会；E9@1 没理会；E10@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 无据断言：2007 年的杯赛中，他扑出了替补的射门。
- 机制：放过线索、放过正确线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 c8 c9 A
- 查询：football player 2007 cup game saved substitute shot match report | football player 2011 substituted mistake led to goal | football player 2015 7 league appearances 2016 1 appearance retired 2020
- 返回：新 9 旧 3
  - E1@2 [33675] Mark Schwarzer 在 2015-16 赛季结束后退役，职业生涯出场超过 300 次。（关于 Mark Schwarzer；c1+；推断）
  - E2@2 [33675] Mark Schwarzer 退役后转型为媒体评论员，从事专业职业。（关于 Mark Schwarzer；c2+；推断）
  - E3@2 [33675] Kasper Schmeichel 在 2020 年仍是 Leicester 的首发门将，未退役。（关于 Kasper Schmeichel；c1−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c1 c5 c6 c7 c9 A（限定：goalkeeper；2016）
- 查询：football player retired 2020 testimonial 2023 goalkeeper | football player 7 league appearances 2015 equalized added time | football player 2016 1 appearance club
- 返回：新 6 旧 9
  - E1@3 [54073] Michael Bradley 将在 2023 赛季结束后退役，未在 2020 前退役。（关于 Michael Bradley；c1−；直接）
  - E2@3 [54073] Michael Bradley 在 2023 年达到了 300 场出场次数，未超过 300 场。（关于 Michael Bradley；c1−；直接）
  - E3@3 [54073] 文档中提到 Michael Bradley 为该球员的姓名。（关于 Michael Bradley；A+；直接）
  - E4@3 [44465] 标题中出现了球员 Léo Scienza 的全名，提供了该球员的名字和姓氏。（关于 Léo Scienza；A+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、自加限定、放过线索。档位 跑偏

## #4
- 想查：未知｜c1 c3 c5 c7 c9
- 查询：football player 7 league appearances 2015 club 1 appearance 2016 | football player retired 2020 300 appearances testimonial 2023 goalkeeper | football player saved substitute's shot 2007 cup match report
- 返回：新 1 旧 14
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：未知｜c3 c4 c5 c6 A（限定：goalkeeper）
- 查询：football player 2007 cup game saved substitute's shot match report goalkeeper | football player 2011 substituted mistake led to goal match report | football player 2015 7 league appearances equalized added time
- 返回：新 2 旧 12
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #6
- 想查：未知｜c1 c5 c9 A
- 查询：football player retired 2020 career 300 appearances | football player testimonial match 2023 former player | football player 2015 joined club 7 league appearances
- 返回：新 4 旧 10
  - E1@6 [52977] Robben 为切尔西、皇家马德里和拜仁慕尼黑共出场超过300次。（关于 Arjen Robben；c1+；直接）
  - E2@6 [52977] Robben 在2020年复出，说明他在2020年并未退休。（关于 Arjen Robben；c1−；直接）
  - E3@6 [25505] Gareth Barry 的职业生涯出场次数超过 300 场（共 653 场）。（关于 Gareth Barry；c1+；直接）
  - E4@6 [25505] 文中未提及 Gareth Barry 在 2020 年已退役。（关于 Gareth Barry；c1−；推断）
  - E5@6 [50686] Adnan Januzaj 在 2022 仍在效力，未在 2020 退休，且累计联赛出场次数约 252（从 caps1‑7 统计），未达到 300 次（关于 Adnan Januzaj；c1−；推断）
  - E6@6 [50686] Adnan Januzaj 在 2015–2016 赛季为 Borussia Dortmund（租借）出场 6 次，而不是 7 次（关于 Adnan Januzaj；c5−；直接）
  - E7@6 [50686] 文档中 name: Adnan Januzaj 给出了该球员的名字（关于 Adnan Januzaj；A+；直接）
- 处理：E1@6 没理会；E2@6 没理会；E3@6 没理会；E4@6 没理会；E5@6 没理会；E6@6 没理会；E7@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #7
- 想查：未知｜c5 c6 c7 A
- 查询：football player 2015 joined club 7 league appearances one equalized added time | football player 2016 1 appearance club signed
- 返回：新 3 旧 5
  - E1@7 [76837] 标题 '#7 Cristiano Ronaldo' 给出了该球员的名字。（关于 Cristiano Ronaldo；A+；直接）
  - E2@7 [76837] 标题 '#7 Cristiano Ronaldo' 给出了该球员的名字。（关于 Cristiano Ronaldo；A+；直接）
  - E3@7 [44642] Fredy Mascarenhas 在 28 岁时退役并移居加勒比海的百慕大，并在该洲的俱乐部效力，完成了在不同大陆的职业生涯。（关于 Fredy Mascarenhas；c8+；推断）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

