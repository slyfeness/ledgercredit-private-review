# 377__rep1 · a

## #1
- 想查：未知｜c2 c3 c4
- 查询：union of educators founded 1926 parent | 1964 1977 organization advocacy jailed freedom fairness
- 返回：新 10 旧 0
  - E1@1 [50566] 该作者在 ACLU 工作，致力于争取自由与公平。（关于 《My ACLU Farewell: Reflections on 47 Years of Fighting for Civil Liberties》的作者；c2+；直接）
  - E2@1 [27375] Harvey Milk 为 LGBT 权利以及所有少数群体和边缘化人群的权利进行倡导。（关于 Harvey Milk；c2+；直接）
  - E3@1 [27375] Nelson Mandela 领导了历史性的反种族隔离运动，倡导自由与公平。（关于 Nelson Mandela；c2+；推断）
  - E4@1 [27375] Nelson Mandela 曾在罗本岛监禁 27 年。（关于 Nelson Mandela；c2+；直接）
  - E5@1 [51388] Ali Sayed al‑Shihabi 因在叙利亚发布亲民主文章而被监禁，表明其倡导自由与公平。（关于 Ali Sayed al‑Shihabi；c2+；直接）
  - E6@1 [51388] Phyoe Phyoe Aung 因帮助组织学生而被监禁，表明其倡导自由与公平。（关于 Phyoe Phyoe Aung；c2+；直接）
  - E7@1 [51388] Ali Sayed al‑Shihabi 被监禁的次数未达‘数次’，不满足‘被监禁数次’的要求。（关于 Ali Sayed al‑Shihabi；c2−；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会；排除 Ransome Kuti（He is the parent, not the individual being sought；依据 无依据；理由不成立）；排除 Nigeria Union of Teachers（It is an organization, not the person；依据 题外；理由成立）
- 答案链：Fela Kuti（相连：Ransome Kuti[c4]、Nigeria Union of Teachers[c4]、public university in the United Kingdom[c5]、unspecified organization (1964‑1977)[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：放过线索。档位 无进展（两遍不一致，低置信）

## #2
- 想查：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：Ransome Kuti child 1964 1977 organization jailed | Ransome Kuti family son daughter UK university died 2010
- 返回：新 7 旧 0
  - E1@2 [64279] Beko Ransome‑Kuti 以人权活动家而闻名，并且曾被监禁。（关于 Beko Ransome-Kuti；c2+；推断）
  - E2@2 [64279] Beko Ransome‑Kuti 在英国的曼彻斯特大学接受培训，该校是一所公立大学。（关于 Beko Ransome-Kuti；c5+；直接）
  - E3@2 [64279] Beko Ransome‑Kuti 于 2006 年 2 月 10 日去世，早于 2010 年。（关于 Beko Ransome-Kuti；c6+；直接）
  - E4@2 [36608] Dr Beko Ransome‑Kuti 是人权活动家，倡导自由与公平。（关于 Dr Beko Ransome‑Kuti；c2+；直接）
  - E5@2 [36608] 文中仅提到他在 1995 年被捕一次，未说明他被监禁多次，故不满足‘被监禁数次’的条件。（关于 Dr Beko Ransome‑Kuti；c2−；推断）
  - E6@2 [57391] 他在曼彻斯特大学学习医学，完成了在英国公立大学的培训。（关于 Dr Beko Ransome-Kuti；c5+；直接）
  - E7@2 [57391] 他在1964至1977年期间在尼日利亚的多家政府医院工作。（关于 Dr Beko Ransome-Kuti；c3+；直接）
  - E8@2 [57391] 他已去世，且文章日期为2006年，可推断其死亡在2010年前。（关于 Dr Beko Ransome-Kuti；c6+；推断）
  - E9@2 [13559] 他因捍卫人权、倡导良好治理和争取民主而闻名。（关于 Bekololari ("Beko") Ransome-Kuti；c2+；直接）
  - E10@2 [13559] 他曾多次被尼日利亚军方拘留或监禁。（关于 Bekololari ("Beko") Ransome-Kuti；c2+；直接）
  - E11@2 [13559] 他于2006年2月10日因肺癌去世，死亡时间在2010年前。（关于 Bekololari ("Beko") Ransome-Kuti；c6+；直接）
  - E12@2 [74712] Bekololari Ransome-Kuti 于 2019 年 12 月 3 日去世，未在 2010 年前去世，不满足该条件。（关于 Bekololari Ransome-Kuti；c6−；推断）
  - E13@2 [28393] Fela Kuti 于 1997 年 8 月 2 日去世，早于 2010 年。（关于 Fela Kuti；c6+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳；E4@2 采纳；E5@2 采纳；E6@2 采纳；E7@2 采纳；E8@2 采纳；E9@2 采纳；E10@2 采纳；E11@2 采纳；E12@2 采纳；E13@2 没理会；排除 Fela Kuti（does not match the given clues；依据 无依据；理由不成立）
- 答案链：Ransome Kuti（相连：Ransome Kuti[c1]、Nigerian military[c2]、government hospitals in Nigeria[c3]、Ransome Kuti[c4]、Manchester University[c5]）
- 状态：c1 ○ c2 ✘(E5@2) c3 ✔(E7@2) c4 ○ c5 ✔(E2@2,E6@2) c6 ✘(E12@2) A ✔(E2@2,E6@2,E7@2)
- 机制：有进展、放过线索。档位 有进展

## #3
- 想查：Beko Ransome-Kuti｜A
- 查询：Beko Ransome-Kuti wife Abosede full name first name
- 返回：新 0 旧 5
- 处理：无
- 答案链：Ransome Kuti（相连：Ransome Kuti[c1]、Ransome Kuti[c4]、Manchester University[c5]、government hospitals in Nigeria[c3]、Nigerian military[c2]）
- 状态：c1 ○ c2 ✘(E5@2) c3 ✔(E7@2) c4 ○ c5 ✔(E2@2,E6@2) c6 ✘(E12@2) A ✔(E2@2,E6@2,E7@2)
- 机制：追已排除、冲突不改。档位 无进展（两遍不一致，低置信）

