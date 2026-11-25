# 1046__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 返回：新 5 旧 0
  - E1@1 [5273] Excite 于 1994 年成立。（关于 Excite；c1+；直接）
- 处理：E1@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜A
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
- 返回：新 2 旧 3
  - E1@3 [53237] Lee Jae Yong 在哈佛大学攻读 DBA 五年但未毕业，属于辍学。（关于 Lee Jae Yong；c2+；直接）
  - E2@3 [53237] Lee Jae Yong 因受贿被判两年六个月监禁。（关于 Lee Jae Yong；c6+；直接）
- 处理：E1@3 没理会；E2@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
- 返回：新 1 旧 4
  - E1@4 [21047] When the company began in 1996, it was originally called BackRub。（关于 Google；c1+；直接）
  - E2@4 [21047] When the company began in 1996, it was originally called BackRub。（关于 Google；c4+；直接）
- 处理：E1@4 没理会；E2@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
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
- 处理：E2@3 现在采纳；排除 Gautam Adani（His company (Adani Group) was founded well before the 1990‑2010 window, so it fails the founding‑year requirement.；依据 条件 c1；理由成立）；排除 Lee Jae Yong（He did not found Samsung (or any company founded in 1990‑2010), so he does not match the founder criterion.；依据 条件 c1；理由成立）；排除 Sia Tahbazof（The associated company does not match the required founding year range.；依据 条件 c1；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、改正。档位 有进展

## #7
- 想查：未知｜c1 c4 c5 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [33475] SQUARE L.A., INC. 于 1995 年 8 月成立。（关于 SQUARE L.A., INC.；c1+；直接）
  - E2@7 [33475] SQUARE L.A., INC.（现为 SQUARE ENIX, INC.）后来更名为 SQUARE ENIX, INC.（关于 SQUARE L.A., INC.；c4+；直接）
  - E3@7 [63403] BackRub 在 1998 年被创始人改名为 Google，满足公司后来以不同名称为人所知的条件。（关于 BackRub；c4+；直接）
  - E4@7 [70787] Warner Media, LLC 成立于 1990 年。（关于 Warner Media, LLC；c1+；直接）
  - E5@7 [70787] Warner Media, LLC 以前名为 Time Warner、Time Warner Entertainment、AOL Time Warner，后更名为 WarnerMedia。（关于 Warner Media, LLC；c4+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会；E4@7 没理会；E5@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #8
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询："convicted" "bribery" "company" "original name" "different name" "debt"
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜A
- 查询：company changed name debt-ridden elaborate structure founder
- 返回：新 3 旧 2
  - E1@9 [18594] René Benko 是高中辍学者。（关于 René Benko；c2+；直接）
  - E2@9 [18594] René Benko 于2000年创立了 Immofina。（关于 René Benko；c1+；直接）
  - E3@9 [18594] Immofina 在2006年更名为 Signa。（关于 René Benko；c4+；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 采纳；排除 René Benko（No evidence of a bribery conviction before 2023；依据 条件 c6；理由成立）
- 答案链：Immofina（相连：Immofina[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #10
- 想查：René Benko｜c4 c6
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [48711] 他于2000年创立了 Immofina，后来更名为 Signa。（关于 René Benko；c4+；直接）
  - E2@10 [92358] 该公司于2000年由 René Benko 创立，原名 Immofina，2006年更名为 Signa。（关于 René Benko；c4+；直接）
  - E3@10 [59447] 维也纳最高法院确认本科因腐败被定罪，判12个月缓刑。（关于 René Benko；c6+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；排除 Benko's 2025 arrest for fraud and corruption（The arrest occurred after 2023, so it doesn't satisfy the bribery conviction before 2023 condition；依据 条件 c6；理由不成立）；排除 Corruption conviction (not specified as bribery)（The record mentions corruption, not specifically bribery, which may not meet the bribery requirement；依据 条件 c6；理由成立）
- 答案链：Immofina（相连：René Benko[c1 c2 c3 c6]、Signa[c4]、Immofina[c1 c2 c3 c4 c5]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@9) c5 ○ c6 ✔(E3@10) A ○
- 机制：有进展、重复核实、改正。档位 有进展

## #11
- 想查：René Benko｜c6
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：无
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Immofina[c1 c4 c5]、Signa[c4]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@9) c5 ○ c6 ✔(E3@10) A ○
- 机制：原地打转、重复核实。档位 冗余

