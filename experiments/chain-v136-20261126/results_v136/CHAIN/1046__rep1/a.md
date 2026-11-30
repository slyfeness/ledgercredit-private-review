# 1046__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
  - 拿到 E1@2 [38679] Tahbazof, 72, implies his birth year is around 1951，不在 1970‑1990 范围。（关于 Sia Tahbazof；c3−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
  - 拿到 E1@3 [53237] Lee Jae Yong 在哈佛大学学习了五年但未毕业，属于辍学。（关于 Lee Jae Yong；c2+；直接）
  - 拿到 E2@3 [53237] Lee Jae Yong 出生于 1968 年，不在 1970‑1990 年之间。（关于 Lee Jae Yong；c3−；直接）
  - 拿到 E3@3 [53237] Lee Jae Yong 因受贿被判两年六个月监禁。（关于 Lee Jae Yong；c6+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
  - 拿到 E1@4 [21047] 该公司于 1996 年成立，满足在 1990–2010 年之间的条件。（关于 Google；c1+；直接）
  - 拿到 E2@4 [21047] 该公司最初叫 BackRub，后来改名为 Google，满足公司后来以不同名称为人所知的条件。（关于 Google；c4+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #5
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company debt-ridden elaborate structure bribery conviction founder dropped out school
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #6
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询："company" "original name" "different name" "bribery" "convicted"
  - 现在接住：E1@2、E1@3、E2@3、E3@3
- 候选线：—；放弃 Gautam Adani（Company was founded before the allowed time range；依据 条件；成立）；放弃 Lee Jae Yong（Did not found the company in question；依据 无依据；不成立）；放弃 Sia Tahbazof（Does not match the company founding‑year criteria；依据 条件；不成立）；放弃 Samsung（Founded before the allowed time range；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、放过线索、改正

## #7
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
  - 拿到 E1@7 [33475] SQUARE L.A., INC. 于 1995 年 8 月成立（关于 SQUARE L.A., INC.；c1+；直接）
  - 拿到 E2@7 [33475] SQUARE SOFT, INC.（现为 SQUARE ENIX, INC.）（关于 SQUARE SOFT, INC.；c4+；直接）
  - 拿到 E3@7 [33475] SQUARE ELECTRONIC ARTS L.L.C. 于 1998 年 5 月成立（关于 SQUARE ELECTRONIC ARTS L.L.C.；c1+；直接）
  - 拿到 E4@7 [63403] BackRub 于 1996 年创立。（关于 BackRub；c1+；直接）
  - 拿到 E5@7 [63403] BackRub 后来更名为 Google。（关于 BackRub；c4+；直接）
  - 拿到 E6@7 [70787] Warner Media 于 1990 年成立，符合 1990–2010 年之间的创立年份。（关于 Warner Media；c1+；直接）
  - 拿到 E7@7 [70787] Warner Media 后来改名为 Time Warner、Time Warner Entertainment、AOL Time Warner 等，符合公司后来以不同名称为人所知的条件。（关于 Warner Media；c4+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #8
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询："convicted" "bribery" "company" "original name" "different name" "debt"
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #9
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder
  - 拿到 E1@9 [18594] René Benko 是高中辍学者。（关于 René Benko；c2+；直接） ✓
  - 拿到 E2@9 [18594] René Benko 于 2000 年创立了公司。（关于 René Benko；c1+；直接） ✓
  - 拿到 E3@9 [18594] René Benko 创立的公司原名为 Immofina，2006 年更名为 Signa。（关于 René Benko；c4+；直接） ✓
- 候选线：Immofina（相连：René Benko[c2 c3]、Immofina[c1 c4 c5]）；放弃 René Benko（Bribery conviction not confirmed before 2023, which is required by condition c6.；依据 条件；成立）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ c5 ○ c6 ○ A ○
- 判定：有进展

## #10
- 追：René Benko｜c4 c6 A
- 查询：René Benko bribery conviction Immofina Signa
  - 拿到 E1@10 [48711] 他在 2000 年创立了 Immofina，后来改名为 Signa。（关于 René Benko；c4+；直接） ✓
  - 拿到 E2@10 [48711] 该公司最初的名称是 Immofina。（关于 René Benko；A+；直接） ✓
  - 拿到 E3@10 [92358] 该公司最初名为 Immofina，由 René Benko 于 2000 年创立，2006 年更名为 Signa。（关于 René Benko；c4+；直接） ✓
  - 拿到 E4@10 [59447] 维也纳最高法院确认本科因贿赂（腐败）被定罪，判处12个月缓刑。（关于 René Benko；c6+；直接） ✓
- 候选线：Immofina（相连：René Benko[c2 c3 c6]、Signa[c4]、Signa Group[c5]、Immofina[c1 c4 c5]）；放弃 René Benko's 2025 arrest for fraud and corruption（Occurs after 2023, so not a conviction before 2023；依据 条件；成立）；放弃 Corruption conviction mentioned in 2014 source（Described as corruption, not explicitly bribery, may not satisfy the bribery requirement；依据 条件；看不出）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ c5 ○ c6 ✔ A ○
- 判定：有进展、重复核实

## #11
- 追：René Benko｜c6（限定：2009 2014）
- 查询：René Benko convicted corruption bribery 2009 2014
- 候选线：Immofina（相连：René Benko[c2 c3 c6]、Immofina[c1 c4 c5]、Signa[c4]、Signa Group[c5]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ c5 ○ c6 ✔ A ○
- 判定：原地打转、自加限定、重复核实

