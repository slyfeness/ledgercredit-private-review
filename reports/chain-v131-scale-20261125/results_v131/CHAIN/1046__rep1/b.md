# 1046__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
- 返回：新 2 旧 3
  - E1@3 [53237] Lee Jae Yong attended Harvard for five years but did not graduate, indicating he dropped out of school。（关于 Lee Jae Yong；c2+；直接）
  - E2@3 [53237] Lee Jae Yong was born on 23 June 1968, which is before the 1970‑1990 range。（关于 Lee Jae Yong；c3−；直接）
  - E3@3 [53237] Lee Jae Yong was sentenced to two years and six months in prison for bribery。（关于 Lee Jae Yong；c6+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：Lee Jae Yong｜A
- 查询：company debt-ridden elaborate structure bribery conviction founder dropped out school
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展

## #6
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询："company" "original name" "different name" "bribery" "convicted"
- 返回：新 1 旧 4
- 处理：E3@3 现在采纳；排除 Gautam Adani（His company (Adani Group) was founded well before 1990, so it doesn't meet the 1990‑2010 founding‑year requirement.；依据 条件 c1；理由成立）；排除 Lee Jae Yong（He did not found Samsung; the company was founded in 1938, not within 1990‑2010.；依据 条件 c1；理由成立）；排除 Sia Tahbazof（The associated company does not match the required founding year window.；依据 条件 c1；理由看不出）
- 答案链：—（相连：Gautam Adani[c1]、Lee Jae Yong[c1]、Sia Tahbazof[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ✔(E3@3) A ○
- 机制：有进展、改正。档位 有进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [33475] 该公司于1998年1月1日成立，符合1990至2010年之间的要求。（关于 Square Enix Group；c1+；直接）
  - E2@7 [33475] SQUARE CO., LTD. 后来更名为 SQUARE ENIX, INC.（关于 SQUARE CO., LTD.；c4+；直接）
  - E3@7 [63403] BackRub 于 1996 年创建。（关于 BackRub；c1+；直接）
  - E4@7 [63403] BackRub 在 1998 年更名为 Google。（关于 BackRub；c4+；直接）
  - E5@7 [63403] Quantum Computer Services 在 1991 年更名为 America Online（AOL）。（关于 Quantum Computer Services；c4+；直接）
  - E6@7 [70787] Warner Media 成立于 1990 年。（关于 Warner Media；c1+；直接）
  - E7@7 [70787] Warner Media 之后更名为 Time Warner、Time Warner Entertainment、AOL Time Warner 等。（关于 Warner Media；c4+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会；E4@7 没理会；E5@7 没理会；E6@7 没理会；E7@7 没理会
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
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder
- 返回：新 3 旧 2
  - E1@9 [18594] René Benko 是高中辍学者。（关于 René Benko；c2+；直接）
  - E2@9 [18594] 2000 年他创立了 Immofina。（关于 René Benko；c1+；直接）
  - E3@9 [18594] Immofina 在 2006 年更名为 Signa。（关于 René Benko；c4+；直接）
  - E4@9 [38098] Kongo Gumi 成立于 578 年，不在 1990‑2010 年之间。（关于 Kongo Gumi；c1−；直接）
  - E5@9 [38098] Kongo Gumi 在 1990 年代后期负债约 3.43 亿美元，属于债务缠身的公司。（关于 Kongo Gumi；c5+；直接）
  - E6@9 [64547] Rolling Stone 已经摆脱债务，不再是债务缠身的公司。（关于 Rolling Stone 杂志；c5−；直接）
  - E7@9 [64547] Rolling Stone 成立于约 1967 年，未在 1990‑2010 年之间。（关于 Rolling Stone 杂志；c1−；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 采纳；E4@9 没理会；E5@9 没理会；E6@9 没理会；E7@9 没理会；排除 René Benko（No confirmed bribery conviction before 2023, which is required by condition c6.；依据 条件 c6；理由不成立）
- 答案链：Immofina（相连：Immofina[c1 c4 c5]、René Benko[c2 c3]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E3@9) c5 ○ c6 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #10
- 想查：René Benko｜c4 c6 A
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [48711] In 2000, he founded Immofina, which later became Signa.（关于 René Benko；c4+；直接）
  - E2@10 [92358] 该公司于2000年在 René Benko 创立时名为 Immofina，2006 年更名为 Signa。（关于 René Benko；c4+；直接）
  - E3@10 [59447] 维也纳最高法院确认本科因腐败（贿赂）被定罪，判处12个月缓刑。（关于 René Benko；c6+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 不信；排除 René Benko's 2025 arrest for fraud and corruption（Occurs after 2023, so does not meet the bribery‑before‑2023 requirement；依据 条件 c6；理由不成立）；排除 Corruption conviction (not explicitly bribery)（The record mentions corruption, not specifically bribery, which may not satisfy the bribery condition；依据 条件 c6；理由不成立）
- 答案链：Immofina（相连：Immofina[c1 c4]、René Benko[c2 c3 c6]、Signa Group[c5]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@9) c5 ○ c6 ○ A ○
- 机制：追已排除、重复核实、放过线索、漏采证据。档位 无进展

## #11
- 想查：René Benko｜c6 A（限定：2009 2014）
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：E3@10 现在采纳
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Immofina[c1 c4 c5]、Signa[c4]、Signa Group[c5]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@9) c5 ○ c6 ✔(E3@10) A ○
- 机制：有进展、自加限定、追已排除、改正。档位 有进展

