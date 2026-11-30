# 228__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [70944] Nexon 的在线游戏部门在 2005 年发布了《Dungeon Fighter Online》，该游戏截至 2019 年仍是收入最高的游戏之一。（关于 Nexon；c2+；推断）
  - E2@1 [18845] 在 1997 年 6 月，丁氏在广州创立了网易。（关于 William Ding；c1+；直接）
  - E3@1 [18845] 丁氏在中国电子科技大学获得了通信技术学位。（关于 William Ding；c3+；推断）
  - E4@1 [18845] 这位 47 岁的创始人已婚但没有子女。（关于 William Ding；c4+；直接）
  - E5@1 [81160] 该新建筑是隶属于大学技术学院（UAT）的一部分。（关于 该新建筑；c7+；直接）
  - E6@1 [66015] Thomas and Dorothy Leavey Foundation 向圣克拉拉大学捐赠 3000 万美元，用于建设 Sobrato Campus for Discovery and Innovation，这是一座更大综合体的一部分。（关于 Thomas and Dorothy Leavey Foundation；c5+；直接）
  - E7@1 [66015] Sobrato Campus for Discovery and Innovation 位于圣克拉拉大学（SCU）校园内。（关于 Sobrato Campus for Discovery and Innovation；c7+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 采纳；E4@1 采纳；E5@1 没理会；E6@1 没理会；E7@1 采纳；排除 Ding Lei（University founding date unclear and his building gift does not match the described university building.；依据 条件 c3 c5 c7；理由不成立）；排除 Dungeon Fighter Online（It's a video game, not a person or institution relevant to the university building gift.；依据 题外；理由成立）
- 答案链：Santa Clara University（相连：John A. Sobrato[c5 c6 c7]、Susan Sobrato[c5 c6 c7]、Sobrato Campus for Discovery and Innovation[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E7@1) A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：Santa Clara University｜c7 A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
- 处理：无
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei[c1 c3 c4]、NetEase[c2]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：放过正确线索、改正。档位 无进展（两遍不一致，低置信）

## #3
- 想查：Santa Clara University｜c2 c3 c5 c7 A
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [13170] 若该公司是 NetEase，则其在线游戏部门在 2001 年发布了《Fantasy Westward Journey》，该游戏截至 2019 年是收入最高的游戏之一，满足 c2。（关于 NetEase；c2+；推断）
- 处理：E1@3 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #4
- 想查：未知｜c7 A
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
- 处理：排除 Ding Lei (William Ding)（No information found about Ding Lei making a building donation, so he does not fit the building‑gift criteria.；依据 无依据；理由不成立）；排除 Charles Chen Yidan（His known philanthropy (e.g., support for Wuhan College) does not appear to match the specific building‑gift and game criteria.；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #5
- 想查：未知｜A
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：排除 Charles Chen Yidan（His university (Shenzhen University) was founded in 1983, outside the required 1930‑1970 range；依据 条件 c3；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #6
- 想查：Ding Lei｜c5 c6 c7 A
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
- 处理：排除 Jen‑Hun Huang（NVIDIA's online video‑games division did not release a top‑earning game between 2000‑2010, so the c2 requirement is not met.；依据 条件 c2；理由成立）；排除 NVIDIA（The company is primarily a GPU maker and lacks an online video‑games division that produced a top‑earning game in the required period.；依据 条件 c2；理由成立）
- 答案链：Oregon State University（相连：Jen‑Hun Huang[c1 c3 c4]、Lori Huang[c4]、Jen‑Hun Huang[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：追已排除。档位 无进展（两遍不一致，低置信）

## #7
- 想查：Jen‑Hun Huang｜c1 c5 c6 c7
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：Oregon State University（相连：Oregon State University[c7]、Jen‑Hun Huang[c1 c3 c4]、Lori Huang[c4]、Jen‑Hun Huang[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：—。档位 无进展（两遍不一致，低置信）

