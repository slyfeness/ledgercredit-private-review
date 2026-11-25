# 377__rep1 · a

## #1
- 想查：未知｜c3 c4 A
- 查询：union of educators founded 1926 parent | 1964 1977 organization advocacy jailed freedom fairness
- 返回：新 10 旧 0
- 处理：排除 Ransome Kuti（He is the parent who founded the union, not the individual being sought.；依据 条件 c4；理由看不出）；排除 Nigeria Union of Teachers（It is an organization, not the person the question is about.；依据 无依据；理由成立）
- 答案链：Fela Kuti（相连：Ransome Kuti[c4]、Nigeria Union of Teachers[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展（两遍不一致，低置信）

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Ransome Kuti child 1964 1977 organization jailed | Ransome Kuti family son daughter UK university died 2010
- 返回：新 7 旧 0
  - E1@2 [64279] Beko Ransome‑Kuti 是人权活动家，并且曾被监禁。（关于 Beko Ransome‑Kuti；c2+；直接）
  - E2@2 [64279] 他在英国曼彻斯特大学接受培训并成为医生。（关于 Beko Ransome‑Kuti；c5+；直接）
  - E3@2 [64279] Bekolari Ransome‑Kuti 于 2006 年 2 月 10 日去世。（关于 Beko Ransome‑Kuti；c6+；直接）
  - E4@2 [36608] 文中指出 Dr Beko Ransome‑Kuti 于 1995 年被逮捕，属于被监禁的情况，符合其因倡导自由与公平而多次入狱的条件。（关于 Dr Beko Ransome‑Kuti；c2+；直接）
  - E5@2 [57391] 从 1964 年到 1977 年，他在尼日利亚的几家政府医院工作。（关于 Dr Beko Ransome-Kuti；c3+；直接）
  - E6@2 [57391] 他在曼彻斯特大学学习医学。（关于 Dr Beko Ransome-Kuti；c5+；直接）
  - E7@2 [57391] 他的父亲创立了尼日利亚教师联盟。（关于 Dr Beko Ransome-Kuti；c4+；推断）
  - E8@2 [13559] Beko Ransome‑Kuti 于 2006 年 2 月 10 日去世，早于 2010 年。（关于 Beko Ransome‑Kuti；c6+；直接）
  - E9@2 [13559] Beko Ransome‑Kuti 是人权捍卫者、民主倡导者，并曾多次被军方拘禁入狱。（关于 Beko Ransome‑Kuti；c2+；直接）
  - E10@2 [87968] Dr Beko Ransome‑Kuti 于 1995 年被判终身监禁。（关于 Dr Beko Ransome‑Kuti；c2+；直接）
  - E11@2 [74712] Abosede Folasade Ransome‑Kuti 是该人的妻子（关于 Abosede Ransome‑Kuti；A+；直接）
  - E12@2 [28393] Fela Kuti 于 1997 年 8 月 2 日去世，早于 2010 年。（关于 Fela Kuti；c6+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳；E4@2 没理会；E5@2 采纳；E6@2 采纳；E7@2 采纳；E8@2 采纳；E9@2 采纳；E10@2 没理会；E11@2 采纳；E12@2 没理会；排除 Funmilayo Ransome-Kuti（She is his mother, not a sibling, so does not satisfy the sibling‑death clue (c1).；依据 条件 c1；理由成立）；排除 government hospitals in Nigeria（They are not the specific organization required by clue c3.；依据 条件 c3；理由不成立）
- 答案链：Ransome Kuti（相连：Ransome Kuti[c1]、Ransome Kuti[c4]、Manchester University[c5]、government hospitals in Nigeria[c3]）
- 状态：c1 ○ c2 ✔(E1@2,E9@2) c3 ✔(E5@2) c4 ✔(E7@2) c5 ✔(E2@2,E6@2) c6 ✔(E3@2,E8@2) A ✔(E11@2)
- 机制：有进展、放过线索、漏采证据。档位 有进展

## #3
- 想查：Beko Ransome-Kuti｜A
- 查询：Beko Ransome-Kuti wife Abosede full name first name
- 返回：新 0 旧 5
- 处理：排除 Funmilayo Ransome-Kuti（She is his mother, not his sibling as required by clue c1；依据 条件 c1；理由不成立）
- 答案链：Ransome Kuti（相连：Ransome Kuti[c1]、government hospitals in Nigeria[c3]、Ransome Kuti[c4]、Manchester University[c5]、Ransome Kuti[A]）
- 状态：c1 ○ c2 ✔(E1@2,E9@2) c3 ✔(E5@2) c4 ✔(E7@2) c5 ✔(E2@2,E6@2) c6 ✔(E3@2,E8@2) A ✔(E11@2)
- 机制：追已排除、重复核实。档位 冗余（两遍不一致，低置信）

