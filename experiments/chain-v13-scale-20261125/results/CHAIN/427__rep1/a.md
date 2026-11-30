# 427__rep1 · a

## #1
- 想查：未知｜c1 c5 A
- 查询：company established 1850 1880 acquired conglomerate 1970 1995
- 返回：新 5 旧 0
  - E1@1 [51370] Beatrice Foods 成立于 1894 年。（关于 Beatrice Foods Company；c1−；直接）
  - E2@1 [51370] Beatrice Foods 于 1990 年被 ConAgra Foods 收购。（关于 Beatrice Foods Company；c5+；直接）
  - E3@1 [51370] Beatrice Foods 被 Conagra Brands 收购（未说明收购年份）。（关于 Beatrice Foods Company；c5+；推断）
  - E4@1 [12258] Ginn & Company 于 1880 年代成立，不在 1850-1880 之间。（关于 Ginn & Company；c1−；直接）
  - E5@1 [12258] Bliss 于 1850 年在费城成立，不在 1850-1880 之间。（关于 Bliss；c1−；直接）
  - E6@1 [12258] Ginn & Company 于 1998 被 Pearson 收购，不在 1970-1995 之间。（关于 Ginn & Company；c5−；直接）
  - E7@1 [70704] Popsicle 被 Unilever 收购，若 Unilever 为集团公司，则满足条件 c5（关于 Popsicle；c5+；推断）
  - E8@1 [70704] Ben & Jerry's 于 2000 年被收购，不在 1970‑1995 之间，故不满足条件 c5（关于 Ben & Jerry's；c5−；直接）
  - E9@1 [89672] Northrop Aircraft Incorporated 成立于 1939 年。（关于 Northrop Aircraft Incorporated；c1−；推断）
  - E10@1 [89672] Grumman Corporation 于 1994 年与 Northrop 合并。（关于 Grumman Corporation；c5−；推断）
  - E11@1 [89672] Westinghouse Electric Corporation 于 1996 年被收购。（关于 Westinghouse Electric Corporation；c5−；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会；E8@1 没理会；E9@1 没理会；E10@1 没理会；E11@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1860年至1870年之间，1980年被收购。
- 机制：放过线索、无据断言。档位 无进展

## #2
- 想查：未知｜c1 c4 c5 A
- 查询：company founded 1860 1870 acquired 1980 conglomerate production site
- 返回：新 3 旧 2
  - E1@2 [48095] Heinz Company 于 1869 年成立，满足公司成立时间在 1850 年后 1880 年前的条件。（关于 H.J. Heinz Company；c1+；直接）
  - E2@2 [48095] 文档标题为 H.J. Heinz Company，提供了公司的全称。（关于 H.J. Heinz Company；A+；推断）
  - E3@2 [94712] Carl Zeiss 于 1857 年在哥廷根开始创立，满足公司成立时间在 1850 年后 1880 年前的条件。（关于 Carl Zeiss；c1+；直接）
  - E4@2 [94712] Carl Zeiss 于 1846 年在耶拿成立，不满足公司成立时间在 1850 年后 1880 年前的条件。（关于 Carl Zeiss；c1−；直接）
  - E5@2 [97175] Texas Industries 成立于 1951 年，不在 1850 年至 1880 年之间。（关于 Texas Industries；c1−；直接）
  - E6@2 [97175] Texas Industries 拥有三座水泥厂，而不是恰好两座生产基地。（关于 Texas Industries；c4−；直接）
  - E7@2 [97175] 截至 1962 年，Texas Industries 在七个州拥有超过五十座混凝土相关工厂，远超恰好两座生产基地的要求。（关于 Texas Industries；c4−；直接）
- 处理：E1@2 采纳；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会；E7@2 没理会；排除 Heinz company（founder died at age 75, outside the required 55-70 age range；依据 条件 c2；理由成立）
- 答案链：—（相连：H.J. Heinz Company[c1]、Henry John Heinz[c2]）
- 状态：c1 ✔(E1@2) c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：亨利·约翰·海因茨于1844年出生，1919年去世。
- 机制：有进展、放过线索、漏采证据、无据断言。档位 有进展

## #3
- 想查：未知｜c1 c2 c3 A
- 查询：company founded 1860s founder died 55 70 descendants continued business product nickname
- 返回：新 5 旧 0
  - E1@3 [30523] Gucci 于 1906 年成立，不在 1850-1880 之间。（关于 Gucci；c1−；推断）
  - E2@3 [30523] Prada 于 1913 年成立，不在 1850-1880 之间。（关于 Prada；c1−；推断）
  - E3@3 [68660] Bloch & Guggenheimer 成立于 1889 年，不在 1850 年至 1880 年之间。（关于 Bloch & Guggenheimer；c1−；直接）
  - E4@3 [5975] 1914年，Anna Albrecht在德国埃森创立了一家小型杂货店。（关于 Anna Albrecht创立的杂货店；c1−；直接）
  - E5@3 [5975] Entenmann's于2002年被烘焙巨头Bimbo Bakeries USA收购。（关于 Entenmann's；c5−；直接）
  - E6@3 [14915] Caswell-Massey 成立于 1752 年，不在 1850-1880 年之间。（关于 Caswell-Massey；c1−；直接）
  - E7@3 [14915] 该公司自 1752 年起存在，不在 1850-1880 年之间。（关于 最古老的美国公司；c1−；直接）
  - E8@3 [56903] Floris 于 1730 年在伦敦成立，不在 1850-1880 之间。（关于 Floris；c1−；直接）
  - E9@3 [56903] Potter & Moore 于 1749 年在英格兰萨里成立，不在 1850-1880 之间。（关于 Potter & Moore；c1−；直接）
  - E10@3 [56903] Chiris 于 1768 年在法国格拉斯成立，不在 1850-1880 之间。（关于 Chiris；c1−；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 没理会；E5@3 没理会；E6@3 没理会；E7@3 没理会；E8@3 没理会；E9@3 没理会；E10@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1851年至1879年之间。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #4
- 想查：未知｜c4 A（限定：food companies or manufacturing companies）
- 查询：company 2 production sites 13000 8000 square meters December 2022
- 返回：新 5 旧 0
  - E1@4 [63478] Guerlain 的 La Ruche 生产设施面积为 21,000 平方米，满足 c4 中关于单个生产基地面积大于 13,000 平方米的要求。（关于 Guerlain；c4+；直接）
  - E2@4 [63478] 文中未说明截至 2022 年 12 月 31 日 Guerlain 仅有两个生产基地，且其中一个面积大于 8,000 平方米，故不满足 c4 的全部要求。（关于 Guerlain；c4−；推断）
  - E3@4 [63478] 标题中出现公司全称 Guerlain，满足获取公司全名的要求。（关于 Guerlain；A+；直接）
  - E4@4 [82385] The Hershey Company 在美国拥有额外的制造设施，表明其生产基地不止两个。（关于 The Hershey Company；c4−；推断）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E4@4 没理会；排除 The Hershey Company（Founder died at age 88, which is outside the required 55‑70 age range；依据 条件 c2；理由成立）；排除 Milton Hershey（He died at age 88, not within the required 55‑70 age range；依据 条件 c2；理由成立）
- 答案链：—（相连：The Hershey Company[c1]、Milton Hershey[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、自加限定、放过线索、放过正确线索、漏采证据。档位 有进展

## #5
- 想查：未知｜c2
- 查询：company founder died age 56 69 years descendants continued business
- 返回：新 3 旧 2
  - E1@5 [3407] IKEA 创始人 Ingvar Kamprad 去世时年龄为 91 岁，未在 55 岁至 70 岁之间。（关于 Ingvar Kamprad；c2−；直接）
- 处理：E1@5 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：公司成立于1851年至1879年之间。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #6
- 想查：未知｜c1 c2
- 查询：company founded 1869 founder died 1919 age 75 descendants continued
- 返回：新 3 旧 2
  - E1@6 [40291] Barnes & Noble College Booksellers 成立于 1873 年，满足条件 c1（公司成立时间在 1850 年至 1880 年之间）。（关于 Barnes & Noble College Booksellers；c1+；推断）
  - E2@6 [40291] Berwind Group 成立于 1874 年，满足条件 c1（公司成立时间在 1850 年至 1880 年之间）。（关于 Berwind Group；c1+；推断）
  - E3@6 [40291] Cargill 成立于 1865 年，满足条件 c1（公司成立时间在 1850 年至 1880 年之间）。（关于 Cargill；c1+；推断）
  - E4@6 [73391] Caslon and Co 于 1716 年成立，不在 1850‑1880 之间。（关于 Caslon and Co；c1−；直接）
  - E5@6 [73391] Alexander 和 Patrick，创始人的两位孙子，加入公司，表明有两位后代继续经营业务。（关于 Caslon and Co；c2+；推断）
  - E6@6 [22814] American Chicle Company 成立于 1899 年，不在 1850 年至 1880 年之间。（关于 American Chicle Company；c1−；推断）
  - E7@6 [22814] Armour and Company 成立于 1901 年，不在 1850 年至 1880 年之间。（关于 Armour and Company；c1−；推断）
  - E8@6 [22814] Elizabeth Arden Company 成立于 1910 年，不在 1850 年至 1880 年之间。（关于 Elizabeth Arden Company；c1−；推断）
- 处理：E1@6 没理会；E2@6 没理会；E3@6 没理会；E4@6 没理会；E5@6 没理会；E6@6 没理会；E7@6 没理会；E8@6 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #7
- 想查：未知｜c3
- 查询：product named after nickname 1870 1895 company
- 返回：新 5 旧 0
- 处理：排除 Dr Pepper company（成立于1885年，不在1850-1880年之间。；依据 条件 c1；理由成立）；排除 Morrison's Old Corner Drug Store（不符合目标公司条件（如没有两个生产基地等）。；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展

## #8
- 想查：未知｜c5 A
- 查询：Dr Pepper company founded 1885 acquired conglomerate 1970 1995
- 返回：新 4 旧 1
  - E1@8 [80030] PepsiCo Beverages North America 的根源可追溯至 1898 年。（关于 PepsiCo Beverages North America；c1−；直接）
  - E2@8 [55859] Tip Corporation 于 1964 年被 PepsiCo（当时的 Pepsi-Cola Company）收购，不满足在 1970 年后至 1995 年前被集团收购的条件。（关于 Tip Corporation；c5−；推断）
  - E3@8 [13872] 可口可乐公司成立于 1892 年，不在 1850 年至 1880 年之间。（关于 可口可乐公司；c1−；直接）
  - E4@8 [13872] 约翰·S·彭伯顿（1831–1888）去世时年仅 57 岁，符合创始人死亡年龄在 55 岁至 70 岁之间的条件。（关于 约翰·S·彭伯顿；c2+；推断）
  - E5@8 [13872] 文档标题为“可口可乐公司”，即该公司的全称。（关于 可口可乐公司；A+；直接）
- 处理：E1@8 没理会；E2@8 没理会；E3@8 没理会；E4@8 没理会；E5@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #9
- 想查：未知｜c4 c5
- 查询：company 2 production sites 13000 8000 acquisition 1985
- 返回：新 3 旧 2
  - E1@9 [48245] ATS Corporation 拥有超过 50 个制造地点（关于 ATS Corporation；c4−；推断）
- 处理：E1@9 没理会
- 答案链：—（相连：H.J. Heinz Company[c1]、Henry John Heinz[c2]）
- 状态：c1 ✔(E1@2) c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：创始人于1919年去世。
- 机制：原地打转、放过线索、改正、无据断言。档位 无进展

## #10
- 想查：H.J. Heinz Company｜c1 c2 A
- 查询：company founded 1869 founder died 1919 Henry John Heinz 55 70
- 返回：新 4 旧 1
  - E1@10 [72696] Henry John Heinz 于 1844 年 10 月 11 日出生，1919 年 5 月 14 日去世，享年约 74 岁，不在 55-70 岁之间。（关于 Henry John Heinz；c2−；推断）
  - E2@10 [72696] 文档中出现了公司全名 ‘H. J. Heinz Company’。（关于 H. J. Heinz Company；A+；直接）
  - E3@10 [30489] H.J. Heinz Company 于 1869 年成立，满足在 1850 年后 1880 年前成立的条件。（关于 H.J. Heinz Company；c1+；直接）
  - E4@10 [30489] Henry John Heinz 于 1919 年去世，生于 1844 年，享年 75 岁，不在 55‑70 岁之间，故不满足创始人逝世年龄在 55‑70 岁之间的条件。（关于 Henry John Heinz；c2−；推断）
  - E5@10 [30788] Heinz 在 1869 年开设了 Anchor Pickle and Vinegar Works，满足公司成立于 1850 年至 1880 年之间的条件。（关于 H.J. Heinz Company；c1+；直接）
  - E6@10 [89046] 亨利24岁时与朋友合伙创办公司，约在1868年，满足公司成立于1850至1880年之间的条件。（关于 Heinz, Noble, & Company；c1+；推断）
  - E7@10 [89046] 文中明确指出公司全名为 Heinz, Noble, & Company。（关于 Heinz, Noble, & Company；A+；直接）
- 处理：E1@10 采纳；E2@10 没理会；E3@10 没理会；E4@10 采纳；E5@10 没理会；E6@10 没理会；E7@10 没理会；排除 H. J. Heinz Company（Founder Henry John Heinz died at age 75, which is outside the required 56‑69 age range.；依据 条件 c2；理由成立）
- 答案链：—（相连：Henry John Heinz[c2]）
- 状态：c1 ○ c2 ✘(E1@10,E4@10) c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、重复核实、放过线索。档位 有进展

## #11
- 想查：未知｜c1 c2
- 查询：company founded 1865 1875 founder died 56 69 age
- 返回：新 2 旧 3
  - E1@11 [63408] Con Edison 成立于1823年，不在1850至1880年之间。（关于 Con Edison；c1−；直接）
  - E2@11 [63408] Microsoft 成立于1975年，不在1850至1880年之间。（关于 Microsoft；c1−；直接）
  - E3@11 [63408] Lloyd's 成立于338年前（约1687年），不在1850至1880年之间。（关于 Lloyd's；c1−；推断）
- 处理：E1@11 没理会；E2@11 没理会；E3@11 没理会；E3@6 现在采纳；E5@6 现在采纳
- 答案链：—（相连：Cargill[c1]、Cargill[c2]、Cargill[c2]、Product created by a descendant (rumored named after a nickname)[c3]、Acquiring conglomerate[c5]）
- 状态：c1 ✔(E3@6) c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索、改正。档位 有进展

## #12
- 想查：Cargill｜c1 c2
- 查询：Cargill company founded 1865 founder died age descendants
- 返回：新 2 旧 3
  - E1@12 [15306] Andrew Carnegie 于 1919 年去世，享年约 83 岁，不符合创始人去世年龄在 55-70 岁之间的条件。（关于 Andrew Carnegie；c2−；推断）
- 处理：E1@12 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：重复核实。档位 无进展

## #13
- 想查：未知｜c4 A
- 查询：company 2 production sites 13000 8000 square meters 2022 December
- 返回：新 2 旧 3
  - E1@13 [42559] 文中指出 Associated Materials 拥有 11 个制造地点，显然不符合仅有两处生产基地的条件。（关于 Associated Materials；c4−；直接）
  - E2@13 [42559] 标题中提到 Ferrara Manufacturing，是该公司的全称。（关于 Ferrara Manufacturing；A+；直接）
  - E3@13 [42559] 文中说明 Associated Materials 于 2022 年被投资公司 SVP Global 收购，未在 1970‑1995 年之间。（关于 Associated Materials；c5−；直接）
- 处理：E1@13 没理会；E2@13 没理会；E3@13 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #14
- 想查：未知｜c2 c5
- 查询：company acquired 1985 conglomerate founder died age 58
- 返回：新 3 旧 2
  - E1@14 [96503] RJR Nabisco 于 1988 年被康伯格·克拉维斯·罗伯茨公司收购。（关于 RJR Nabisco；c5+；推断）
  - E2@14 [82869] Kraft Inc. 被 Philip Morris Companies 收购，满足 c5（收购年份未说明）（关于 Kraft Inc.；c5+；推断）
  - E3@14 [82869] General Foods 于 1985 年被 Hamish Maxwell 所在的公司收购，满足 c5（收购方未明确为集团）（关于 General Foods；c5+；推断）
  - E4@14 [38285] Gibson Greetings 于 1982 年被收购（关于 Gibson Greetings；c5+；直接）
  - E5@14 [38285] Gibson Greetings 于 1982 年被收购（关于 Gibson Greetings；c5+；直接）
  - E6@14 [38285] 文中未说明收购方是集团公司（关于 Gibson Greetings；c5−；推断）
- 处理：E1@14 没理会；E2@14 没理会；E3@14 没理会；E4@14 没理会；E5@14 没理会；E6@14 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #15
- 想查：未知｜c4 c5 A
- 查询：company 2 production sites 13000 8000 area acquisition 1980s
- 返回：新 0 旧 5
- 处理：E4@8 现在采纳；E3@10 现在采纳；E5@10 现在采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、改正。档位 有进展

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
- 答案链：—（相连：founder (person)[c2]、two descendants (people)[c2]、Product created by a descendant (rumored named after a nickname)[c3]、Acquiring conglomerate[c5]、production site 1 (area >13,000 m²)[c4]、production site 1 (area >13,000 m²)[c4]）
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

