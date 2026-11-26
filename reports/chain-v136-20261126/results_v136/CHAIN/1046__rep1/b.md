# 1046__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company founded 1990-2010 founder dropped out school bribery conviction before 2023 debt-ridden elaborate structure
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：convicted of bribery founder company debt-ridden elaborate structure name change
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder convicted bribery before 2023
  - 拿到 E1@3 [53237] Lee Jae Yong attended Harvard for five years but did not graduate。（关于 Lee Jae Yong；c2+；直接）
  - 拿到 E2@3 [53237] Lee Jae Yong was born on 23 June 1968。（关于 Lee Jae Yong；c3−；直接）
  - 拿到 E3@3 [53237] Lee Jae Yong was sentenced to two years and six months in prison for bribery。（关于 Lee Jae Yong；c6+；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company original name changed name founder convicted bribery debt-ridden elaborate structure
  - 拿到 E1@4 [21047] Subway 最初于 1965 年以 “Pete's Super Submarines” 为名创立，后于 1968 年改名为 Subway。（关于 Subway；c4+；直接）
  - 拿到 E2@4 [21047] 该公司于 1996 年创立时原名为 BackRub，随后在 1997 年改为 Google。（关于 Google（原名 BackRub）；c4+；直接）
  - 拿到 E3@4 [21047] 2003 年，烟草公司 Philip Morris 将名称改为 Altria。（关于 Philip Morris；c4+；直接）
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
  - 现在接住：E1@3、E2@3、E3@3
- 候选线：—；放弃 Gautam Adani（His company (Adani Group) was founded well before 1990, so it does not meet the founding‑year requirement.；依据 条件；成立）；放弃 Lee Jae Yong（He did not found Samsung (or any company founded between 1990‑2010), so the founding‑year and founder criteria fail.；依据 条件；成立）；放弃 Sia Tahbazof（Not a founder of a company that fits the 1990‑2010 founding window and other constraints.；依据 条件；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、改正

## #7
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：company elaborate structure debt-ridden name change founded 1990s
  - 拿到 E1@7 [33475] SQUARE CO., LTD. 后来更名为 SQUARE ENIX, INC.（关于 SQUARE CO., LTD.；c4+；直接）
  - 拿到 E2@7 [63403] BackRub 于 1996 年创建，符合 1990‑2010 年之间的创立年份。（关于 BackRub；c1+；直接）
  - 拿到 E3@7 [63403] BackRub 在 1998 年被创始人更名为 Google，满足公司后来改名的条件。（关于 BackRub；c4+；直接）
  - 拿到 E4@7 [70787] WarnerMedia 成立于 1990 年。（关于 WarnerMedia；c1+；直接）
  - 拿到 E5@7 [70787] WarnerMedia 以前的名称包括 Time Warner、Time Warner Entertainment、AOL Time Warner 等。（关于 WarnerMedia；c4+；直接）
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
- 追：company (unspecified)｜c1 c2 c3 c4 c5 c6 A
- 查询：company changed name debt-ridden elaborate structure founder
  - 拿到 E1@9 [18594] René Benko 是高中辍学者。（关于 René Benko；c2+；直接） ✓
  - 拿到 E2@9 [18594] René Benko 于 2000 年创立了公司。（关于 René Benko；c1+；直接） ✓
  - 拿到 E3@9 [18594] 他在 2000 年创立的公司原名为 Immofina，2006 年更名为 Signa。（关于 René Benko 创立的公司；c4+；直接） ✓
- 候选线：Immofina（相连：Immofina[c1 c4 c5]、René Benko[c2 c3]）；放弃 René Benko（No evidence of a bribery conviction before 2023, so fails condition c6；依据 条件；不成立）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ✔ c5 ○ c6 ○ A ○
- 判定：有进展

## #10
- 追：René Benko｜c4 c6 A
- 查询：René Benko bribery conviction Immofina Signa
  - 拿到 E1@10 [48711] René Benko 在 1977 年出生于因斯布鲁克，辍学后开始把阁楼改造成公寓。（关于 René Benko；c2+；直接） ✓
  - 拿到 E2@10 [48711] René Benko 出生于 1977 年，符合 1970‑1990 年之间的出生年份要求。（关于 René Benko；c3+；直接） ✓
  - 拿到 E3@10 [48711] 2000 年，René Benko 创立了 Immofina，后来该公司更名为 Signa。（关于 René Benko；c4+；直接） ✓
  - 拿到 E4@10 [92358] 该公司最初名为 Immofina，2006 年改名为 Signa，由 René Benko 创立。（关于 René Benko；c4+；直接） ✓
  - 拿到 E5@10 [59447] 维也纳最高法院确认本科因腐败（贿赂）被定罪，判处12个月缓刑。（关于 René Benko；c6+；直接） ✓
- 候选线：Immofina（相连：René Benko[c1 c2 c3 c6]、Immofina[c1 c4]、Signa (later name of Immofina)[c4 c5]）；放弃 René Benko's 2025 arrest for fraud and corruption（The arrest happened after 2023 and concerns fraud, not the required bribery conviction before 2023.；依据 条件；不成立）；放弃 Corruption conviction mentioned in 2014 source（The source cites a corruption conviction, not specifically a bribery conviction, so it may not satisfy the bribery condition.；依据 条件；不成立）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ✔ A ○
- 判定：有进展、重复核实

## #11
- 追：René Benko｜c6（限定：2009 2014）
- 查询：René Benko convicted corruption bribery 2009 2014
- 候选线：Immofina（相连：René Benko[c2 c3 c6]、Signa (later name of Immofina)[c4]、Immofina[c1 c4]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ✔ c5 ○ c6 ✔ A ○
- 判定：原地打转、自加限定、重复核实

