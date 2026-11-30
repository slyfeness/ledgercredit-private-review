# 527__rep1 · b

## #1
- 想查：未知｜c2 c3 c4 c5 A
- 查询：Georgian era university founded graduate first book published 2010-2020 | university founded Georgian era early 1700s
- 返回：新 10 旧 0
  - E1@1 [58802] University of Georgia 成立于 1785 年，属于乔治王朝时期。（关于 University of Georgia；c2+；直接）
- 处理：E1@1 不信；排除 University of Georgia（Founded in 1785 but located in the U.S., not a British university from the Georgian era.；依据 题外；理由不成立）；排除 University of Edinburgh（Founded in 1583, which is before the Georgian era (1714‑1837).；依据 条件 c2；理由成立）；排除 Georgetown University（Founded in 1789 but is an American institution, not a British university of the Georgian era.；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜A
- 查询：Georgian era universities founded 1714-1837 British | author illustrator knew each other long time first book published 2010-2020
- 返回：新 8 旧 2
  - E1@2 [85782] 文中把爱丁堡列为古老大学，古老大学均创立于1600年前，故不符合乔治亚时期创立的条件。（关于 University of Edinburgh；c2−；推断）
  - E2@2 [21667] Kimberly Dean 于 2004 年开始与 James Dean 合作（关于 Kimberly Dean；c5+；推断）
- 处理：E1@2 采纳；E2@2 没理会；排除 University of Edinburgh（Founded before 1700, so it does not satisfy the early‑1700s requirement for the illustrator’s university.；依据 条件 c4；理由成立）；排除 University of Glasgow（Founded before 1700, so it does not satisfy the early‑1700s requirement for the illustrator’s university.；依据 条件 c4；理由成立）；排除 King's College London（Founded in 1829, which is Georgian era but not early‑1700s, thus it does not meet the illustrator’s university condition.；依据 条件 c4；理由成立）；排除 University College London（Founded in 1826, which is Georgian era but not early‑1700s, thus it does not meet the illustrator’s university condition.；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：伦敦国王学院成立于1829年，属于乔治王朝时期。；伦敦大学学院成立于1826年，属于乔治王朝时期。
- 机制：有进展、无据断言。档位 有进展

## #3
- 想查：未知｜c2 c4
- 查询：university founded early 1700s master's graphic design bachelor's literature | Georgian era university founded 1720s 1730s 1740s
- 返回：新 6 旧 4
  - E1@3 [735] Penn dates its founding to 1740，符合乔治王朝时期（1714‑1830）建立的大学。（关于 University of Pennsylvania；c2+；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #4
- 想查：未知｜c2 c3 c4 c5 A
- 查询：author illustrator first book published 2015 2016 2017 2018 2019 2020 | University of London founded 1826 1836 King's College London 1829
- 返回：新 6 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：未知｜c2 c3 c4 c5 A（限定：1826 1829）
- 查询：author illustrator known each other since childhood age knew each other | children's book author illustrator graduated university London 1826 1829
- 返回：新 7 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、放过正确线索。档位 跑偏

## #6
- 想查：未知｜A
- 查询：illustrator master's graphic design bachelor's literature university founded 1700s | author illustrator knew each other since childhood age they met
- 返回：新 3 旧 7
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c3 c4 c5 A（限定：children's book）
- 查询：author illustrator worked together for many years since childhood age | first book published 2012 2013 2014 2015 2016 children's book illustrator
- 返回：新 3 旧 6
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #8
- 想查：未知｜c4 c5 A
- 查询：illustrator master graphic design bachelor literature University of Edinburgh founded 1583 | author illustrator knew each other since 1980s 1990s childhood
- 返回：新 2 旧 8
- 处理：排除 University of Edinburgh（Founded before the Georgian era, so it does not satisfy condition c2.；依据 条件 c2；理由成立）；排除 University of Glasgow（Founded before the Georgian era, so it does not satisfy condition c2.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c2 c3 c4 c5
- 查询：author illustrator first book published 2011 2012 2013 2014 university London | illustrator bachelor literature master graphic design university founded 1700s 1710s 1720s
- 返回：新 3 旧 7
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜A
- 查询：author illustrator worked together since childhood age they met first book published 2010-2020 | King's College London University College London founded 1826 1829 graduates author illustrator
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

