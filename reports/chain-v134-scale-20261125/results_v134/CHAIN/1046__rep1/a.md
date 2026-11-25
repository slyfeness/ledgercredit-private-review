# 1046__rep1 · a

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
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
- 返回：新 1 旧 4
  - E1@4 [21047] 当公司于 1996 年成立时，最初叫 BackRub，后来改名为 Google。（关于 Google；c4+；直接）
  - E2@4 [21047] 公司于 1996 年成立，落在 1990‑2010 年区间内。（关于 Google；c1+；直接）
  - E3@4 [21047] Subway 于 1965 年成立，不在 1990‑2010 年区间内。（关于 Subway；c1−；直接）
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
- 处理：排除 Gautam Adani（Company was founded before the allowed time range；依据 条件 c1；理由成立）；排除 Lee Jae Yong（Did not found the company in question；依据 无依据；理由不成立）；排除 Sia Tahbazof（Does not match the company founding‑year criteria；依据 条件 c1；理由不成立）；排除 Samsung（Founded before the allowed time range；依据 条件 c1；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [33475] SQUARE SOFT, INC. 现在称为 SQUARE ENIX, INC。（关于 SQUARE SOFT, INC.；c4+；直接）
  - E2@7 [33475] SQUARE L.A., INC. 现在称为 SQUARE ENIX, INC。（关于 SQUARE L.A., INC.；c4+；直接）
  - E3@7 [33475] SQUARE EUROPE LTD. 现在称为 SQUARE ENIX, LTD。（关于 SQUARE EUROPE LTD.；c4+；直接）
  - E4@7 [63403] BackRub 于 1996 年创立，符合 1990–2010 年之间的要求。（关于 BackRub；c1+；直接）
  - E5@7 [63403] BackRub 在 1998 年更名为 Google，满足后改名的条件。（关于 BackRub；c4+；直接）
  - E6@7 [70787] Warner Media, LLC 成立于 1990 年 1 月 10 日。（关于 Warner Media, LLC；c1+；直接）
  - E7@7 [70787] Warner Media, LLC 曾用名 Time Warner（1990–1992、2003–2018）等。（关于 Warner Media, LLC；c4+；直接）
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
  - E1@9 [18594] René Benko 是一名高中辍学者。（关于 René Benko；c2+；直接）
  - E2@9 [18594] 他在 2000 年创立了 Immofina。（关于 René Benko；c1+；直接）
  - E3@9 [18594] Immofina 在 2006 年更名为 Signa。（关于 Immofina；c4+；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 采纳；排除 René Benko（Bribery conviction not confirmed before 2023, which is required by condition c6.；依据 条件 c6；理由成立）
- 答案链：Immofina（相连：René Benko[c2 c3]、Immofina[c1 c4 c5]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E3@9) c5 ○ c6 ○ A ✔(E3@9)
- 机制：有进展。档位 有进展

## #10
- 想查：René Benko｜c4 c6 A
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [26168] Signa Holding later appears as SIGNA Group, indicating a name change.（关于 René Benko；c4+；推断）
  - E2@10 [48711] 他在2000年创立了Immofina，后来改名为Signa。（关于 René Benko；c4+；直接）
  - E3@10 [92358] 该公司最初名为 Immofina，由 René Benko 于 2000 年创立，2006 年更名为 Signa。（关于 René Benko；c4+；直接）
  - E4@10 [59447] 维也纳最高法院确认本科因腐败（贿赂）被定罪，满足了被定罪的条件。（关于 René Benko；c6+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；E4@10 采纳；排除 René Benko's 2025 arrest for fraud and corruption（Occurs after 2023, so not a conviction before 2023；依据 条件 c6；理由成立）；排除 Corruption conviction mentioned in 2014 source（Described as corruption, not explicitly bribery, may not satisfy the bribery requirement；依据 条件 c6；理由看不出）
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Signa[c4]、Signa Group[c5]、Immofina[c1 c4 c5]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@10,E3@9) c5 ○ c6 ✔(E4@10) A ✔(E3@9)
- 机制：有进展。档位 有进展

## #11
- 想查：René Benko｜c6（限定：2009 2014）
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：无
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Immofina[c1 c4 c5]、Signa[c4]、Signa Group[c5]）
- 状态：c1 ✔(E2@9) c2 ✔(E1@9) c3 ○ c4 ✔(E1@10,E2@10,E3@10,E3@9) c5 ○ c6 ✔(E4@10) A ✔(E3@9)
- 机制：原地打转、自加限定、重复核实。档位 冗余

