# 228__rep1 · a

## #1
- 想查：未知｜A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [70944] Nexon 于 2005 年发布了《Dungeon Fighter Online》，该游戏截至 2023 年仍是收入最高的游戏之一。（关于 Nexon；c2+；直接）
  - E2@1 [18845] In June 1997, Ding founded NetEase in Guangzhou with just three employees.（关于 William Ding；c1+；直接）
  - E3@1 [18845] But the 47-year-old, who is married but without children, had to slowly work his way up to the top by working hard and smart.（关于 William Ding；c4+；直接）
  - E4@1 [18845] After earning a degree in communication technology from the University of Electronic Science and Technology of China, Ding started working in a local state department in Ningbo as an engineer.（关于 William Ding；c3+；推断）
  - E5@1 [81160] The University also began to build a new campus to house the growing number of students and classrooms.（关于 University of Advancing Technology；c7+；直接）
  - E6@1 [16817] David Baszucki 是 Roblox 公司的创始人。（关于 David Baszucki；c1+；直接）
  - E7@1 [16817] Nolan Bushnell 是 Atari 公司的创始人。（关于 Nolan Bushnell；c1+；直接）
  - E8@1 [16817] Jack Friedman 是 Jakks Pacific、LJN 和 THQ 的创始人。（关于 Jack Friedman；c1+；直接）
  - E9@1 [66015] The Thomas and Dorothy Leavey Foundation made a $30 million gift to Santa Clara University to help build the Sobrato Campus for Discovery and Innovation.（关于 Thomas and Dorothy Leavey；c5+；直接）
  - E10@1 [66015] The Sobrato Campus for Discovery and Innovation is part of Santa Clara University.（关于 Sobrato Campus for Discovery and Innovation；c7+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 采纳；E4@1 采纳；E5@1 没理会；E6@1 没理会；E7@1 没理会；E8@1 没理会；E9@1 没理会；E10@1 采纳；排除 Ding Lei (William Ding)（His alma mater’s founding date was unclear, making it doubtful to satisfy the university‑founding‑date condition (c3).；依据 条件 c3；理由不成立）；排除 John A. Sobrato（He is not a video‑game company founder, so he fails the founder condition (c1).；依据 条件 c1；理由成立）；排除 Susan Sobrato（She is not a video‑game company founder, so she fails the founder condition (c1).；依据 条件 c1；理由成立）；排除 Nexon（It is a company, not a person, thus does not meet the founder condition (c1).；依据 条件 c1；理由成立）
- 答案链：Santa Clara University（相连：Sobrato Campus for Discovery and Innovation[c5 c6 c7]、John A. Sobrato[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E10@1) A ○
- 机制：有进展。档位 有进展

## #2
- 想查：William Ding｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
- 处理：排除 Santa Clara University（No evidence that Ding Lei’s donation was made to this university, so it does not satisfy the building‑gift condition.；依据 条件 c5；理由看不出）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c1 c3 c4 c5]、NetEase[c2]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：重复核实、放过正确线索、改正。档位 无进展

## #3
- 想查：Ding Lei｜c2 c3 c5 c6 A
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [13170] NetEase的在线游戏部门在2001年发布了《Fantasy Westward Journey》，该游戏截至2019年是收入最高的游戏之一。（关于 NetEase；c2+；推断）
- 处理：E1@3 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c3]、NetEase[c2]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ○ c2 ✔(E1@3) c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：William Ding｜c5 c6 c7 A
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
- 处理：排除 William Ding (Ding Lei)（No specific information found about him making a building gift；依据 无依据；理由不成立）
- 答案链：University of Electronic Science and Technology of China（相连：University of Electronic Science and Technology of China[c3 c7]、William Ding[c1 c3 c4 c5 c6 c7]、Ding Lei (William Ding)[c3]、NetEase[c2]、Fantasy Westward Journey[c2]）
- 状态：c1 ✔(E2@1) c2 ✔(E1@3) c3 ✔(E4@1) c4 ✔(E3@1) c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：William Ding｜c5 c6 c7 A
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：排除 Charles Chen Yidan（His alma mater Shenzhen University was founded in 1983, which is outside the required 1930‑1970 range.；依据 条件 c3；理由成立）；排除 Shenzhen University（Founded in 1983, which does not meet the 1930‑1970 founding‑year requirement.；依据 条件 c3；理由成立）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c1 c2 c3 c4 c5 c6 c7]、Fantasy Westward Journey[c2]、NetEase[c1 c2]、University of Electronic Science and Technology of China[c3]、William Ding[c1 c3 c4 c5 c6 c7]）
- 状态：c1 ✔(E2@1) c2 ✔(E1@3) c3 ✔(E4@1) c4 ✔(E3@1) c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：Ding Lei｜c5 c6 c7 A（限定：Chinese）
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
- 处理：排除 Jen-Hsun Huang（His company's division did not release a top‑earning online video game between 2000‑2010.；依据 条件 c2；理由成立）；排除 NVIDIA（The company does not have an online video‑games division and does not publish games.；依据 条件 c2；理由成立）；排除 Jen‑Hsun and Lori Huang Collaborative Innovation Complex（Its opening was scheduled for 2025, which is outside the required 2018‑2021 window.；依据 条件 c6；理由不成立）
- 答案链：Oregon State University（相连：Jen-Hsun Huang[c1]、Lori Huang[c4]、Jen-Hsun Huang[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏（两遍不一致，低置信）

## #7
- 想查：Jen‑Hsun Huang｜c1 c2 c3 c5 c6 c7 A
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：Oregon State University（相连：Jen-Hsun Huang[c1]、Lori Huang[c4]、Jen-Hsun Huang[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：—。档位 无进展（两遍不一致，低置信）

