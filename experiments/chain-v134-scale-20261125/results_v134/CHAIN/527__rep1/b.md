# 527__rep1 · b

## #1
- 想查：未知｜A
- 查询：Georgian era university founded graduate first book published 2010-2020 | university founded Georgian era early 1700s
- 返回：新 10 旧 0
- 处理：排除 University of Georgia（Founded in 1785 in the United States, not a British university founded during the Georgian era；依据 题外；理由不成立）；排除 University of Edinburgh（Founded in 1583, predates the Georgian era；依据 条件 c2；理由成立）；排除 Georgetown University（Founded in 1789, after the start of the Georgian era and not a British institution；依据 条件 c2；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c2 c3 c5 A
- 查询：Georgian era universities founded 1714-1837 British | author illustrator knew each other long time first book published 2010-2020
- 返回：新 8 旧 2
  - E1@2 [21667] Kimberly Dean 与插画家 James Dean 自 2004 年起合作，表明两人已相识很长时间。（关于 Kimberly Dean；c5+；推断）
- 处理：E1@2 没理会；排除 University of Edinburgh（Founded in 1583, which is before the early 1700s required by condition c4.；依据 条件 c4；理由成立）；排除 University of Glasgow（Founded in 1451, which is before the early 1700s required by condition c4.；依据 条件 c4；理由成立）；排除 King's College London（Founded in 1829, which is not in the early 1700s required by condition c4.；依据 条件 c4；理由成立）；排除 University College London（Founded in 1826, which is not in the early 1700s required by condition c4.；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：伦敦国王学院成立于 1829 年，属于乔治亚时代；伦敦大学学院成立于 1826 年，属于乔治亚时代
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #3
- 想查：Georgian era universities founded 1714‑1837 British｜c2；Illustrator's university founded in the early 1700s｜c4
- 查询：university founded early 1700s master's graphic design bachelor's literature | Georgian era university founded 1720s 1730s 1740s
- 返回：新 6 旧 4
  - E1@3 [735] Penn 的创立年份为 1740 年，落在乔治亚时代（1714‑1837）范围内。（关于 University of Pennsylvania；c2+；直接）
  - E2@3 [735] Penn 的创立年份为 1740 年，已超出“早期 1700 年代”（约 1700‑1730）范围。（关于 University of Pennsylvania；c4−；直接）
  - E3@3 [45551] Western New England University 于 1919 年成立，不在 1714‑1837 年的乔治亚时代范围内。（关于 Western New England University；c2−；推断）
  - E4@3 [45551] Western New England University 于 1919 年成立，不在 1700 年代早期成立的范围内。（关于 Western New England University；c4−；推断）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #4
- 想查：未知｜c2 c3 c4 A
- 查询：author illustrator first book published 2015 2016 2017 2018 2019 2020 | University of London founded 1826 1836 King's College London 1829
- 返回：新 6 旧 4
  - E1@4 [64634] King's College London 成立于 1829 年，属于乔治时代创办的大学。（关于 King's College London；c2+；直接）
  - E2@4 [89673] University of London 成立于 1836 年，不在乔治王朝时期。（关于 University of London；c2−；直接）
  - E3@4 [37261] University College London 成立于 1826 年，属于乔治亚时代创办的大学。（关于 University College London；c2+；直接）
- 处理：E1@4 采纳；E2@4 没理会；E3@4 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展

## #5
- 想查：未知｜A
- 查询：author illustrator known each other since childhood age knew each other | children's book author illustrator graduated university London 1826 1829
- 返回：新 7 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过正确线索。档位 无进展

## #6
- 想查：未知｜c4 A
- 查询：illustrator master's graphic design bachelor's literature university founded 1700s | author illustrator knew each other since childhood age they met
- 返回：新 3 旧 7
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c3 c5 A（限定：2012 2013 2014 2015 2016）
- 查询：author illustrator worked together for many years since childhood age | first book published 2012 2013 2014 2015 2016 children's book illustrator
- 返回：新 3 旧 6
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c4 A
- 查询：illustrator master graphic design bachelor literature University of Edinburgh founded 1583 | author illustrator knew each other since 1980s 1990s childhood
- 返回：新 2 旧 8
- 处理：排除 University of Edinburgh（Founded in 1583, which is before the Georgian era, so it does not satisfy condition c2.；依据 条件 c2；理由成立）；排除 University of Glasgow（Founded in 1451, also before the Georgian era, thus it fails condition c2.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c2 c3 c4 c5 A
- 查询：author illustrator first book published 2011 2012 2013 2014 university London | illustrator bachelor literature master graphic design university founded 1700s 1710s 1720s
- 返回：新 3 旧 7
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜c2 c3 c4 c5 A
- 查询：author illustrator worked together since childhood age they met first book published 2010-2020 | King's College London University College London founded 1826 1829 graduates author illustrator
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

