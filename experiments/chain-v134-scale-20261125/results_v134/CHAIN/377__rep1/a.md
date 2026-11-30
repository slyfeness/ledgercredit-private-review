# 377__rep1 · a

## #1
- 想查：未知｜c3 c4
- 查询：union of educators founded 1926 parent | 1964 1977 organization advocacy jailed freedom fairness
- 返回：新 10 旧 0
- 处理：排除 Rev. I.O. Ransome‑Kuti（He is the parent who founded the union, not the target individual.；依据 条件 c4；理由成立）；排除 Nigeria Union of Teachers（It is the organization founded in 1926, not the person being sought.；依据 条件 c4；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：—。档位 无进展（两遍不一致，低置信）

## #2
- 想查：Fela Kuti｜c2 c3 c4 c5 c6 A
- 查询：Ransome Kuti child 1964 1977 organization jailed | Ransome Kuti family son daughter UK university died 2010
- 返回：新 7 旧 0
  - E1@2 [64279] Fela Kuti 是一位音乐家和活动家，倡导自由与公平。（关于 Fela Kuti；c2+；直接）
  - E2@2 [64279] 1984 年，Fela Kuti 被逮捕并被判处 10 年监禁。（关于 Fela Kuti；c2+；直接）
  - E3@2 [57391] 他在 1964 年至 1977 年间在尼日利亚的几家政府医院工作。（关于 Dr Beko Ransome‑Kuti；c3+；直接）
  - E4@2 [57391] 他创立了尼日利亚教师联盟。（关于 Rev Oladotun Ransome‑Kuti；c4+；推断）
  - E5@2 [57391] 他在英国曼彻斯特大学学习医学。（关于 Dr Beko Ransome‑Kuti；c5+；直接）
  - E6@2 [13559] 他曾被尼日利亚军方多次拘留或监禁，仍坚持争取民主与问责。（关于 Bekololari ("Beko") Ransome‑Kuti；c2+；直接）
  - E7@2 [13559] 他于 2006 年 2 月 10 日因肺癌去世，早于 2010 年。（关于 Bekololari ("Beko") Ransome‑Kuti；c6+；直接）
  - E8@2 [74712] Bekololari Ransome‑Kuti 的妻子名叫 Abosede Folasade（关于 Bekololari Ransome‑Kuti；A+；直接）
  - E9@2 [28393] Fela Kuti 于 1997 年 8 月 2 日去世，早于 2010 年。（关于 Fela Kuti；c6+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 采纳；E4@2 采纳；E5@2 采纳；E6@2 采纳；E7@2 采纳；E8@2 采纳；E9@2 没理会
- 答案链：Dr Beko Ransome‑Kuti（相连：Funmilayo Ransome-Kuti[c1]、Nigerian military[c2]、government hospitals in Nigeria[c3]、Oludotun Ransome-Kuti[c4]、Nigeria Union of Teachers[c4]、Manchester University[c5]、Abosede Ransome-Kuti[A]）
- 状态：c1 ○ c2 ○ c3 ✔(E3@2) c4 ○ c5 ✔(E5@2) c6 ○ A ✔(E3@2,E5@2)
- 机制：有进展、放过线索。档位 有进展（两遍不一致，低置信）

## #3
- 想查：Beko Ransome-Kuti｜A
- 查询：Beko Ransome-Kuti wife Abosede full name first name
- 返回：新 0 旧 5
- 处理：无
- 答案链：Abosede Ransome-Kuti（相连：Funmilayo Ransome-Kuti[c1]、government hospitals in Nigeria[c3]、Rev. I.O. Ransome‑Kuti[c4]、Nigeria Union of Teachers[c4]、Manchester University[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ✔(E4@2) c5 ○ c6 ○ A ○
- 机制：—。档位 无进展（两遍不一致，低置信）

