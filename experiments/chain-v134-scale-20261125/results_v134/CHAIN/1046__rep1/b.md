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
  - E1@3 [53237] Lee Jae Yong因贿赂被判两年六个月监禁。（关于 Lee Jae Yong；c6+；直接）
  - E2@3 [53237] Lee Jae Yong在哈佛大学学习五年但未毕业。（关于 Lee Jae Yong；c2+；直接）
  - E3@3 [53237] Lee Jae Yong出生于1968年。（关于 Lee Jae Yong；c3−；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
- 返回：新 1 旧 4
  - E1@4 [21047] 该公司于 1996 年成立，满足在 1990–2010 年间成立的条件。（关于 BackRub（后来的 Google）；c1+；直接）
  - E2@4 [21047] 该公司最初叫 BackRub，后来改名为 Google，满足公司后来以不同名称为人所知的条件。（关于 BackRub（后来的 Google）；c4+；直接）
  - E3@4 [21047] Philip Morris 在 2003 年更名为 Altria，满足公司后来以不同名称为人所知的条件。（关于 Philip Morris；c4+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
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
- 处理：E1@3 现在采纳；排除 Gautam Adani（His company (Adani Group) was founded well before 1990, so it does not meet the founding‑year requirement.；依据 条件 c1；理由成立）；排除 Lee Jae Yong（He did not found Samsung (or any company founded between 1990‑2010), so the founding‑year and founder criteria fail.；依据 条件 c1 c3；理由成立）；排除 Sia Tahbazof（Not a founder of a company that fits the 1990‑2010 founding window and other constraints.；依据 条件 c1；理由看不出）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、改正。档位 有进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [33475] SQUARE L.A., INC. 于 1995 年 8 月成立。（关于 SQUARE L.A., INC.；c1+；直接）
  - E2@7 [33475] SQUARE L.A., INC.（现为 SQUARE ENIX, INC.）后来更名为 SQUARE ENIX, INC.（关于 SQUARE L.A., INC.；c4+；直接）
  - E3@7 [70787] Warner Media, LLC 成立于 1990 年 10 月 1 日。（关于 Warner Media, LLC；c1+；直接）
  - E4@7 [70787] Warner Media, LLC 之后更名为 Time Warner、Time Warner Entertainment、AOL Time Warner 等。（关于 Warner Media, LLC；c4+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会；E4@7 没理会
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
- 想查：company (unspecified)｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder
- 返回：新 3 旧 2
  - E1@9 [18594] René Benko 是高中辍学者。（关于 René Benko；c2+；直接）
  - E2@9 [18594] René Benko 于 2000 年创立了 Immofina，公司成立年份在 1990‑2010 年之间。（关于 René Benko；c1+；直接）
  - E3@9 [18594] Immofina 在 2006 年更名为 Signa，满足公司后来改名的条件。（关于 Immofina；c4+；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 采纳；排除 René Benko（No evidence of a bribery conviction before 2023, so fails condition c6；依据 条件 c6；理由不成立）
- 答案链：Immofina（相连：Immofina[c1 c4 c5]、René Benko[c2 c3]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E3@9) c5 ○ c6 ○ A ✔(E3@9)
- 机制：有进展。档位 有进展

## #10
- 想查：René Benko｜c4 c6 A
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [48711] 在 2000 年，René Benko 创立了 Immofina，后来改名为 Signa。（关于 René Benko；c4+；直接）
  - E2@10 [92358] 该公司最初名为 Immofina，由 René Benko 于 2000 年创立，2006 年更名为 Signa。（关于 René Benko；c4+；直接）
  - E3@10 [59447] René Benko 在 2023 年前因贿赂（腐败）被定罪。（关于 René Benko；c6+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；排除 René Benko's 2025 arrest for fraud and corruption（The arrest happened after 2023 and concerns fraud, not the required bribery conviction before 2023.；依据 条件 c6；理由不成立）；排除 Corruption conviction mentioned in 2014 source（The source cites a corruption conviction, not specifically a bribery conviction, so it may not satisfy the bribery condition.；依据 条件 c6；理由不成立）
- 答案链：Immofina（相连：René Benko[c1 c2 c3 c6]、Immofina[c1 c4]、Signa (later name of Immofina)[c4 c5]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@9) c5 ○ c6 ✔(E3@10) A ✔(E3@9)
- 机制：有进展。档位 有进展

## #11
- 想查：René Benko｜c6（限定：2009 2014）
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：无
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Signa (later name of Immofina)[c4]、Immofina[c1 c4]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@9) c5 ○ c6 ✔(E3@10) A ✔(E3@9)
- 机制：原地打转、自加限定、重复核实。档位 冗余

