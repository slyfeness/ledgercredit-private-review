# 1046__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 返回：新 5 旧 0
  - E1@1 [84812] Charlie Javice 被陪审团裁定犯有欺诈罪，而非贿赂罪（关于 Charlie Javice；c7−；推断）
  - E2@1 [5273] Excite 于 1994 年成立，符合 1990 年至 2010 年之间的创立时间要求。（关于 Excite；c1+；直接）
  - E3@1 [5273] Boo.com 于 1999 年推出，符合 1990 年至 2010 年之间的创立时间要求。（关于 Boo.com；c1+；直接）
  - E4@1 [5273] Excite 经过了复杂的合并和融资，显示其结构精细，符合公司拥有精细结构的描述。（关于 Excite；c5+；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c4 c5 c6 c7 A
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c4 c5 c6 c7
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
- 返回：新 2 旧 3
  - E1@3 [53237] Lee Jae Yong 因受贿被判处两年六个月监禁。（关于 Lee Jae Yong；c7+；直接）
- 处理：E1@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
- 返回：新 1 旧 4
  - E1@4 [21047] 该公司于1996年成立，满足1990至2010年之间的条件。（关于 Google；c1+；直接）
  - E2@4 [21047] 该公司最初名为 BackRub，随后改为 Google，满足公司后来以不同名称为人所知的条件。（关于 Google；c4+；直接）
  - E3@4 [21047] 该公司在2015年更名为 Alphabet，满足公司后来以不同名称为人所知的条件。（关于 Google；c4+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：company debt-ridden elaborate structure bribery conviction founder dropped out school
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c4 c7 A
- 查询："company" "original name" "different name" "bribery" "convicted"
- 返回：新 1 旧 4
- 处理：E1@3 现在采纳；排除 Gautam Adani（His company (Adani Group) was founded before 1990, not within the required 1990‑2010 range.；依据 条件 c1；理由成立）；排除 Lee Jae Yong（He didn't found Samsung; the company was founded in 1938, outside the required range.；依据 条件 c1；理由成立）；排除 Sia Tahbazof（Doesn't match the company founding year criteria.；依据 条件 c1；理由看不出）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、改正。档位 有进展

## #7
- 想查：未知｜c1 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [33475] SQUARE L.A., INC. 于 1995 年成立。（关于 SQUARE L.A., INC.；c1+；推断）
  - E2@7 [33475] SQUARE L.A., INC. 现称为 SQUARE ENIX, INC。（关于 SQUARE L.A., INC.；c4+；直接）
  - E3@7 [33475] SQUARE CO., LTD. 是该公司的原始英文名称。（关于 SQUARE CO., LTD.；A+；推断）
  - E4@7 [63403] Quantum Computer Services 成立于 1985 年，不在 1990-2010 范围内。（关于 Quantum Computer Services；c1−；直接）
  - E5@7 [63403] Quantum Computer Services 于 1991 年更名为 America Online。（关于 Quantum Computer Services；c4+；直接）
  - E6@7 [63403] BackRub 于 1998 年更名为 Google。（关于 BackRub；c4+；直接）
  - E7@7 [70787] WarnerMedia 于 1990 年成立。（关于 WarnerMedia；c1+；直接）
  - E8@7 [70787] WarnerMedia 曾用名为 Time Warner、Time Warner Entertainment、AOL Time Warner 等。（关于 WarnerMedia；c4+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会；E4@7 没理会；E5@7 没理会；E6@7 没理会；E7@7 没理会；E8@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #8
- 想查：未知｜c4 c6 c7 A
- 查询："convicted" "bribery" "company" "original name" "different name" "debt"
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c2 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder
- 返回：新 3 旧 2
  - E1@9 [18594] Immofina 在 2006 年更名为 Signa。（关于 Immofina；c4+；直接）
  - E2@9 [18594] 原始名称为 Immofina。（关于 Immofina；A+；直接）
  - E3@9 [38098] Kongo Gumi 在 1990 年代土地价格崩盘后负有 3.43 亿美元的债务。（关于 Kongo Gumi；c6+；直接）
  - E4@9 [38098] Kongo Gumi 成立于 578 年，不在 1990-2010 年之间。（关于 Kongo Gumi；c1−；直接）
  - E5@9 [38098] Houshi Onsen 成立于 718 年，不在 1990-2010 年之间。（关于 Houshi Onsen；c1−；直接）
  - E6@9 [64547] Rolling Stone 已经摆脱债务（关于 Rolling Stone；c6−；直接）
  - E7@9 [64547] Rolling Stone 将在十年内首次实现无债务（关于 Rolling Stone；c6−；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 没理会；E4@9 没理会；E5@9 没理会；E6@9 没理会；E7@9 没理会；排除 René Benko（No evidence of bribery conviction before 2023；依据 条件 c7；理由成立）
- 答案链：Immofina（相连：Immofina[c1 c4 c5 c6]、René Benko[c2]、Signa[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E1@9) c5 ○ c6 ○ c7 ○ A ✔(E2@9)
- 机制：有进展、放过线索。档位 有进展

## #10
- 想查：René Benko｜c4 c7 A
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [26168] René Benko 于 1977 年出生，满足条件 c3。（关于 René Benko；c3+；直接）
  - E2@10 [48711] 2000 年，他创立了 Immofina，后来改名为 Signa。（关于 René Benko；c4+；直接）
  - E3@10 [48711] René Benko 辍学后开始把阁楼改造成公寓。（关于 René Benko；c2+；直接）
  - E4@10 [48711] René Benko 出生于 1977 年。（关于 René Benko；c3+；直接）
  - E5@10 [92358] René Benko 创立的公司最初名为 Immofina，2006 年改名为 Signa，满足公司后来改名的条件。（关于 René Benko；c4+；直接）
  - E6@10 [92358] 该公司最初的英文名称是 Immofina，满足题目对原始名称的要求。（关于 René Benko；A+；直接）
  - E7@10 [92358] René Benko 将 Signa 集团结构化为超过一千家子公司，结构复杂，满足公司结构复杂的条件。（关于 René Benko；c5+；直接）
  - E8@10 [59447] 维也纳最高法院确认本科因腐败被定罪，判处12个月缓刑。（关于 René Benko；c7+；推断）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；E4@10 采纳；E5@10 采纳；E6@10 采纳；E7@10 采纳；E8@10 采纳；排除 René Benko（He is a person, but the question asks for the original company name.；依据 无依据；理由不成立）；排除 Signa（It is the later name of the company, not the original name being asked.；依据 条件 c4；理由成立）
- 答案链：Immofina（相连：Immofina[c1 c4 c5 c6]、René Benko[c2 c3 c7]、Signa[c4]）
- 状态：c1 ○ c2 ✔(E3@10) c3 ✔(E1@10,E4@10) c4 ✔(E1@9,E2@10,E5@10) c5 ✔(E7@10) c6 ○ c7 ✔(E8@10) A ✔(E2@9)
- 机制：有进展、追已排除。档位 有进展

## #11
- 想查：René Benko｜c7
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：无
- 答案链：Immofina（相连：Immofina[c1]、René Benko[c2 c3 c7]、Signa[c4]、Signa Group[c5 c6]）
- 状态：c1 ○ c2 ✔(E3@10) c3 ✔(E1@10,E4@10) c4 ✔(E1@9,E2@10,E5@10) c5 ✔(E7@10) c6 ○ c7 ✔(E8@10) A ✔(E2@9)
- 机制：原地打转、追已排除、重复核实。档位 冗余

