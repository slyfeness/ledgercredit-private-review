# 377__rep1 · b

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：union of educators founded 1926 parent | 1964 1977 organization advocacy jailed freedom fairness
- 候选线：Fela Kuti（相连：Nigeria Union of Teachers[c4]、Ransome Kuti[c4]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：—

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Ransome Kuti child 1964 1977 organization jailed | Ransome Kuti family son daughter UK university died 2010
  - 拿到 E1@2 [64279] Beko Ransome‑Kuti 曾被监禁，且以人权活动家身份倡导自由与公平。（关于 Beko Ransome‑Kuti；c2+；直接） ✓
  - 拿到 E2@2 [64279] Beko Ransome‑Kuti 在英国曼彻斯特大学完成医学培训。（关于 Beko Ransome‑Kuti；c5+；直接） ✓
  - 拿到 E3@2 [64279] Beko Ransome‑Kuti 于2006年2月10日去世，早于2010年。（关于 Beko Ransome‑Kuti；c6+；直接） ✓
  - 拿到 E4@2 [87968] Dr Beko Ransome‑Kuti 于 1995 年被判终身监禁，表明他曾被监禁。（关于 Dr Beko Ransome‑Kuti；c2+；直接） ✓
  - 拿到 E5@2 [74712] Abosede Folasade Ransome‑Kuti 是题目中那位人物的妻子。（关于 Abosede Folasade Ransome‑Kuti；A+；直接） ✓
  - 拿到 E6@2 [28393] Fela Kuti 于 1997 年去世，早于 2010 年。（关于 Fela Kuti；c6+；直接）
- 候选线：Abosede（相连：Ransome Kuti[c1]、Ransome Kuti[c2 c3 c5 c6]、government hospitals in Nigeria[c3]、Ransome Kuti[c4]、Manchester University[c5]、Ransome Kuti[A]）；放弃 Fela Kuti（Does not match the given clues such as work period 1964‑1977 and parent founding a teachers union；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ c6 ✔ A ○
- 判定：有进展、放过线索

## #3
- 追：Beko Ransome-Kuti｜A
- 查询：Beko Ransome-Kuti wife Abosede full name first name
  - 现在接住：E6@2
- 候选线：Abosede（相连：Ransome Kuti[A]、Manchester University[c5]）；放弃 Funmilayo Ransome‑Kuti（She is his mother, not a sibling, so does not satisfy the sibling‑death clue；依据 条件；成立）；放弃 government hospitals in Nigeria（Mentioned as the place of work but is too generic and does not identify the specific organization required by clue c3；依据 条件；成立）
- 条件：c1 ○ c2 ✔ c3 ○ c4 ○ c5 ✔ c6 ✔ A ○
- 判定：有进展、重复核实、改正

