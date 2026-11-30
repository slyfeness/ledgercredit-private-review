# 427__rep1 · a

## #1
- 想查：未知｜c1 c5 A
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
- 返回：新 5 旧 0
  - E1@1 [51370] Beatrice Foods Company 成立于 1894 年，不在 1850‑1880 之间。（关于 Beatrice Foods Company；c1−；直接）
  - E2@1 [51370] Beatrice Foods Company 于 1990 年被 Conagra Foods 收购，符合 1970‑1995 之间的收购条件。（关于 Beatrice Foods Company；c5+；直接）
  - E3@1 [51370] 该公司的全称是 Beatrice Foods Company。（关于 Beatrice Foods Company；A+；直接）
  - E4@1 [12258] Ginn & Company 于 1985‑86 年被收购，落在 1970‑1995 年之间。（关于 Ginn & Company；c5+；推断）
  - E5@1 [89672] Northrop Aircraft Incorporated 成立于 1939 年，不在 1850‑1880 年之间。（关于 Northrop Aircraft Incorporated；c1−；直接）
  - E6@1 [89672] Grumman Corporation 于 1994 年与 Northrop 合并，属于 1970‑1995 年间被收购。（关于 Grumman Corporation；c5+；直接）
  - E7@1 [89672] Westinghouse Electric Corporation 于 1996 年被收购，超出 1970‑1995 年的范围。（关于 Westinghouse Electric Corporation；c5−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1860年。；公司成立于1870年。；公司于1980年被收购。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c4 c5 A（限定：1980）
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
- 返回：新 3 旧 2
  - E1@2 [48095] 亨氏公司成立于1869年，符合成立时间在1850年至1880年之间的条件。（关于 H.J. Heinz Company；c1+；直接）
  - E2@2 [94712] Carl Zeiss was founded in Jena in 1846, which is before 1850, thus does not satisfy the establishment condition.（关于 Carl Zeiss；c1−；直接）
  - E3@2 [97175] Texas Industries 成立于 1951 年，不在 1850 年至 1880 年之间。（关于 Texas Industries；c1−；直接）
- 处理：E1@2 采纳；E2@2 没理会；E3@2 没理会；排除 Heinz Company（Founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—（相连：H.J. Heinz Company[c1]）
- 状态：c1 ✔(E1@2) c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：亨利·约翰·亨氏出生于1844年，逝世于1919年。
- 机制：有进展、自加限定、无据断言。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
- 返回：新 5 旧 0
  - E1@3 [68660] Bloch & Guggenheimer于1889年成立，不在1850至1880年之间。（关于 Bloch & Guggenheimer；c1−；直接）
  - E2@3 [5975] Entenmann's 于 2002 年被 Bimbo Bakeries USA 收购，不在 1970 至 1995 年之间。（关于 Entenmann's；c5−；直接）
- 处理：E1@3 没理会；E2@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：成立于1851年至1879年之间。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c4 A
- 查询：company 2 production sites 13000 8000 square meters December 2022
- 返回：新 5 旧 0
  - E1@4 [63478] Guerlain的La Ruche设施面积为21,000平方米，仅说明了一个生产场地的面积，未提及第二个面积超过8,000平方米的场地。（关于 Guerlain；c4−；直接）
  - E2@4 [80005] Cavco Industries 于 2022 年收购的北卡罗来纳州 Hamlet 设施面积约 184,000 平方英尺，约 17,094 平方米，超过 13,000 平方米。（关于 Cavco Industries, Inc.；c4+；直接）
- 处理：E1@4 没理会；E2@4 没理会；排除 The Hershey Company（Founder Milton Hershey died at age 88, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索。档位 有进展（两遍不一致，低置信）

## #5
- 想查：未知｜c2
- 查询：company founder died age 56 69 years descendants continued business
- 返回：新 3 旧 2
  - E1@5 [3407] IKEA 创始人 Ingvar Kamprad 去世时年龄为 91 岁，不在 55 到 70 岁之间。（关于 IKEA；c2−；直接）
- 处理：E1@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1851年至1879年之间。
- 机制：原地打转、无据断言。档位 无进展（两遍不一致，低置信）

## #6
- 想查：未知｜c1 c2
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
- 返回：新 3 旧 2
  - E1@6 [40291] Cargill 成立于 1865 年，满足条件 c1。（关于 Cargill；c1+；推断）
  - E2@6 [40291] Berwind Group 成立于 1874 年，满足条件 c1。（关于 Berwind Group；c1+；推断）
  - E3@6 [40291] Gilbane 成立于 1873 年，满足条件 c1。（关于 Gilbane；c1+；推断）
- 处理：E1@6 没理会；E2@6 没理会；E3@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #7
- 想查：未知｜c3
- 查询：product named after nickname 1870 1895 company
- 返回：新 5 旧 0
- 处理：排除 Dr Pepper（Founded in 1885, which is outside the required 1850‑1880 establishment window；依据 条件 c1；理由成立）
- 答案链：Morrison's Old Corner Drug Store（相连：Morrison's Old Corner Drug Store[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #8
- 想查：未知｜c1 c5 A
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
- 返回：新 4 旧 1
  - E1@8 [55859] 文中指出 Tip Corporation 于 1964 年被 PepsiCo 收购，未在 1970‑1995 年之间。（关于 Tip Corporation；c5−；直接）
  - E2@8 [48158] Pepsi-Cola 公司于 1902 年开始发展，成立时间不在 1850‑1880 年之间。（关于 Pepsi-Cola 公司；c1−；推断）
  - E3@8 [13872] 可口可乐公司成立于 1892 年，不在 1850 年至 1880 年之间。（关于 The Coca-Cola Company；c1−；直接）
- 处理：E1@8 没理会；E2@8 没理会；E3@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #9
- 想查：未知｜c4 c5 A
- 查询：company 2 production sites 13000 8000 acquisition 1985
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：Henry John Heinz[c1 c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #10
- 想查：H.J. Heinz Company｜c1 c2 A
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
- 返回：新 4 旧 1
  - E1@10 [72696] 亨利·约翰·亨氏于1844年10月11日出生，1919年5月14日去世，享年约74岁，不符合创始人去世年龄在55至70岁之间的条件。（关于 Henry John Heinz；c2−；推断）
  - E2@10 [30489] 该公司于 1869 年成立，符合 1850 年至 1880 年之间的要求。（关于 H.J. Heinz Company；c1+；直接）
  - E3@10 [30489] 创始人亨利·约翰·海因茨 (1844‑1919) 去世时约 75 岁，超出 55‑70 岁的范围，且文中未提及有两位后代继续经营公司。（关于 H.J. Heinz Company；c2−；推断）
  - E4@10 [30788] 文中指出 1869 年 Heinz 与合伙人开设了 Anchor Pickle and Vinegar Works，成立年份在 1850 与 1880 之间，满足条件 c1。（关于 H.J. Heinz Company；c1+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；E4@10 采纳；排除 H. J. Heinz Company（Founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range.；依据 条件 c2；理由成立）
- 答案链：—（相连：Henry John Heinz[c2]）
- 状态：c1 ○ c2 ✘(E1@10) c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、追已排除、重复核实。档位 有进展

## #11
- 想查：未知｜c1 c2
- 查询：company founded 1865 1875 founder died 56 69 age
- 返回：新 2 旧 3
- 处理：E1@6 现在采纳
- 答案链：—（相连：Cargill[c1 c2 c5]）
- 状态：c1 ✔(E1@6) c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、改正。档位 有进展

## #12
- 想查：Cargill｜A c1 c2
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
- 想查：未知｜c2 c5 A（限定：1985；age 58）
- 查询：company acquired 1985 conglomerate founder died age 58
- 返回：新 3 旧 2
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #15
- 想查：未知｜c4 c5 A（限定：1980s）
- 查询：company 2 production sites 13000 8000 area acquisition 1980s
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #16
- 想查：未知｜c1 c2 c3 A
- 查询：company founded 1869 1876 founder died 55 69 descendants product nickname
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #17
- 想查：未知｜c4 c5（限定：1980s）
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

