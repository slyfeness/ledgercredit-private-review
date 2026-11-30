# 527__rep1 · b

## #1
- 想查：未知｜c3 c4；未知｜c7
- 查询：Georgian era university founded graduate first book published 2010-2020 | university founded Georgian era early 1700s
- 返回：新 10 旧 0
  - E1@1 [18536] Georgian Court University 于 1908 年成立，不在乔治王时代。（关于 Georgian Court University；c3−；直接）
- 处理：E1@1 没理会；排除 University of Georgia（不是英国大学，未满足乔治亚时代英国大学的条件；依据 题外；理由不成立）；排除 University of Edinburgh（创立于1583年，早于乔治亚时代，不符合c3；依据 条件 c3；理由成立）；排除 Georgetown University（不是英国大学，未满足c3的地域要求；依据 条件 c3；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 无据断言：我将更具体地搜索出版年份在2010年至2020年之间的带插图的书籍，并寻找作者与插画家长期相识的关联。
- 机制：有进展、放过线索、无据断言。档位 有进展

## #2
- 想查：未知｜c3 c4 c9 A
- 查询：Georgian era universities founded 1714-1837 British | author illustrator knew each other long time first book published 2010-2020
- 返回：新 8 旧 2
  - E1@2 [21667] James Dean 与 Kimberly Dean 共享相同的姓氏 Dean。（关于 James Dean 和 Kimberly Dean；c1+；推断）
  - E2@2 [21667] Kimberly Dean 与 James Dean 自 2004 年起合作，至今已相识多年，属于长期认识。（关于 Kimberly Dean 和 James Dean；c9+；推断）
- 处理：E1@2 没理会；E2@2 没理会；排除 University of Edinburgh（Founded in 1583, not in the early 1700s；依据 条件 c7；理由成立）；排除 University of Glasgow（Founded in 1451, not in the early 1700s；依据 条件 c7；理由成立）；排除 King's College London（Founded in 1829, not in the early 1700s；依据 条件 c7；理由成立）；排除 University College London（Founded in 1826, not in the early 1700s；依据 条件 c7；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 无据断言：伦敦国王学院（1829 年）——在乔治王时代期间。；伦敦大学学院（1826 年）——在乔治王时代期间。
- 机制：有进展、放过线索、无据断言。档位 有进展

## #3
- 想查：未知｜c3 c5 c6 c7
- 查询：university founded early 1700s master's graphic design bachelor's literature | Georgian era university founded 1720s 1730s 1740s
- 返回：新 6 旧 4
- 处理：无
- 答案链：—（相连：Person 2 (author)[c3 c4]、Illustrator[c5 c6 c7 c8 c9]、First book[c4]、University of London[c3]、King's College London[c7 c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、改正。档位 无进展

## #4
- 想查：Person 2 (author)｜c3 c4 A；Illustrator｜A
- 查询：author illustrator first book published 2015 2016 2017 2018 2019 2020 | University of London founded 1826 1836 King's College London 1829
- 返回：新 6 旧 4
- 处理：无
- 答案链：—（相连：King's College London[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：—。档位 无进展

## #5
- 想查：Person 2 (author)｜A（限定：children's book；London 1826 1829）；Illustrator｜A（限定：children's book；London 1826 1829）
- 查询：author illustrator known each other since childhood age knew each other | children's book author illustrator graduated university London 1826 1829
- 返回：新 7 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、自加限定、放过正确线索。档位 跑偏

## #6
- 想查：Illustrator｜c5 c6 c7 A
- 查询：illustrator master's graphic design bachelor's literature university founded 1700s | author illustrator knew each other since childhood age they met
- 返回：新 3 旧 7
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：Person 2 (author)｜c9 A；Illustrator｜c9 A
- 查询：author illustrator worked together for many years since childhood age | first book published 2012 2013 2014 2015 2016 children's book illustrator
- 返回：新 3 旧 6
- 处理：排除 University of Edinburgh（Founded in 1583, not in the early 1700s as required for the illustrator's university；依据 条件 c7；理由成立）
- 答案链：—（相连：University of Edinburgh[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、改正。档位 无进展

## #8
- 想查：Illustrator｜c5 c6 c7 c8；Person 2 (author)｜c9 A
- 查询：illustrator master graphic design bachelor literature University of Edinburgh founded 1583 | author illustrator knew each other since 1980s 1990s childhood
- 返回：新 2 旧 8
  - E1@8 [18247] University of Edinburgh 成立于 1582 年，不在乔治王时代（1714-1830）内。（关于 University of Edinburgh；c3−；推断）
  - E2@8 [18247] University of Edinburgh 成立于 1582 年，未在早期 1700 年代（1700-1730）成立。（关于 University of Edinburgh；c7−；推断）
- 处理：E1@8 采纳；E2@8 采纳；排除 University of Edinburgh（Founded before the Georgian era, not satisfying condition c3；依据 条件 c3；理由成立）；排除 University of Glasgow（Founded before the Georgian era, not satisfying condition c3；依据 条件 c3；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：有进展。档位 有进展

## #9
- 想查：Person 2 (author)｜c3 c4；Illustrator｜c5 c6 c7 c8
- 查询：author illustrator first book published 2011 2012 2013 2014 university London | illustrator bachelor literature master graphic design university founded 1700s 1710s 1720s
- 返回：新 3 旧 7
- 处理：无
- 答案链：—（相连：King's College London[c3]、University College London[c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转、改正。档位 无进展

## #10
- 想查：Person 2 (author)｜A
- 查询：author illustrator worked together since childhood age they met first book published 2010-2020 | King's College London University College London founded 1826 1829 graduates author illustrator
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：原地打转。档位 无进展

