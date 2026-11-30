# 527__rep1 · b

## #1
- 想查：未知｜c2 c3 c4 c5 A
- 查询：Georgian era university founded graduate first book published 2010-2020 | university founded Georgian era early 1700s
- 返回：新 10 旧 0
  - E1@1 [38692] University of Georgia 成立于 1785 年，属于乔治亚时代的大学。（关于 University of Georgia；c2+；直接）
  - E2@1 [58802] University of Georgia 成立于 1785 年，属于乔治亚时代。（关于 University of Georgia；c2+；直接）
  - E3@1 [18536] Georgian Court University 于 1908 年创立，不属于乔治王时代（1714‑1830）创办的大学。（关于 Georgian Court University；c2−；推断）
- 处理：E1@1 不信；E2@1 不信；E3@1 没理会；排除 University of Georgia（Founded in 1785 in the United States, not a British university from the Georgian era；依据 题外；理由不成立）；排除 University of Edinburgh（Founded in 1583, which is before the Georgian era；依据 条件 c2；理由成立）；排除 Georgetown University（Founded in 1789, after the Georgian era began and not a British institution；依据 条件 c2；理由不成立）
- 答案链：—（相连：British universities founded 1714‑1837[c2]、books published 2010‑2020[c3]、illustrator with a master's in graphic design and a bachelor's in literature from a university founded in the early 1700s[c4]、long‑term acquaintance between author and illustrator[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：未知｜c2 c3 c4 c5 A
- 查询：Georgian era universities founded 1714-1837 British | author illustrator knew each other long time first book published 2010-2020
- 返回：新 8 旧 2
  - E1@2 [21667] Kimberly Dean 与插画家 James Dean 自 2004 年起合作，表明他们已相识很久。（关于 Kimberly Dean；c5+；推断）
  - E2@2 [50605] David Shannon 的第一本书是在他五岁时写的，远早于 2010‑2020 年之间。（关于 David Shannon；c3−；直接）
  - E3@2 [50605] 《How Many Spots Does a Leopard Have?》于 1992 年出版，未在 2010‑2020 年之间。（关于 David Shannon；c3−；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；排除 University of Edinburgh（Founded in 1583, which is before the early 1700s required for the illustrator's bachelor's degree university.；依据 条件 c4；理由成立）；排除 University of Glasgow（Founded in 1451, which is before the early 1700s required for the illustrator's bachelor's degree university.；依据 条件 c4；理由成立）；排除 King's College London（Founded in 1829, which is Georgian era but not early 1700s, so it does not satisfy the illustrator's university condition.；依据 条件 c4；理由成立）；排除 University College London（Founded in 1826, which is Georgian era but not early 1700s, so it does not satisfy the illustrator's university condition.；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：University College London成立于1826年——在乔治亚时代。
- 机制：有进展、放过线索、无据断言。档位 有进展

## #3
- 想查：未知｜c2 c4
- 查询：university founded early 1700s master's graphic design bachelor's literature | Georgian era university founded 1720s 1730s 1740s
- 返回：新 6 旧 4
  - E1@3 [735] University of Pennsylvania 的创立年份为 1740，属于乔治亚时代（1714‑1830）范围。（关于 University of Pennsylvania；c2+；直接）
  - E2@3 [735] University of Pennsylvania 的创立年份为 1740，属于 1700 年代早期。（关于 University of Pennsylvania；c4+；直接）
  - E3@3 [45551] Western New England University 于 1919 年成立，不在乔治亚时代（约 1714‑1830）（关于 Western New England University；c2−；直接）
  - E4@3 [45551] Western New England University 于 1919 年成立，不在 1700 年代早期（约 1700‑1720）（关于 Western New England University；c4−；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 没理会
- 答案链：—（相连：King's College London[c2]、author‑illustrator pair with first book published 2015‑2020[c3 c5]、illustrator with a master's in graphic design and a bachelor's in literature from a university founded in the early 1700s[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索、改正。档位 无进展

## #4
- 想查：author‑illustrator pair with first book published 2015‑2020｜c2 c3 A
- 查询：author illustrator first book published 2015 2016 2017 2018 2019 2020 | University of London founded 1826 1836 King's College London 1829
- 返回：新 6 旧 4
  - E1@4 [64634] King's College London 于 1829 年获得皇家宪章，创立于乔治四世时期，满足‘创立于乔治时代’的条件。（关于 King's College London；c2+；直接）
  - E2@4 [89673] University of London 成立于 1836 年。（关于 University of London；c2−；直接）
- 处理：E1@4 采纳；E2@4 没理会
- 答案链：—（相连：King's College London[c2]）
- 状态：c1 ○ c2 ✔(E1@4) c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展

## #5
- 想查：未知｜c5 A
- 查询：author illustrator known each other since childhood age knew each other | children's book author illustrator graduated university London 1826 1829
- 返回：新 7 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过正确线索。档位 无进展

## #6
- 想查：未知｜A
- 查询：illustrator master's graphic design bachelor's literature university founded 1700s | author illustrator knew each other since childhood age they met
- 返回：新 3 旧 7
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜A
- 查询：author illustrator worked together for many years since childhood age | first book published 2012 2013 2014 2015 2016 children's book illustrator
- 返回：新 3 旧 6
- 处理：排除 University of Edinburgh（Founded in 1583, which does not match the requirement of being founded in the early 1700s for the illustrator's degrees.；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #8
- 想查：未知｜c4 A
- 查询：illustrator master graphic design bachelor literature University of Edinburgh founded 1583 | author illustrator knew each other since 1980s 1990s childhood
- 返回：新 2 旧 8
- 处理：E2@4 现在采纳；排除 University of Edinburgh（Founded before the Georgian era, so it does not satisfy condition c2.；依据 条件 c2；理由成立）；排除 University of Glasgow（Founded before the Georgian era, so it does not satisfy condition c2.；依据 条件 c2；理由成立）
- 答案链：—（相连：King's College London[c2]、University College London[c2]、University of London[c2]）
- 状态：c1 ○ c2 ✘(E2@4) c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、改正。档位 有进展

## #9
- 想查：未知｜c2 c3 c4 c5 A
- 查询：author illustrator first book published 2011 2012 2013 2014 university London | illustrator bachelor literature master graphic design university founded 1700s 1710s 1720s
- 返回：新 3 旧 7
- 处理：无
- 答案链：—（相连：King's College London[c2]、University College London[c2]）
- 状态：c1 ○ c2 ✔(E1@4) c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜A
- 查询：author illustrator worked together since childhood age they met first book published 2010-2020 | King's College London University College London founded 1826 1829 graduates author illustrator
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

