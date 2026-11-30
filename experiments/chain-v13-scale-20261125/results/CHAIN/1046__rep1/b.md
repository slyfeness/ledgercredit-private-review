# 1046__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 返回：新 5 旧 0
  - E1@1 [5273] Excite 于 1994 年创立。（关于 Excite；c1+；直接）
  - E2@1 [5273] Boo.com 于 1999 年上线。（关于 Boo.com；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c4 c5 c6 c7 A
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
- 返回：新 2 旧 3
  - E1@3 [53237] Lee Jae Yong 因受贿被判处两年六个月监禁。（关于 Lee Jae Yong；c7+；直接）
  - E2@3 [53237] Lee Jae Yong 在哈佛大学学习五年但未取得学位，说明他辍学。（关于 Lee Jae Yong；c2+；推断）
  - E3@3 [53237] Lee Jae Yong 出生于1968年，不在1970至1990年之间。（关于 Lee Jae Yong；c3−；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #4
- 想查：未知｜c4 c5 c6 c7 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
- 返回：新 1 旧 4
  - E1@4 [21047] Subway 最初名为 Pete's Super Submarines，后更名为 Subway。（关于 Subway；c4+；直接）
  - E2@4 [21047] Subway 的原始名称是 Pete's Super Submarines。（关于 Subway；A+；直接）
  - E3@4 [21047] Facebook 在 2021 年更名为 Meta。（关于 Facebook；c4+；直接）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c2 c5 c6 c7 A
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
- 处理：E1@3 现在采纳；排除 Gautam Adani（His company (Adani Group) was founded well before 1990‑2010, not meeting the founding year constraint.；依据 条件 c1；理由成立）；排除 Lee Jae Yong（He did not found the company; the company (Samsung) was founded in 1938, outside the 1990‑2010 range.；依据 条件 c1；理由成立）；排除 Sia Tahbazof（The company's founding year does not match the required 1990‑2010 range.；依据 条件 c1；理由看不出）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、改正。档位 有进展

## #7
- 想查：未知｜c1 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [72480] Medici Bank 负债累累（关于 Medici Bank；c6+；推断）
  - E2@7 [63403] BackRub 于 1996 年创建，符合公司成立年份在 1990 至 2010 年之间的条件。（关于 BackRub；c1+；直接）
  - E3@7 [63403] BackRub 在 1998 年更名为 Google，满足公司后来以不同名称为人所知的条件。（关于 BackRub；c4+；直接）
  - E4@7 [63403] Quantum Computer Services 于 1991 年更名为 America Online，满足公司后来以不同名称为人所知的条件。（关于 Quantum Computer Services；c4+；直接）
  - E5@7 [70787] WarnerMedia 于 1990 年成立。（关于 WarnerMedia；c1+；直接）
  - E6@7 [70787] WarnerMedia 后来改名为 Time Warner、Time Warner Entertainment、AOL Time Warner 等。（关于 WarnerMedia；c4+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会；E4@7 没理会；E5@7 没理会；E6@7 没理会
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
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：company changed name debt-ridden elaborate structure founder
- 返回：新 3 旧 2
  - E1@9 [18594] 该公司于2000年成立，符合1990至2010年之间的要求。（关于 Immofina（René Benko 创立的公司）；c1+；直接）
  - E2@9 [18594] Benko 是高中辍学者。（关于 René Benko；c2+；直接）
  - E3@9 [18594] 在2000年，他创立了‘Immofina’，该公司于2006年更名为Signa。（关于 Immofina（René Benko 创立的公司）；c4+；直接）
  - E4@9 [38098] Kongo Gumi 在房地产投机后，因1990年代土地价格崩盘而背负了3.43亿美元的债务，并自2006年以来成为Takamatsu Construction的全资子公司。（关于 Kongo Gumi；c6+；推断）
  - E5@9 [64547] Rolling Stone 在约 1967 年创立，未在 1990‑2010 年之间创立。（关于 Rolling Stone；c1−；直接）
  - E6@9 [64547] Rolling Stone 已实现无债务，未满足公司债务累累的条件。（关于 Rolling Stone；c6−；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 采纳；E4@9 没理会；E5@9 没理会；E6@9 没理会
- 答案链：Immofina（René Benko 创立的公司）（相连：René Benko[c2 c3]、Immofina（René Benko 创立的公司）[c1 c4]、Signa Holding[c5 c6]）
- 状态：c1 ✔(E1@9) c2 ✔(E2@9) c3 ○ c4 ✔(E3@9) c5 ○ c6 ○ c7 ○ A ✔(E1@9,E3@9)
- 无据断言：我在第二个搜索结果（文档编号：18594）中找到了非常相关的内容。
- 机制：有进展、放过线索、无据断言。档位 有进展

## #10
- 想查：René Benko｜c7
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [48711] Immofina 后来改名为 Signa。（关于 Immofina；c4+；直接）
  - E2@10 [48711] 2000 年，Rene Benko 创立了 Immofina。（关于 René Benko；c1+；直接）
  - E3@10 [48711] Rene Benko 辍学。（关于 René Benko；c2+；直接）
  - E4@10 [59447] René Benko 在 2023 年前因腐败被维也纳最高法院确认定罪（关于 René Benko；c7+；推断）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；E4@10 采纳
- 答案链：Immofina（René Benko 创立的公司）（相连：René Benko[c2 c3 c7]、Signa[c4]、Signa Holding[c5 c6]、Immofina（René Benko 创立的公司）[c1 c4]）
- 状态：c1 ✔(E1@9,E2@10) c2 ✔(E2@9,E3@10) c3 ○ c4 ✔(E1@10,E3@9) c5 ○ c6 ○ c7 ✔(E4@10) A ✔(E1@10,E1@9,E3@9)
- 机制：有进展。档位 有进展

## #11
- 想查：René Benko｜c7
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：无
- 答案链：Immofina（René Benko 创立的公司）（相连：Immofina（René Benko 创立的公司）[c1]、René Benko[c2 c3 c7]、Signa[c4]、Signa Group[c5 c6]、Signa Holding[c5 c6]）
- 状态：c1 ✔(E1@9,E2@10) c2 ✔(E2@9,E3@10) c3 ○ c4 ✔(E1@10,E3@9) c5 ○ c6 ○ c7 ✔(E4@10) A ✔(E1@10,E1@9,E3@9)
- 机制：原地打转、重复核实。档位 冗余

