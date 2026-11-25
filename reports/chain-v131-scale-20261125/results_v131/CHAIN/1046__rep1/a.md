# 1046__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：company (unspecified)[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：company (unspecified)｜c1 c2 c3 c4 c5 c6 A
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
- 返回：新 2 旧 3
  - E1@2 [38679] Tahbazof 在 2023 年 72 岁，约出生于 1951 年，不在 1970‑1990 年之间。（关于 Sia Tahbazof；c3−；推断）
- 处理：E1@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
- 返回：新 2 旧 3
  - E1@3 [53237] Lee Jae Yong 在哈佛大学学习了五年但未毕业，属于辍学。（关于 Lee Jae Yong；c2+；直接）
  - E2@3 [53237] Lee Jae Yong 因受贿被判两年六个月监禁。（关于 Lee Jae Yong；c6+；直接）
  - E3@3 [53237] Lee Jae Yong 出生于 1968 年，不在 1970‑1990 年之间。（关于 Lee Jae Yong；c3−；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
- 返回：新 1 旧 4
  - E1@4 [21047] Google was founded in 1996。（关于 Google；c1+；直接）
  - E2@4 [21047] Google was originally called BackRub。（关于 Google；c4+；直接）
- 处理：E1@4 没理会；E2@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：company (unspecified)｜c1 c2 c3 c4 c5 c6 A
- 查询：company debt-ridden elaborate structure bribery conviction founder dropped out school
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询："company" "original name" "different name" "bribery" "convicted"
- 返回：新 1 旧 4
- 处理：E1@2 现在采纳；E2@3 现在采纳；排除 Gautam Adani（His company (Adani Group) was founded well before 1990, so it does not satisfy the founding‑year constraint.；依据 条件 c1；理由成立）；排除 Lee Jae Yong（He did not found Samsung (which was founded in 1938), thus fails the founder‑and‑company criteria.；依据 题外；理由不成立）；排除 Sia Tahbazof（No match to the required company founding year (1990‑2010) and other constraints.；依据 条件 c1；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、放过线索、改正。档位 有进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [33475] SQUARE L.A., INC.（现为 SQUARE ENIX, INC.）后来以不同的名称为人所知。（关于 SQUARE L.A., INC.；c4+；直接）
  - E2@7 [63403] Quantum Computer Services 在 1991 年更名为 America Online。（关于 Quantum Computer Services；c4+；直接）
  - E3@7 [63403] BackRub 在 1998 年更名为 Google。（关于 BackRub；c4+；直接）
  - E4@7 [63403] Sound of Music 在 1983 年更名为 Best Buy。（关于 Sound of Music；c4+；直接）
  - E5@7 [70787] WarnerMedia 成立于 1990 年 10 月 1 日。（关于 WarnerMedia；c1+；直接）
  - E6@7 [70787] WarnerMedia 之后以其他名称出现，如 Time Warner、AOL Time Warner 等。（关于 WarnerMedia；c4+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会；E4@7 没理会；E5@7 没理会；E6@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #8
- 想查：company (unspecified)｜c1 c2 c3 c4 c5 c6 A
- 查询："convicted" "bribery" "company" "original name" "different name" "debt"
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：company (unspecified)｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder
- 返回：新 3 旧 2
  - E1@9 [18594] René Benko 于 2000 年创立了 Immofina。（关于 René Benko；c1+；直接）
  - E2@9 [18594] Immofina 在 2006 年更名为 Signa。（关于 René Benko；c4+；直接）
  - E3@9 [18594] 截至 2023 年，Benko 的公司负债约 24 亿欧元，结构复杂。（关于 René Benko；c5+；直接）
  - E4@9 [64547] Rolling Stone 已经摆脱债务，未满足“公司债务缠身”的条件。（关于 Rolling Stone magazine；c5−；直接）
  - E5@9 [64547] Wenner Media 将在十年内首次实现无债务，未满足“公司债务缠身”的条件。（关于 Wenner Media LLC；c5−；直接）
  - E6@9 [64547] Jann Wenner 在约 50 年前（约 1967 年）创立 Rolling Stone，未满足“公司创立于 1990‑2010 年之间”的条件。（关于 Jann Wenner；c1−；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 采纳；E4@9 没理会；E5@9 没理会；E6@9 没理会；排除 René Benko（No confirmed bribery conviction before 2023, so the bribery condition (c6) is not satisfied.；依据 条件 c6；理由不成立）
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Immofina[c1 c4 c5]）
- 状态：c1 ✔(E1@9) c2 ○ c3 ○ c4 ✔(E2@9) c5 ✔(E3@9) c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #10
- 想查：René Benko｜c1 c2 c3 c4 c5 c6 A
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [26168] René Benko 出生于 1977 年 5 月 20 日，符合 1970 到 1990 年之间的出生年份。（关于 René Benko；c3+；直接）
  - E2@10 [48711] Immofina 于 2000 年成立。（关于 Immofina；c1+；直接）
  - E3@10 [48711] Immofina 后来更名为 Signa。（关于 Immofina；c4+；直接）
  - E4@10 [48711] René Benko 出生于 1977 年。（关于 René Benko；c3+；直接）
  - E5@10 [92358] René Benko 于 2000 年创立了公司，符合 1990‑2010 年之间的创立年份。（关于 René Benko；c1+；直接）
  - E6@10 [92358] 该公司最初名为 Immofina，2006 年改名为 Signa，满足公司后来改名的条件。（关于 René Benko；c4+；直接）
  - E7@10 [92358] 该公司结构复杂（由超过一千家子公司组成），且已进入破产状态，符合结构复杂且负债沉重的条件。（关于 Signa Holding；c5+；推断）
  - E8@10 [59447] 维也纳最高法院确认本科因腐败被定罪，判处12个月缓刑。（关于 René Benko；c6+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；E4@10 采纳；E5@10 采纳；E6@10 采纳；E7@10 采纳；E8@10 采纳；排除 René Benko's 2025 arrest for fraud and corruption（Occurs after 2023, so it does not satisfy the requirement of a bribery conviction before 2023；依据 条件 c6；理由不成立）；排除 Corruption conviction (not explicitly bribery)（Sources mention a corruption conviction, not specifically a bribery conviction, so it may not meet the bribery condition；依据 条件 c6；理由不成立）
- 答案链：Immofina（相连：René Benko[c2 c3 c1 c4 c5 c6]、2000[c1]、Signa[c4]、elaborate structure with over 1000 subsidiaries[c5]、bribery conviction (reported)[c6]、Immofina[c1 c4 c5]）
- 状态：c1 ✔(E1@9,E2@10,E5@10) c2 ○ c3 ✔(E1@10,E4@10) c4 ✔(E2@9,E3@10,E6@10) c5 ✔(E3@9) c6 ✔(E8@10) A ✔(E2@10,E3@10)
- 机制：有进展、追已排除、重复核实、放过线索。档位 有进展（两遍不一致，低置信）

## #11
- 想查：René Benko｜c6
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：无
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Signa[c4 c5]、2000[c1]、elaborate structure with over 1000 subsidiaries[c5]、bribery conviction (reported)[c6]、Immofina[c1 c4 c5]）
- 状态：c1 ✔(E1@9,E2@10,E5@10) c2 ○ c3 ✔(E1@10,E4@10) c4 ✔(E2@9,E3@10,E6@10) c5 ✔(E3@9) c6 ✔(E8@10) A ✔(E2@10,E3@10)
- 机制：原地打转、追已排除、重复核实。档位 冗余（两遍不一致，低置信）

