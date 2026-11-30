# 427__rep1 · a

## #1
- 追：未知｜c1 c5 A
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
  - 拿到 E1@1 [51370] Beatrice Foods Company 成立于 1894 年，不在 1850–1880 年之间。（关于 Beatrice Foods Company；c1−；直接）
  - 拿到 E2@1 [51370] Beatrice Foods Company 于 1990 年被 Conagra Brands 收购，符合 1970–1995 年之间被集团收购的条件。（关于 Beatrice Foods Company；c5+；直接）
  - 拿到 E3@1 [12258] Ginn & Company 于 1985‑86 被 Simon & Schuster 收购。（关于 Ginn & Company；c5+；直接）
  - 拿到 E4@1 [70704] Ben & Jerry's 于 2000 年被 Unilever 收购，不在 1970–1995 之间。（关于 Ben & Jerry's；c5−；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c4 c5 A
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
  - 拿到 E1@2 [48095] H.J. Heinz Company 成立于 1869 年，符合成立时间在 1850 年至 1880 年之间的条件。（关于 H.J. Heinz Company；c1+；直接） ✓
  - 拿到 E2@2 [94712] Carl Zeiss 于 1846 年在耶拿成立，不在 1850–1880 年之间。（关于 Carl Zeiss；c1−；直接）
  - 拿到 E3@2 [97175] Texas Industries 成立于 1951 年。（关于 Texas Industries；c1−；直接）
- 候选线：—；放弃 The H. J. Heinz Company（Founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展（诊断：无据断言）

## #3
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #4
- 追：未知｜c4 A
- 查询：company 2 production sites 13000 8000 square meters December 2022
  - 拿到 E1@4 [25488] 文中出现了公司全称“MITSUBISHI PLASTICS, INC.”。（关于 MITSUBISHI PLASTICS, INC.；A+；直接）
  - 拿到 E2@4 [80005] Cavco Industries 在北卡罗来纳州哈姆雷特拥有一座约184,000平方英尺（约17,090平方米）的制造设施，面积超过13,000平方米。（关于 Cavco Industries, Inc.；c4+；直接）
- 候选线：The Hershey Company（相连：Milton Hershey[c2]）；放弃 Milton Hershey（He died at age 88, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #5
- 追：未知｜c2
- 查询：company founder died age 56 69 years descendants continued business
  - 拿到 E1@5 [3407] Ingvar Kamprad 于 2018 年去世，享年 91 岁，超过 70 岁，不符合创始人去世年龄在 55 到 70 岁之间的条件。（关于 Ingvar Kamprad；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #6
- 追：未知｜c1 c2 A
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
  - 拿到 E1@6 [40291] Barnes & Noble College Booksellers 成立于 1873 年，满足成立在 1850–1880 之间的条件。（关于 Barnes & Noble College Booksellers；c1+；直接）
  - 拿到 E2@6 [40291] Cargill 成立于 1874 年，满足成立在 1850–1880 之间的条件。（关于 Cargill；c1+；直接）
  - 拿到 E3@6 [40291] Central National‑Gottesman 成立于 1865 年，满足成立在 1850–1880 之间的条件。（关于 Central National‑Gottesman；c1+；直接）
  - 拿到 E4@6 [22814] American Chicle Company 成立于 1899 年，不在 1850–1880 之间。（关于 American Chicle Company；c1−；直接）
  - 拿到 E5@6 [22814] Phillips Petroleum Company 成立于 1938 年，不在 1850–1880 之间。（关于 Phillips Petroleum Company；c1−；直接）
  - 拿到 E6@6 [22814] Kelly Services 成立于 1967 年，不在 1850–1880 之间。（关于 Kelly Services；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #7
- 追：未知｜c3
- 查询：product named after nickname 1870 1895 company
  - 拿到 E1@7 [21192] Folgers 成立于 1872 年，满足公司在 1850 年至 1880 年之间成立的条件。（关于 Folgers；c1+；直接）
- 候选线：—；放弃 Dr Pepper (company)（Founded in 1885, which is outside the required 1850‑1880 establishment window.；依据 条件；成立）；放弃 Morrison's Old Corner Drug Store（Does not satisfy the required criteria (e.g., establishment date, founder’s death age, production sites, acquisition period).；依据 条件；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #8
- 追：未知｜c1 c5 A
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
  - 拿到 E1@8 [80030] Pepsi-Cola & Frito-Lay 的根源可追溯到 1898 年，成立时间不在 1850‑1880 年之间。（关于 Pepsi-Cola & Frito-Lay；c1−；直接）
  - 拿到 E2@8 [80030] Pepsi-Cola & Frito-Lay 于 1965 年通过合并而非收购形成，且不在 1970‑1995 年之间被收购。（关于 Pepsi-Cola & Frito-Lay；c5−；直接）
  - 拿到 E3@8 [13872] The Coca-Cola Company 成立于 1892 年，不在 1850–1880 年之间。（关于 The Coca-Cola Company；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #9
- 追：未知｜c4 c5 A
- 查询：company 2 production sites 13000 8000 acquisition 1985
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #10
- 追：未知｜c1 c2
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
  - 拿到 E1@10 [72696] 亨利·约翰·海因茨于 1919 年去世，享年约 74 岁，未在 55–70 岁之间。（关于 Henry J. Heinz；c2−；推断） ✓
  - 拿到 E2@10 [30489] 海因茨公司于1869年成立，符合成立时间在1850年至1880年之间的条件。（关于 The H. J. Heinz Company；c1+；直接） ✓
  - 拿到 E3@10 [30489] 创始人亨利·约翰·海因茨生于1844年，逝世于1919年，享年75岁，不在55至70岁之间。（关于 The H. J. Heinz Company；c2−；推断） ✓
  - 拿到 E4@10 [30788] 若该公司是指 Anchor Pickle and Vinegar Works，则其成立于 1869 年，满足成立时间在 1850–1880 年之间的条件。（关于 Anchor Pickle and Vinegar Works；c1+；直接）
  - 拿到 E5@10 [89046] 亨氏公司在亨利·海因茨24岁时（约1868年）成立，符合成立于1850至1880年之间的条件。（关于 The H. J. Heinz Company；c1+；推断） ✓
- 候选线：—；放弃 Heinz (H. J. Heinz Company)（Founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、放过线索

## #11
- 追：未知｜c1 c2
- 查询：company founded 1865 1875 founder died 56 69 age
  - 现在接住：E2@6
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #12
- 追：Cargill｜c2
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
- 追：未知｜c1 c2 c3 c4 c5 A（限定：1869 1876）
- 查询：company founded 1869 1876 founder died 55 69 descendants product nickname
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、自加限定

## #17
- 追：未知｜c4 c5 A
- 查询：company 2 production sites 13000 8000 December 2022 acquired 1980s
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #18
- 追：未知｜c1 c2 c5 A
- 查询：company founded 1869 1876 acquired conglomerate 1980s founder died 58 68
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

