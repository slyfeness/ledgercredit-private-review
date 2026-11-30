# 427__rep1 · a

## #1
- 追：未知｜c1 c5
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
  - 拿到 E1@1 [51370] Beatrice Foods Company 成立于 1894，不在 1850‑1880 之间。（关于 Beatrice Foods Company；c1−；直接）
  - 拿到 E2@1 [51370] Beatrice Foods Company 于 1990 年被 ConAgra Foods 收购，符合 1970‑1995 之间的收购条件。（关于 Beatrice Foods Company；c5+；直接）
  - 拿到 E3@1 [51370] 文档中给出的公司全称是 Beatrice Foods Company。（关于 Beatrice Foods Company；A+；直接）
  - 拿到 E4@1 [12258] Ginn & Company 成立于 1880 年代。（关于 Ginn & Company；c1−；直接）
  - 拿到 E5@1 [12258] Ginn & Company 于 1985‑86 年被 Simon & Schuster 收购。（关于 Ginn & Company；c5+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：放过线索

## #2
- 追：未知｜c1 c4 c5
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
  - 拿到 E1@2 [48095] 海因茨公司于1869年成立，满足公司成立时间在1850至1880年之间的条件。（关于 H.J. Heinz Company；c1+；直接） ✓
  - 拿到 E2@2 [94712] Carl Zeiss 成立于 1846 年，不在 1850–1880 之间。（关于 Carl Zeiss；c1−；直接）
  - 拿到 E3@2 [97175] Texas Industries 成立于 1951 年，不在 1850 年至 1880 年之间。（关于 Texas Industries；c1−；直接）
- 候选线：—；放弃 The H. J. Heinz Company（Founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range.；依据 条件；成立）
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
  - 拿到 E1@4 [63478] Guerlain的La Ruche设施拥有21000平方米的生物气候设计面积，超过13000平方米和8000平方米的要求。（关于 Guerlain；c4+；直接）
  - 拿到 E2@4 [25488] MITSUBISHI PLASTICS, INC. 是该公司的全称。（关于 MITSUBISHI PLASTICS, INC.；A+；直接）
- 候选线：The Hershey Company（相连：Milton Hershey[c2]）；放弃 Milton Hershey（He died at age 88, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #5
- 追：未知｜c2
- 查询：company founder died age 56 69 years descendants continued business
  - 拿到 E1@5 [3407] IKEA创始人Ingvar Kamprad去世时年龄为91岁。（关于 IKEA创始人Ingvar Kamprad；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转（诊断：无据断言）

## #6
- 追：未知｜c1 c2
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
  - 拿到 E1@6 [40291] Cargill 成立于 1865 年，满足成立于 1850‑1880 年之间的条件。（关于 Cargill；c1+；推断）
  - 拿到 E2@6 [40291] Barnes & Noble College Booksellers 成立于 1873 年，满足成立于 1850‑1880 年之间的条件。（关于 Barnes & Noble College Booksellers；c1+；推断）
  - 拿到 E3@6 [40291] Berwind Group 成立于 1874 年，满足成立于 1850‑1880 年之间的条件。（关于 Berwind Group；c1+；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #7
- 追：未知｜c3
- 查询：product named after nickname 1870 1895 company
- 候选线：—；放弃 Dr Pepper (company)（Founded in 1885, which is outside the required 1850‑1880 establishment window.；依据 条件；成立）；放弃 Morrison's Old Corner Drug Store（Does not satisfy the required criteria (e.g., establishment date, founder’s death age, production sites, acquisition period).；依据 条件；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #8
- 追：Dr Pepper company｜c1 c5
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
  - 拿到 E1@8 [13872] The Coca-Cola Company was founded in 1892, which is not between 1850 and 1880.（关于 The Coca-Cola Company；c1−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：追已排除

## #9
- 追：未知｜c4 c5
- 查询：company 2 production sites 13000 8000 acquisition 1985
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #10
- 追：Henry John Heinz｜c1 c2
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
  - 拿到 E1@10 [72696] 亨利·约翰·亨氏于1919年去世，享年约74岁，不在55至70岁之间。（关于 Henry John Heinz；c2−；推断） ✓
  - 拿到 E2@10 [30489] Heinz Company 成立于 1869 年，满足成立时间在 1850 与 1880 之间的条件。（关于 The H. J. Heinz Company；c1+；直接） ✓
  - 拿到 E3@10 [30489] Heinz 创始人 Henry John Heinz 于 1919 年去世，享年 75 岁，不在 55‑70 岁之间。（关于 Henry John Heinz；c2−；推断） ✓
  - 拿到 E4@10 [30788] Heinz 与合伙人在 1869 年创立了 Anchor Pickle and Vinegar Works。（关于 The H. J. Heinz Company；c1+；直接） ✓
  - 现在接住：E1@1、E2@1、E3@1、E4@1、E5@1、E1@8
- 候选线：—；放弃 Heinz (H. J. Heinz Company)（Founder Henry John Heinz died at age 75, which is outside the required 55‑70 age range.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、改正

## #11
- 追：company｜c1 c2
- 查询：company founded 1865 1875 founder died 56 69 age
  - 现在接住：E1@6
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：有进展、重复核实、改正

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

