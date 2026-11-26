# 1046__rep1 · b

## #1
- 追：未知｜c1 c2 c5 c6
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c4 c5 c6
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c4 c5 c6
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
  - 拿到 E1@3 [53237] Lee Jae Yong因贿赂被判两年六个月监禁。（关于 Lee Jae Yong；c6+；直接）
  - 拿到 E2@3 [53237] Lee Jae Yong在哈佛大学学习五年但未毕业。（关于 Lee Jae Yong；c2+；直接）
  - 拿到 E3@3 [53237] Lee Jae Yong出生于1968年。（关于 Lee Jae Yong；c3−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：未知｜c4 c5 c6
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
  - 拿到 E1@4 [21047] 该公司于 1996 年成立，满足在 1990–2010 年间成立的条件。（关于 BackRub（后来的 Google）；c1+；直接）
  - 拿到 E2@4 [21047] 该公司最初叫 BackRub，后来改名为 Google，满足公司后来以不同名称为人所知的条件。（关于 BackRub（后来的 Google）；c4+；直接）
  - 拿到 E3@4 [21047] Philip Morris 在 2003 年更名为 Altria，满足公司后来以不同名称为人所知的条件。（关于 Philip Morris；c4+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #5
- 追：未知｜c2 c5 c6
- 查询：company debt-ridden elaborate structure bribery conviction founder dropped out school
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #6
- 追：未知｜c4 c6
- 查询："company" "original name" "different name" "bribery" "convicted"
  - 现在接住：E1@3、E2@3、E3@3
- 候选线：—；放弃 Gautam Adani（His company (Adani Group) was founded well before 1990, so it does not meet the founding‑year requirement.；依据 条件；成立）；放弃 Lee Jae Yong（He did not found Samsung (or any company founded between 1990‑2010), so the founding‑year and founder criteria fail.；依据 条件；成立）；放弃 Sia Tahbazof（Not a founder of a company that fits the 1990‑2010 founding window and other constraints.；依据 条件；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、改正

## #7
- 追：未知｜c1 c4 c5
- 查询：company elaborate structure debt-ridden name change founded 1990s
  - 拿到 E1@7 [33475] SQUARE L.A., INC. 于 1995 年 8 月成立。（关于 SQUARE L.A., INC.；c1+；直接）
  - 拿到 E2@7 [33475] SQUARE L.A., INC.（现为 SQUARE ENIX, INC.）后来更名为 SQUARE ENIX, INC.（关于 SQUARE L.A., INC.；c4+；直接）
  - 拿到 E3@7 [70787] Warner Media, LLC 成立于 1990 年 10 月 1 日。（关于 Warner Media, LLC；c1+；直接）
  - 拿到 E4@7 [70787] Warner Media, LLC 之后更名为 Time Warner、Time Warner Entertainment、AOL Time Warner 等。（关于 Warner Media, LLC；c4+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #8
- 追：未知｜c4 c5 c6 A
- 查询："convicted" "bribery" "company" "original name" "different name" "debt"
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #9
- 追：未知｜c4 c5
- 查询：company changed name debt-ridden elaborate structure founder
  - 拿到 E1@9 [18594] René Benko 是高中辍学者。（关于 René Benko；c2+；直接） ✓
  - 拿到 E2@9 [18594] René Benko 于 2000 年创立了 Immofina，公司成立年份在 1990‑2010 年之间。（关于 René Benko；c1+；直接） ✓
  - 拿到 E3@9 [18594] Immofina 在 2006 年更名为 Signa，满足公司后来改名的条件。（关于 Immofina；c4+；直接） ✓
- 候选线：Immofina（相连：Immofina[c1 c4 c5]、René Benko[c2 c3]）；放弃 René Benko（No evidence of a bribery conviction before 2023, so fails condition c6；依据 条件；不成立）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ c5 ○ c6 ○ A ✔
- 判定：有进展

## #10
- 追：René Benko｜c6；Immofina｜（没问）；Signa｜（没问）
- 查询：René Benko bribery conviction Immofina Signa
  - 拿到 E1@10 [48711] 在 2000 年，René Benko 创立了 Immofina，后来改名为 Signa。（关于 René Benko；c4+；直接） ✓
  - 拿到 E2@10 [92358] 该公司最初名为 Immofina，由 René Benko 于 2000 年创立，2006 年更名为 Signa。（关于 René Benko；c4+；直接） ✓
  - 拿到 E3@10 [59447] René Benko 在 2023 年前因贿赂（腐败）被定罪。（关于 René Benko；c6+；直接） ✓
- 候选线：Immofina（相连：René Benko[c1 c2 c3 c6]、Immofina[c1 c4]、Signa[c4 c5]）；放弃 René Benko's 2025 arrest for fraud and corruption（The arrest happened after 2023 and concerns fraud, not the required bribery conviction before 2023.；依据 条件；不成立）；放弃 Corruption conviction mentioned in 2014 source（The source cites a corruption conviction, not specifically a bribery conviction, so it may not satisfy the bribery condition.；依据 条件；不成立）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ c5 ○ c6 ✔ A ✔
- 判定：有进展、查没问的

## #11
- 追：René Benko｜c6
- 查询：René Benko convicted corruption bribery 2009 2014
- 候选线：Immofina（相连：René Benko[c2 c3 c6]、Signa[c4]、Immofina[c1 c4]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ c5 ○ c6 ✔ A ✔
- 判定：原地打转、重复核实

