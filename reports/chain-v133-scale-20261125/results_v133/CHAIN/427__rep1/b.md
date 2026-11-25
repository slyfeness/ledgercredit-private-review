# 427__rep1 · b

## #1
- 想查：未知｜c1 c5 A
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
- 返回：新 5 旧 0
  - E1@1 [51370] By 1990, the remaining operations were ultimately acquired by ConAgra Foods.（关于 Beatrice Foods Company；c5+；直接）
  - E2@1 [12258] Ginn & Company 于 1985-86 年被 Simon & Schuster 收购。（关于 Ginn & Company；c5+；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c4 c5 A
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
- 返回：新 3 旧 2
  - E1@2 [48095] Heinz Company was founded in 1869 by Henry John Heinz (1844-1919)。（关于 H.J. Heinz Company；c1+；直接）
  - E2@2 [94712] Carl Zeiss 于 1846 年在耶拿成立，不在 1850‑1880（不含）之间。（关于 Carl Zeiss；c1−；直接）
- 处理：E1@2 采纳；E2@2 没理会；排除 Heinz company（founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：亨利·约翰·海因茨出生于1844年，逝世于1919年。
- 机制：有进展、无据断言。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
- 返回：新 5 旧 0
  - E1@3 [5975] Entenmann's于2002年被Bimbo Bakeries USA收购。（关于 Entenmann's；c5−；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1851年至1879年之间。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c4 A
- 查询：company 2 production sites 13000 8000 square meters December 2022
- 返回：新 5 旧 0
- 处理：排除 The Hershey Company（Founder Milton Hershey died at age 88, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：未知｜c2 A
- 查询：company founder died age 56 69 years descendants continued business
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：成立时间在1851年至1879年之间。
- 机制：原地打转、无据断言。档位 无进展

## #6
- 想查：未知｜c1 c2 A
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
- 返回：新 3 旧 2
  - E1@6 [73391] Caslon and Co 成立于 1716 年。（关于 Caslon and Co；c1−；直接）
- 处理：E1@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c3 A
- 查询：product named after nickname 1870 1895 company
- 返回：新 5 旧 0
- 处理：排除 Dr Pepper company（Founded in 1885, which is outside the required 1850‑1880 establishment window.；依据 条件 c1；理由成立）；排除 Morrison's Old Corner Drug Store（Not a company full name and does not match any of the required criteria.；依据 条件 c1 c2 c3 c4 c5；理由看不出）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #8
- 想查：未知｜c1 c5 A
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c4 c5 A（限定：1985）
- 查询：company 2 production sites 13000 8000 acquisition 1985
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #10
- 想查：未知｜c1 c2 A
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
- 返回：新 4 旧 1
  - E1@10 [30489] Heinz Company was founded in 1869 by Henry John Heinz.（关于 Heinz Company；c1+；直接）
  - E2@10 [30788] Heinz公司于1869年成立（关于 Heinz公司；c1+；直接）
- 处理：E1@10 采纳；E2@10 采纳；排除 Heinz Company（Founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展

## #11
- 想查：未知｜c1 c2 A
- 查询：company founded 1865 1875 founder died 56 69 age
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：未知｜c1 c2
- 查询：Cargill company founded 1865 founder died age descendants
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：未知｜c4
- 查询：company 2 production sites 13000 8000 square meters 2022 December
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #14
- 想查：未知｜c2 c5 A
- 查询：company acquired 1985 conglomerate founder died age 58
- 返回：新 3 旧 2
  - E1@14 [82869] General Foods 于 1985 年被 Philip Morris 收购（关于 General Foods；c5+；推断）
- 处理：E1@14 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #15
- 想查：未知｜c4 c5 A
- 查询：company 2 production sites 13000 8000 area acquisition 1980s
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #16
- 想查：未知｜c1 c2 c3 A
- 查询：company founded 1869 1876 founder died 55 69 descendants product nickname
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #17
- 想查：未知｜c4 c5 A（限定：1980s）
- 查询：company 2 production sites 13000 8000 December 2022 acquired 1980s
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #18
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1869 1876 acquired conglomerate 1980s founder died 58 68
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

