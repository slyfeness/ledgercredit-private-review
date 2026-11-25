# 1046__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 返回：新 5 旧 0
  - E1@1 [5273] Excite 于 1994 年成立（关于 Excite（或 eXcite）；c1+；直接）
  - E2@1 [5273] Boo.com 于 1999 年推出（关于 Boo.com；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会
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
  - E1@4 [21047] Subway 最初于 1965 年以 Pete's Super Submarines 为名创立，后改名为 Subway。（关于 Subway；c4+；直接）
  - E2@4 [21047] 该公司于 1996 年成立时原名 BackRub，随后改为 Google。（关于 Google；c4+；直接）
  - E3@4 [21047] 2003 年，烟草公司 Philip Morris 将名称改为 Altria。（关于 Philip Morris；c4+；直接）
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
- 想查：未知｜c4 c5 c6 A
- 查询："company" "original name" "different name" "bribery" "convicted"
- 返回：新 1 旧 4
- 处理：排除 Gautam Adani（His company (Adani Group) was founded well before 1990‑2010, violating the founding‑year requirement.；依据 条件 c1；理由成立）；排除 Lee Jae Yong（He did not found Samsung (the company was founded in 1938), so it does not meet the founding‑year constraint.；依据 条件 c1；理由成立）；排除 Sia Tahbazof（The associated company does not match the required founding year window.；依据 条件 c1；理由看不出）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #7
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
- 返回：新 4 旧 1
  - E1@7 [33475] SQUARE SOFT, INC.（现称为 SQUARE ENIX, INC.）后来以不同的名称为人所知。（关于 SQUARE SOFT, INC.；c4+；直接）
  - E2@7 [70787] 该公司成立于1990年10月1日。（关于 WarnerMedia；c1+；直接）
  - E3@7 [70787] 该公司曾用名包括Time Warner、Time Warner Entertainment和AOL Time Warner。（关于 WarnerMedia；c4+；直接）
- 处理：E1@7 没理会；E2@7 没理会；E3@7 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #8
- 想查：未知｜c4 c5 c6 A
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
  - E1@9 [18594] René Benko 是高中辍学者，随后创办了公司。（关于 René Benko；c2+；直接）
  - E2@9 [18594] 他于2000年创立了 Immofina，2006年更名为 Signa。（关于 René Benko；c4+；直接）
  - E3@9 [18594] Signa Holding 的债务约为24亿欧元，且在持续增加。（关于 René Benko；c5+；直接）
- 处理：E1@9 采纳；E2@9 采纳；E3@9 采纳
- 答案链：Immofina（相连：René Benko[c2 c3]、Immofina[c1 c4 c5]、Signa[c4]）
- 状态：c1 ○ c2 ✔(E1@9) c3 ○ c4 ✔(E2@9) c5 ✔(E3@9) c6 ○ A ○
- 机制：有进展。档位 有进展

## #10
- 想查：René Benko｜c6 A
- 查询：René Benko bribery conviction Immofina Signa
- 返回：新 4 旧 1
  - E1@10 [48711] Rene Benko 在 1977 年出生于因斯布鲁克，辍学后开始将阁楼改造成公寓。（关于 René Benko；c2+；直接）
  - E2@10 [48711] Rene Benko 出生于 1977 年，符合 1970‑1990 年之间的出生年份要求。（关于 René Benko；c3+；直接）
  - E3@10 [48711] 2000 年，Rene Benko 创立了 Immofina，随后该公司更名为 Signa。（关于 René Benko；c4+；直接）
  - E4@10 [92358] 该公司于 2000 年在 René Benko 创立时名为 Immofina，2006 年改名为 Signa。（关于 René Benko；c4+；直接）
  - E5@10 [59447] 维也纳最高法院确认本科的腐败定罪，判处12个月缓刑。（关于 René Benko；c6+；直接）
- 处理：E1@10 采纳；E2@10 采纳；E3@10 采纳；E4@10 采纳；E5@10 采纳；排除 René Benko's 2025 arrest for fraud and corruption（Occurs after 2023, so it cannot satisfy the requirement of a bribery conviction before 2023.；依据 条件 c6；理由不成立）；排除 Benko's corruption conviction (not specifically bribery)（The record mentions corruption rather than bribery, which may not meet the bribery‑conviction condition.；依据 条件 c6；理由不成立）
- 答案链：Immofina（相连：René Benko[c1 c2 c3 c6]、Immofina[c1 c4 c5]、Signa[c4]）
- 状态：c1 ○ c2 ✔(E1@10,E1@9) c3 ✔(E2@10) c4 ✔(E2@9,E3@10,E4@10) c5 ✔(E3@9) c6 ✔(E5@10) A ○
- 机制：有进展。档位 有进展

## #11
- 想查：René Benko｜c6
- 查询：René Benko convicted corruption bribery 2009 2014
- 返回：新 1 旧 4
- 处理：无
- 答案链：Immofina（相连：René Benko[c2 c3 c6]、Immofina[c1 c4 c5]、Signa[c4]）
- 状态：c1 ○ c2 ✔(E1@10,E1@9) c3 ✔(E2@10) c4 ✔(E2@9,E3@10,E4@10) c5 ✔(E3@9) c6 ✔(E5@10) A ○
- 机制：原地打转、重复核实。档位 冗余

