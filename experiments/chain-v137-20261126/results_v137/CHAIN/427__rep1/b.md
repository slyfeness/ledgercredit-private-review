# 427__rep1 · b

## #1
- 追：未知｜c1 c5
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
  - 拿到 E1@1 [51370] Beatrice Foods Company 成立于 1894 年，不在 1850–1880 之间。（关于 Beatrice Foods Company；c1−；直接）
  - 拿到 E2@1 [51370] Beatrice Foods Company 于 1990 年被 ConAgra Foods 收购，符合 1970–1995 之间的收购条件。（关于 Beatrice Foods Company；c5+；直接）
  - 拿到 E3@1 [12258] Ginn & Company 于 1985‑86 年被 Simon & Schuster 收购。（关于 Ginn & Company；c5+；直接）
  - 拿到 E4@1 [89672] Northrop Aircraft Incorporated 成立于 1939 年，不在 1850–1880 区间。（关于 Northrop Aircraft Incorporated；c1−；直接）
  - 拿到 E5@1 [89672] Westinghouse Electric Corporation 于 1996 年被收购，不在 1970–1995 区间。（关于 Westinghouse Electric Corporation；c5−；直接）
  - 拿到 E6@1 [89672] Logicon Corporation 于 1997 年被收购，不在 1970–1995 区间。（关于 Logicon Corporation；c5−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c5
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
  - 拿到 E1@2 [48095] Heinz Company 于 1869 年成立，符合成立时间在 1850 年至 1880 年之间的条件。（关于 H.J. Heinz Company；c1+；直接） ✓
  - 拿到 E2@2 [97175] Texas Industries 成立于 1951 年，不在 1850–1880 之间。（关于 Texas Industries；c1−；直接）
- 候选线：—；放弃 Henry John Heinz（Died at age 75, which is outside the required 55‑70 range for condition c2；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展（诊断：无据断言）

## #3
- 追：未知｜c1 c2 c3
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #4
- 追：未知｜c4
- 查询：company 2 production sites 13000 8000 square meters December 2022
  - 拿到 E1@4 [80005] CavCо Industries 收购的 184,000 平方英尺制造设施约为 17,100 平方米，满足面积超过 13,000 平方米的条件。（关于 Cavco Industries, Inc.；c4+；推断）
- 候选线：—；放弃 The Hershey Company（Founder Milton Hershey died at age 88, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索

## #5
- 追：未知｜c2
- 查询：company founder died age 56 69 years descendants continued business
  - 拿到 E1@5 [3407] IKEA创始人Ingvar Kamprad去世时年龄为91岁。（关于 Ingvar Kamprad；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #6
- 追：未知｜c1 c2
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
  - 拿到 E1@6 [73391] Caslon and Co 成立于 1716 年，不在 1850–1880 之间。（关于 Caslon and Co；c1−；直接）
  - 现在接住：E1@1、E2@1、E3@1
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #7
- 追：company｜c3
- 查询：product named after nickname 1870 1895 company
- 候选线：—；放弃 Dr Pepper company（Founded in 1885, which is outside the required 1850‑1880 range.；依据 条件；成立）；放弃 Pepper and Morrison's Old Corner Drug Store（Not a company full name and does not satisfy the given criteria.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #8
- 追：Dr Pepper company｜c1 c5
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
  - 拿到 E1@8 [13872] 《The Coca-Cola Company》成立于 1892 年，不在 1850–1880 年之间。（关于 The Coca-Cola Company；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：追已排除

## #9
- 追：未知｜c4 c5
- 查询：company 2 production sites 13000 8000 acquisition 1985
  - 拿到 E1@9 [48245] 在 1867 年，创始人 Stephen Wilcox 开始生产水管锅炉，这表明公司成立于 1867 年，符合 1850–1880 年之间的条件。（关于 BWX Technologies；c1+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #10
- 追：Henry John Heinz｜c1 c2
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
  - 拿到 E1@10 [30489] 《Guide to the Collection of the H.J. Heinz Company (Pittsburgh, Pa.), 1867-1996》一文中指出，The H.J. Heinz Company 成立于 1869 年，符合 1850 年至 1880 年之间的要求。（关于 The H. J. Heinz Company；c1+；直接） ✓
  - 拿到 E2@10 [30489] 文中给出 Henry John Heinz 的生卒年份为 1844‑1919，计算得其去世时约 75 岁，不在 55 岁至 70 岁之间，故不满足创始人去世年龄的条件。（关于 Henry John Heinz；c2−；推断） ✓
  - 拿到 E3@10 [30788] Heinz 和合伙人在 1869 年创立了 Anchor Pickle and Vinegar Works，符合 1850–1880 年之间的成立时间要求。（关于 The H. J. Heinz Company；c1+；直接） ✓
  - 现在接住：E1@8
- 候选线：—；放弃 Henry John Heinz（He died at age 75, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #11
- 追：company｜c1 c2
- 查询：company founded 1865 1875 founder died 56 69 age
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：重复核实

## #12
- 追：Cargill company｜c1 c2
- 查询：Cargill company founded 1865 founder died age descendants
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #13
- 追：未知｜c4
- 查询：company 2 production sites 13000 8000 square meters 2022 December
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #14
- 追：未知｜c2 c5
- 查询：company acquired 1985 conglomerate founder died age 58
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #15
- 追：未知｜c4 c5
- 查询：company 2 production sites 13000 8000 area acquisition 1980s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #16
- 追：未知｜c1 c2 c3
- 查询：company founded 1869 1876 founder died 55 69 descendants product nickname
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #17
- 追：未知｜c4 c5
- 查询：company 2 production sites 13000 8000 December 2022 acquired 1980s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #18
- 追：未知｜c1 c2 c5
- 查询：company founded 1869 1876 acquired conglomerate 1980s founder died 58 68
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

