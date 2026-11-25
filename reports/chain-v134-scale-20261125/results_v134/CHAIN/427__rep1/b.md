# 427__rep1 · b

## #1
- 想查：未知｜c1 c5
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
- 返回：新 5 旧 0
  - E1@1 [51370] Beatrice Foods Company 成立于 1894 年，不在 1850–1880 之间。（关于 Beatrice Foods Company；c1−；直接）
  - E2@1 [51370] Beatrice Foods Company 于 1990 年被 ConAgra Foods 收购，符合 1970–1995 之间的收购条件。（关于 Beatrice Foods Company；c5+；直接）
  - E3@1 [12258] Ginn & Company 于 1985‑86 年被 Simon & Schuster 收购。（关于 Ginn & Company；c5+；直接）
  - E4@1 [89672] Northrop Aircraft Incorporated 成立于 1939 年，不在 1850–1880 区间。（关于 Northrop Aircraft Incorporated；c1−；直接）
  - E5@1 [89672] Westinghouse Electric Corporation 于 1996 年被收购，不在 1970–1995 区间。（关于 Westinghouse Electric Corporation；c5−；直接）
  - E6@1 [89672] Logicon Corporation 于 1997 年被收购，不在 1970–1995 区间。（关于 Logicon Corporation；c5−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
- 返回：新 3 旧 2
  - E1@2 [48095] Heinz Company 于 1869 年成立，符合成立时间在 1850 年至 1880 年之间的条件。（关于 H.J. Heinz Company；c1+；直接）
  - E2@2 [97175] Texas Industries 成立于 1951 年，不在 1850–1880 之间。（关于 Texas Industries；c1−；直接）
- 处理：E1@2 采纳；E2@2 没理会；排除 Henry John Heinz（Died at age 75, which is outside the required 55‑70 range for condition c2；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：亨利·约翰·海因茨于1844年出生，1919年去世。
- 机制：有进展、无据断言。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：成立于1851年至1879年之间。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c4 A
- 查询：company 2 production sites 13000 8000 square meters December 2022
- 返回：新 5 旧 0
  - E1@4 [80005] CavCо Industries 收购的 184,000 平方英尺制造设施约为 17,100 平方米，满足面积超过 13,000 平方米的条件。（关于 Cavco Industries, Inc.；c4+；推断）
- 处理：E1@4 没理会；排除 The Hershey Company（Founder Milton Hershey died at age 88, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c2 A
- 查询：company founder died age 56 69 years descendants continued business
- 返回：新 3 旧 2
  - E1@5 [3407] IKEA创始人Ingvar Kamprad去世时年龄为91岁。（关于 Ingvar Kamprad；c2−；直接）
- 处理：E1@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1851年至1879年之间。
- 机制：原地打转、无据断言。档位 无进展

## #6
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
- 返回：新 3 旧 2
  - E1@6 [73391] Caslon and Co 成立于 1716 年，不在 1850–1880 之间。（关于 Caslon and Co；c1−；直接）
- 处理：E1@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #7
- 想查：未知｜c3
- 查询：product named after nickname 1870 1895 company
- 返回：新 5 旧 0
- 处理：排除 Dr Pepper company（Founded in 1885, which is outside the required 1850‑1880 range.；依据 条件 c1；理由成立）；排除 Pepper and Morrison's Old Corner Drug Store（Not a company full name and does not satisfy the given criteria.；依据 条件 c1 c2 c3 c4 c5；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #8
- 想查：未知｜c1 c5 A
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
- 返回：新 4 旧 1
  - E1@8 [13872] 《The Coca-Cola Company》成立于 1892 年，不在 1850–1880 年之间。（关于 The Coca-Cola Company；c1−；直接）
- 处理：E1@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company 2 production sites 13000 8000 acquisition 1985
- 返回：新 3 旧 2
  - E1@9 [48245] 在 1867 年，创始人 Stephen Wilcox 开始生产水管锅炉，这表明公司成立于 1867 年，符合 1850–1880 年之间的条件。（关于 BWX Technologies；c1+；直接）
- 处理：E1@9 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：创始人于1919年去世。
- 机制：有进展、无据断言。档位 有进展

## #10
- 想查：The H. J. Heinz Company｜c1 c2 A
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
- 返回：新 4 旧 1
  - E1@10 [30489] 《Guide to the Collection of the H.J. Heinz Company (Pittsburgh, Pa.), 1867-1996》一文中指出，The H.J. Heinz Company 成立于 1869 年，符合 1850 年至 1880 年之间的要求。（关于 The H. J. Heinz Company；c1+；直接）
  - E2@10 [30489] 文中给出 Henry John Heinz 的生卒年份为 1844‑1919，计算得其去世时约 75 岁，不在 55 岁至 70 岁之间，故不满足创始人去世年龄的条件。（关于 Henry John Heinz；c2−；推断）
  - E3@10 [30788] Heinz 和合伙人在 1869 年创立了 Anchor Pickle and Vinegar Works，符合 1850–1880 年之间的成立时间要求。（关于 The H. J. Heinz Company；c1+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 没理会；排除 Henry John Heinz（He died at age 75, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、重复核实、放过线索。档位 有进展

## #11
- 想查：未知｜c1 c2 A
- 查询：company founded 1865 1875 founder died 56 69 age
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：Cargill, Incorporated｜c1 c2
- 查询：Cargill company founded 1865 founder died age descendants
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #13
- 想查：未知｜c4
- 查询：company 2 production sites 13000 8000 square meters 2022 December
- 返回：新 2 旧 3
- 处理：E3@1 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、改正。档位 有进展

## #14
- 想查：未知｜c2 c5
- 查询：company acquired 1985 conglomerate founder died age 58
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #15
- 想查：未知｜c4 c5 A
- 查询：company 2 production sites 13000 8000 area acquisition 1980s
- 返回：新 0 旧 5
- 处理：E3@10 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、改正。档位 无进展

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
- 想查：未知｜c1 c2 c5 A
- 查询：company founded 1869 1876 acquired conglomerate 1980s founder died 58 68
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

