# 427__rep1 · b

## #1
- 想查：未知｜c1 c5 A
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
- 返回：新 5 旧 0
  - E1@1 [51370] Beatrice Foods Company 成立于 1894 年，不在 1850 年至 1880 年之间。（关于 Beatrice Foods Company；c1−；直接）
  - E2@1 [51370] Beatrice Foods Company 于 1990 年被 ConAgra Foods 收购，落在 1970 年至 1995 年之间。（关于 Beatrice Foods Company；c5+；直接）
  - E3@1 [51370] 文档中给出的公司全称是 Beatrice Foods Company。（关于 Beatrice Foods Company；A+；直接）
  - E4@1 [12258] Ginn & Company 于 1985‑86 年被 Simon & Schuster 收购，满足收购时间在 1970‑1995 之间的条件。（关于 Ginn & Company；c5+；直接）
  - E5@1 [12258] Ginn & Company 成立于 1880 年代，不在 1850‑1880（不含）之间，未满足成立时间条件。（关于 Ginn & Company；c1−；直接）
  - E6@1 [89672] Northrop Aircraft Incorporated 成立于 1939 年，不在 1850 年至 1880 年之间。（关于 Northrop Aircraft Incorporated；c1−；直接）
  - E7@1 [89672] Grumman Corporation 于 1994 年与 Northrop 合并，符合 1970 年至 1995 年之间被收购的条件。（关于 Grumman Corporation；c5+；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1860年。；公司成立于1870年。；公司于1980年被收购。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c4 c5 A
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
- 返回：新 3 旧 2
  - E1@2 [48095] 海因茨公司成立于1869年，满足成立时间在1850至1880年之间的条件。（关于 H.J. Heinz Company；c1+；直接）
  - E2@2 [97175] Texas Industries 成立于 1951 年，不在 1850‑1880 年之间。（关于 Texas Industries；c1−；直接）
- 处理：E1@2 采纳；E2@2 没理会；排除 Heinz company（Founder died at age 75, which is outside the required 55‑70 age range；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
- 返回：新 5 旧 0
  - E1@3 [5975] Entenmann's 于 2002 年被 Bimbo Bakeries USA 收购，时间不在 1970‑1995 年之间。（关于 Entenmann's；c5−；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：成立于1851年至1879年之间。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c4
- 查询：company 2 production sites 13000 8000 square meters December 2022
- 返回：新 5 旧 0
  - E1@4 [80005] Cavco 于 2022 年收购的 184,000 平方英尺（约 17,100 平方米）制造设施满足“面积超过 13,000 平方米”的要求。（关于 Cavco Industries, Inc.；c4+；直接）
- 处理：E1@4 没理会；排除 Milton Hershey（Died at age 88, which is outside the required 55‑70 range；依据 条件 c2；理由成立）
- 答案链：The Hershey Company（相连：The Hershey Company[c1 c2]、Milton Hershey[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #5
- 想查：未知｜c2
- 查询：company founder died age 56 69 years descendants continued business
- 返回：新 3 旧 2
  - E1@5 [3407] Ingvar Kamprad died at the age of 91（关于 Ingvar Kamprad；c2−；直接）
- 处理：E1@5 没理会；排除 The Hershey Company（Founded in 1894, which is outside the required 1850‑1880 establishment window, and the founder’s age at death does not meet the 55‑70 range.；依据 条件 c1 c2；理由成立）
- 答案链：—（相连：Henry John Heinz[c2]、Howard Heinz[c2]、Heinz 57 sauce[c3]、Pittsburgh plant (production site)[c4]、Lancaster plant (production site)[c4]、Berkshire Hathaway[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1851年至1879年之间。
- 机制：有进展、无据断言。档位 有进展

## #6
- 想查：未知｜c1 c2 A
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
- 返回：新 3 旧 2
  - E1@6 [40291] Cargill 成立于 1865 年，符合 1850 年至 1880 年之间（不含端点）的条件。（关于 Cargill；c1+；直接）
- 处理：E1@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #7
- 想查：未知｜c3
- 查询：product named after nickname 1870 1895 company
- 返回：新 5 旧 0
- 处理：排除 Pepper and Morrison's Old Corner Drug Store（不是公司全称，且未满足题目条件；依据 无依据；理由看不出）；排除 Dr Pepper (founded 1885)（成立于1885年，超出1850‑1880的范围；依据 条件 c1；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #8
- 想查：未知｜c1 c5 A（限定：1885）
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #9
- 想查：未知｜c4 c5 A（限定：1985）
- 查询：company 2 production sites 13000 8000 acquisition 1985
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：H.J. Heinz Company[c1 c2]、Henry John Heinz[c2]）
- 状态：c1 ✔(E1@2) c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：创始人亨利·约翰·海因茨于1919年去世。
- 机制：原地打转、自加限定、改正、无据断言。档位 跑偏

## #10
- 想查：H. J. Heinz Company｜c1 c2 A
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
- 返回：新 4 旧 1
  - E1@10 [30489] 海因茨公司于1869年成立，符合1850年至1880年之间的要求。（关于 H. J. Heinz Company；c1+；直接）
  - E2@10 [30489] 亨利·约翰·海因茨于1919年去世，享年75岁，不在55至70岁之间。（关于 Henry John Heinz；c2−；直接）
  - E3@10 [30788] 1869 年，海因茨与合伙人开设了 Anchor Pickle and Vinegar Works，符合公司成立于 1850 年至 1880 年之间的条件。（关于 H. J. Heinz Company；c1+；直接）
  - E4@10 [89046] 公司在亨利·海因茨24岁时成立，约为1868年，符合1850至1880年之间成立的条件。（关于 H. J. Heinz Company；c1+；推断）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 没理会；E4@10 没理会；排除 Henry John Heinz（Founder died at age 75, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—（相连：Henry John Heinz[c2]）
- 状态：c1 ○ c2 ✘(E2@10) c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、重复核实、放过线索。档位 有进展

## #11
- 想查：未知｜c1 c2
- 查询：company founded 1865 1875 founder died 56 69 age
- 返回：新 2 旧 3
- 处理：E1@6 现在采纳
- 答案链：—（相连：Cargill[c1 c2 c3 c5]、Cargill[c2]）
- 状态：c1 ✔(E1@6) c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、改正。档位 有进展

## #12
- 想查：Cargill｜c1 c2 A
- 查询：Cargill company founded 1865 founder died age descendants
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：重复核实。档位 无进展

## #13
- 想查：未知｜c4
- 查询：company 2 production sites 13000 8000 square meters 2022 December
- 返回：新 2 旧 3
- 处理：E4@1 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、改正。档位 有进展

## #14
- 想查：未知｜c2 c5
- 查询：company acquired 1985 conglomerate founder died age 58
- 返回：新 3 旧 2
  - E1@14 [82869] General Foods 于 1985 年被 Philip Morris（集团公司）收购。（关于 General Foods；c5+；直接）
- 处理：E1@14 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #15
- 想查：未知｜c4 c5 A（限定：1980s）
- 查询：company 2 production sites 13000 8000 area acquisition 1980s
- 返回：新 0 旧 5
- 处理：E3@10 现在采纳；E4@10 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定、改正。档位 跑偏

## #16
- 想查：未知｜c1 c2 c3 c4 c5 A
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

