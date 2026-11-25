# 377__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：union of educators founded 1926 parent | 1964 1977 organization advocacy jailed freedom fairness
- 返回：新 10 旧 0
  - E1@1 [31233] Ransome Kuti 于 1926 年创立了伊杰布学校校长协会（AHIS），属于教育者联盟。（关于 Ransome Kuti；c4+；直接）
- 处理：E1@1 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #2
- 想查：Ransome Kuti child (potential candidate)｜c1 c2 c3 c4 c5 c6 A
- 查询：Ransome Kuti child 1964 1977 organization jailed | Ransome Kuti family son daughter UK university died 2010
- 返回：新 7 旧 0
  - E1@2 [64279] Ransome‑Kuti 曾被监禁。（关于 Beko Ransome‑Kuti；c2+；直接）
  - E2@2 [64279] Ransome‑Kuti 在曼彻斯特大学学习并成为医生。（关于 Beko Ransome‑Kuti；c5+；直接）
  - E3@2 [64279] Beko Ransome‑Kuti 于 2006 年 2 月 10 日去世。（关于 Beko Ransome‑Kuti；c6+；直接）
  - E4@2 [36608] Dr Beko Ransome‑Kuti 因人权活动被逮捕，符合其因倡导自由公平而被监禁的条件。（关于 Dr Beko Ransome-Kuti；c2+；直接）
  - E5@2 [36608] 据报道，他可能因秘密审判被判终身监禁，进一步表明其曾被监禁。（关于 Dr Beko Ransome-Kuti；c2+；推断）
  - E6@2 [36608] AI 将 Dr Ransome‑Kuti 视为良心犯，说明他因争取自由公平而被监禁。（关于 Dr Beko Ransome-Kuti；c2+；直接）
  - E7@2 [57391] 从 1964 年到 1977 年，他在尼日利亚的几家政府医院工作。（关于 Dr Beko Ransome-Kuti；c3+；直接）
  - E8@2 [57391] 在阿贝奥库塔文法学校之后，他先在考文垂技术学院学习一年，随后在曼彻斯特大学学习医学。（关于 Dr Beko Ransome-Kuti；c5+；直接）
  - E9@2 [57391] Dr Beko Ransome‑Kuti 已因肺癌去世，享年 65 岁。（关于 Dr Beko Ransome-Kuti；c6+；直接）
  - E10@2 [13559] Bekololari (“Beko”) Ransome‑Kuti 于 2006 年 2 月 10 日因肺癌去世，符合在 2010 年前死亡的条件。（关于 Bekololari ("Beko") Ransome-Kuti；c6+；直接）
  - E11@2 [13559] Bekololari (“Beko”) Ransome‑Kuti 被描述为人权捍卫者、自由与公平的倡导者，并多次被军方监禁。（关于 Bekololari ("Beko") Ransome-Kuti；c2+；直接）
  - E12@2 [13559] 他曾被尼日利亚军方多次拘留或监禁。（关于 Bekololari ("Beko") Ransome-Kuti；c2+；直接）
  - E13@2 [87968] 他在1995年因被指企图推翻政府而被判终身监禁。（关于 Dr Beko Ransome-Kuti；c2+；直接）
  - E14@2 [74712] Abosede Folasade Ransome‑Kuti 是 Dr. Bekololari Ransome‑Kuti 的妻子（关于 Abosede Folasade Ransome-Kuti；A+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳；E4@2 采纳；E5@2 没理会；E6@2 没理会；E7@2 采纳；E8@2 采纳；E9@2 没理会；E10@2 采纳；E11@2 采纳；E12@2 采纳；E13@2 没理会；E14@2 采纳；排除 Funmilayo Ransome-Kuti（She is the mother, not the wife being asked for.；依据 题外；理由不成立）；排除 Oludotun Ransome-Kuti（He is the father, not the wife.；依据 无依据；理由不成立）；排除 Beko Ransome-Kuti（He is the subject person, not the wife whose legal first name is required.；依据 无依据；理由成立）
- 答案链：Abosede（相连：Ransome Kuti[A]、Ransome Kuti[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ✔(E11@2,E12@2,E1@2,E4@2) c3 ✔(E7@2) c4 ✔(E1@1) c5 ✔(E2@2,E8@2) c6 ✔(E10@2,E3@2) A ○
- 机制：有进展、重复核实、放过线索、漏采证据。档位 有进展（两遍不一致，低置信）

## #3
- 想查：Beko Ransome-Kuti｜A
- 查询：Beko Ransome-Kuti wife Abosede full name first name
- 返回：新 0 旧 5
- 处理：E9@2 现在采纳；排除 Funmilayo Ransome‑Kuti（被误当作兄妹，但实际上是其母亲，不符合‘兄妹在 21 世纪前因长期疾病去世’的条件；依据 条件 c1；理由不成立）
- 答案链：Abosede（相连：Ransome Kuti[A]、Ransome Kuti[c1 c2 c3 c4 c5 c6]）
- 状态：c1 ○ c2 ✔(E11@2,E12@2,E1@2,E4@2) c3 ✔(E7@2) c4 ✔(E1@1) c5 ✔(E2@2,E8@2) c6 ✔(E10@2,E3@2,E9@2) A ○
- 机制：原地打转、重复核实、改正。档位 冗余（两遍不一致，低置信）

