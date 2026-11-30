# 429__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：society founded 1960s published article 2020s | college royal charter 1820s lecturer book published 2020s
- 返回：新 10 旧 0
  - E1@1 [60399] Psychonomic Society 于 1959 年成立，不符合在 1960 年代成立的条件（关于 Psychonomic Society；c1−；直接）
  - E2@1 [76240] 该 Society 成立于 1982 年，不在 1960 年代。（关于 《History》中的 Society；c1−；推断）
  - E3@1 [51796] 该协会在 2003 年时正式成立 44 年，推算成立于 1959 年，不在 1960 年代。（关于 The Society of Christian Ethics；c1−；推断）
  - E4@1 [86676] BSECS 成立于 1971 年，不符合在 1960 年代成立的条件。（关于 British Society for Eighteenth-Century Studies；c1−；直接）
  - E5@1 [86676] BSECS 成立于 1971 年，不符合在 1960 年代成立的条件。（关于 British Society for Eighteenth-Century Studies；c1−；直接）
  - E6@1 [57359] Animal Behavior Society 成立于 1964 年，满足 c1 条件（在 1960 年代成立）。（关于 Animal Behavior Society；c1+；直接）
  - E7@1 [98688] Queen's College at Kingston 于 1841 年获得皇家宪章，不符合 1820 年代的要求。（关于 Queen's College at Kingston；c4−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 采纳；E7@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：2020 2021 2022 2023 2024 2025；United Kingdom）
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 author lecturer college | college royal charter 1820s United Kingdom
- 返回：新 5 旧 5
- 处理：E1@1 现在采纳
- 答案链：—（相连：Psychonomic Society[c1 c2]、article (published ~2020-2025)[c2 c3 c5 c7]、college with royal charter in the 1820s[c4 c3]、publishing company founded in the 1980s[c6]、book (by author)[c5 c6]）
- 状态：c1 ✘(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、自加限定、改正。档位 有进展

## #3
- 想查：college with royal charter in the 1820s｜c4（限定：2020 2021 2022 2023 2024 2025；Psychonomic Bulletin Review）；article (published ~2020-2025)｜c2（限定：2020 2021 2022 2023 2024 2025；Psychonomic Bulletin Review）
- 查询：college royal charter 1826 1827 1828 1829 1830 | Psychonomic Bulletin Review article 2020 2021 2022 2023 2024 2025
- 返回：新 5 旧 5
  - E1@3 [70197] King's College London 于 1829 年获得皇家宪章。（关于 King's College London；c4+；直接）
  - E2@3 [70197] Durham University 于 1837 年获得皇家宪章，不在 1820 年代。（关于 Durham University；c4−；直接）
- 处理：E1@3 没理会；E2@3 没理会
- 答案链：—（相连：University College London[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：自加限定。档位 跑偏

## #4
- 想查：未知｜c3 c4 c5 c6 A（限定：psychology）
- 查询：University College London lecturer 2020 2021 2022 2023 2024 2025 book published | publishing company founded 1980s psychology
- 返回：新 9 旧 1
  - E1@4 [75843] Florian Mussgnug 是该书的作者（关于 Florian Mussgnug；A+；推断）
  - E2@4 [42638] 该出版公司成立于 1980 年代。（关于 出版公司；c6+；推断）
  - E3@4 [12258] Ginn & Company 成立于 1880 年代，而非 1980 年代。（关于 Ginn & Company；c6−；直接）
  - E4@4 [12258] John Robert Gregg 是文中提到的作者，提供了书的作者姓名。（关于 John Robert Gregg；A+；直接）
  - E5@4 [68567] Jessica Kingsley Publishers 成立于 1987 年，满足条件 c6（在 1980 年代成立）（关于 Jessica Kingsley Publishers；c6+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E4@4 没理会；E5@4 采纳
- 答案链：—（相连：UCL[c4]、Jessica Kingsley Publishers[c6]、Society founded in the 1960s[c1]、article (published ~2020-2025)[c2 c3]、Book written by the author[c5]、article (published ~2020-2025)[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E5@4) c7 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #5
- 想查：未知｜c3 c4 c5 c6 A
- 查询：UCL lecturer appointed 2020 2021 2022 2023 2024 book published | Jessica Kingsley Publishers book psychology author
- 返回：新 6 旧 4
  - E1@5 [76849] 该句指出 Horatio Clare 是该书的作者。（关于 Horatio Clare；A+；直接）
  - E2@5 [60531] 《Experience Psychology》的作者是 Laura King，满足题目所求的书籍作者姓名。（关于 Laura King；A+；直接）
- 处理：E1@5 没理会；E2@5 没理会
- 答案链：—（相连：Psychonomic Society[c1 c2]、UCL[c3 c4]）
- 状态：c1 ✘(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #6
- 想查：未知｜c2 c3（限定：2020 2021 2022 2023 2024 2025）
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 2025 lecturer | UCL psychology lecturer appointed 2020 2021 2022 2023 2024
- 返回：新 5 旧 5
- 处理：无
- 答案链：—（相连：Psychonomic Society[c1]、article (published ~2020-2025)[c2 c3]、University College London[c3 c4]、book (by author)[c5]、publishing company founded in the 1980s[c6]）
- 状态：c1 ✘(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #7
- 想查：未知｜c2 c3 A（限定：Psychonomic Bulletin Review；2024 2025；2024 2025；psychology）
- 查询：Psychonomic Bulletin Review article 2024 2025 author | UCL appointed lecturer 2024 2025 psychology
- 返回：新 2 旧 8
- 处理：无
- 答案链：—（相连：UCL[c4 c3]、Jessica Kingsley Publishers[c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E5@4) c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c3 c5 c6 A
- 查询：Jessica Kingsley Publishers book 2020 2021 2022 2023 2024 author | UCL appointed lecturer 2024 psychology book published
- 返回：新 5 旧 5
  - E1@8 [3540] Nicole Bailey 是《FAYE AND THE ETHER》的作者（关于 Nicole Bailey；A+；推断）
- 处理：E1@8 没理会
- 答案链：—（相连：Psychonomic Society[c1]、Psychonomic Bulletin & Review[c2]、University College London[c3 c4]、book (by author)[c5]、publishing company founded in the 1980s[c6]、Study 1 (authors unknown)[c7]、Study 2 (authors unknown)[c7]）
- 状态：c1 ✘(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #9
- 想查：未知｜c2 c3 c5 c7 A
- 查询：Psychonomic Bulletin Review article 2024 2025 references studies authors | UCL appointed lecturer 2024 2025 author book
- 返回：新 3 旧 7
- 处理：无
- 答案链：—（相连：Psychonomic Society[c1 c2]、University College London[c3 c4]、publishing company founded in the 1980s[c6]）
- 状态：c1 ✘(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Psychonomic Society article 2020 2021 2022 2023 2024 author lecturer UCL | book published Jessica Kingsley 2024 author UCL lecturer
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

