# 427__rep1 · b

## #1
- 追：未知｜c1 c5
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
  - 拿到 E1@1 [51370] Beatrice Foods Company 成立于 1894 年，不在 1850–1880 区间。（关于 Beatrice Foods Company；c1−；直接）
  - 拿到 E2@1 [51370] Beatrice Foods Company 于 1990 年被 ConAgra Foods 收购，符合 1970–1995 区间。（关于 Beatrice Foods Company；c5+；直接）
  - 拿到 E3@1 [12258] Ginn & Company 于 1985‑86 被 Simon & Schuster 收购。（关于 Ginn & Company；c5+；直接）
  - 拿到 E4@1 [12258] Ginn & Company 成立于 1880 年代，晚于 1880 年。（关于 Ginn & Company；c1−；直接）
  - 拿到 E5@1 [70704] Ben & Jerry's 于 2000 年被伦敦的跨国公司 Unilever 收购。（关于 Ben & Jerry's；c5−；直接）
  - 拿到 E6@1 [70704] Ben & Jerry's 于 1978 年由 Ben Cohen 和 Jerry Greenfield 开设第一家店铺。（关于 Ben & Jerry's；c1−；直接）
  - 拿到 E7@1 [89672] Grumman Corporation 于 1994 年与 Northrop 合并，符合 1970–1995 年间被收购的条件。（关于 Grumman Corporation；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
  - 拿到 E1@2 [48095] H.J. Heinz Company 于 1869 年成立，符合成立时间在 1850 年至 1880 年之间的条件。（关于 H.J. Heinz Company；c1+；直接） ✓
  - 拿到 E2@2 [48095] 亨利·约翰·海因茨于 1919 年去世，享年 75 岁，不在 55 至 70 岁之间。（关于 亨利·约翰·海因茨；c2−；推断）
  - 拿到 E3@2 [94712] Carl Zeiss 成立于 1846 年，不在 1850–1880 之间。（关于 Carl Zeiss；c1−；直接）
  - 拿到 E4@2 [97175] Texas Industries 成立于 1951 年，不在 1850 年至 1880 年之间。（关于 Texas Industries；c1−；直接）
- 候选线：—；放弃 Henry John Heinz（Died at age 75, which is outside the required 55‑70 range for condition c2；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展（诊断：无据断言）

## #3
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
  - 拿到 E1@3 [30523] Guccio Gucci 于 1906 年开设小马具店，成立时间在 1880 年之后，未满足公司成立于 1850–1880 年之间的条件。（关于 Gucci；c1−；直接）
  - 拿到 E2@3 [30523] Prada 由 Mario Prada 创立于 1913 年，成立时间在 1880 年之后，未满足公司成立于 1850–1880 年之间的条件。（关于 Prada；c1−；直接）
  - 拿到 E3@3 [5975] Entenmann's 于 2002 年被 Bimbo Bakeries USA 收购，未在 1970–1995 年间被收购。（关于 Entenmann's；c5−；直接）
  - 拿到 E4@3 [5975] Aldi（前身）于 1914 年由 Anna Albrecht 创立，不在 1850–1880 年之间。（关于 Aldi；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #4
- 追：未知｜c4 A
- 查询：company 2 production sites 13000 8000 square meters December 2022
  - 拿到 E1@4 [63478] Guerlain 的 La Ruche 生产设施面积为 21,000 平方米，超过 13,000 平方米和 8,000 平方米的要求。（关于 Guerlain；c4+；直接）
  - 拿到 E2@4 [82385] 文中明确给出了公司的全称：The Hershey Company。（关于 The Hershey Company；A+；直接） ✓
  - 拿到 E3@4 [80005] Cavco Industries 在北卡罗来纳州 Hamlet 的 184,000 平方英尺制造设施约为 17,094 平方米，超过 13,000 平方米。（关于 Cavco Industries, Inc.；c4+；直接）
- 候选线：—；放弃 The Hershey Company（Founder Milton Hershey died at age 88, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、放过线索

## #5
- 追：未知｜c2 A
- 查询：company founder died age 56 69 years descendants continued business
  - 拿到 E1@5 [3407] IKEA 创始人 Ingvar Kamprad 于 91 岁去世，不在 55‑70 岁之间。（关于 Ingvar Kamprad；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #6
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
  - 拿到 E1@6 [40291] Cargill 成立于 1865 年，满足成立时间在 1850 年至 1880 年之间的条件。（关于 Cargill；c1+；推断）
  - 拿到 E2@6 [40291] Barnes & Noble College Booksellers 成立于 1873 年，满足成立时间在 1850 年至 1880 年之间的条件。（关于 Barnes & Noble College Booksellers；c1+；推断）
  - 拿到 E3@6 [40291] Berwind Group 成立于 1874 年，满足成立时间在 1850 年至 1880 年之间的条件。（关于 Berwind Group；c1+；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #7
- 追：未知｜c3
- 查询：product named after nickname 1870 1895 company
- 候选线：—；放弃 Dr Pepper company（Founded in 1885, which is outside the required 1850‑1880 range.；依据 条件；成立）；放弃 Pepper and Morrison's Old Corner Drug Store（Not a company full name and does not satisfy the given criteria.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #8
- 追：未知｜c1 c5 A
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
  - 拿到 E1@8 [80030] PepsiCo 的根源可追溯至 1898 年，未在 1850–1880 年之间成立。（关于 PepsiCo；c1−；直接）
  - 拿到 E2@8 [13872] The Coca-Cola Company 成立于 1892 年，不在 1850 年至 1880 年之间。（关于 The Coca-Cola Company；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #9
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：company 2 production sites 13000 8000 acquisition 1985
  - 拿到 E1@9 [48245] 文中提到创始人 Stephen Wilcox 于 1867 年开始生产水管锅炉，可视为公司在 1867 年成立，落在 1850–1880 年之间。（关于 BWX Technologies；c1+；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索（诊断：无据断言）

## #10
- 追：The H. J. Heinz Company｜c1 c2 A
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
  - 拿到 E1@10 [30489] 《Guide to the Collection of the H.J. Heinz Company (Pittsburgh, Pa.), 1867-1996》一文中指出，The H. J. Heinz Company 于 1869 年由 Henry John Heinz 创立，满足公司成立时间在 1850 年至 1880 年之间的条件。（关于 The H. J. Heinz Company；c1+；直接） ✓
  - 拿到 E2@10 [30788] 公司于 1869 年成立，符合 1850 年至 1880 年之间的要求。（关于 The H. J. Heinz Company；c1+；直接） ✓
  - 拿到 E3@10 [89046] 若公司在亨利·约翰·海因茨 24 岁时（即 1868 年）成立，则满足“成立于 1850–1880 年之间”。（关于 The H. J. Heinz Company；c1+；推断） ✓
- 候选线：—；放弃 Henry John Heinz（He died at age 75, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：重复核实

## #11
- 追：未知｜c1 c2 A
- 查询：company founded 1865 1875 founder died 56 69 age
  - 现在接住：E1@6
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #12
- 追：Cargill, Incorporated｜c1 c2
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
- 追：未知｜c4 c5 A
- 查询：company 2 production sites 13000 8000 area acquisition 1980s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #16
- 追：未知｜c1 c2 c3 A
- 查询：company founded 1869 1876 founder died 55 69 descendants product nickname
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #17
- 追：未知｜c4 c5 A（限定：1980s）
- 查询：company 2 production sites 13000 8000 December 2022 acquired 1980s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #18
- 追：未知｜c1 c2 c5 A
- 查询：company founded 1869 1876 acquired conglomerate 1980s founder died 58 68
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

