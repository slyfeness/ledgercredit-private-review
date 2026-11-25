# 228__rep1 · b

## #1
- 想查：未知｜c7 A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [81160] 该新建筑是 University of Advancing Technology（UAT）校园的一部分。（关于 新建筑（University of Advancing Technology 的新建建筑）；c7+；推断）
  - E2@1 [66015] Sobrato Campus for Discovery and Innovation 位于圣克拉拉大学（SCU），因此该建筑是该大学的一部分。（关于 Santa Clara University；c7+；直接）
- 处理：E1@1 没理会；E2@1 采纳；排除 Ding Lei (William Ding)（His alma mater’s founding date is unclear, so it may not satisfy condition c3 (university founded between 1930‑1970).；依据 条件 c3；理由不成立）
- 答案链：Santa Clara University（相连：John A. Sobrato[c5 c6 c7]、Susan Sobrato[c5 c6 c7]、Sobrato Campus for Discovery and Innovation (building)[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E2@1) A ✔(E2@1)
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：Sobrato Campus for Discovery and Innovation (building)｜c5 c6 c7 A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
- 处理：排除 Santa Clara University（does not match the founder's alma mater requirement；依据 条件 c3；理由不成立）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c1 c2 c3 c4]、Fantasy Westward Journey[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：放过线索、放过正确线索、改正。档位 无进展

## #3
- 想查：Ding Lei｜c2 c3 c5 c6 c7
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [13170] NetEase 于 2001 年 12 月发布了《Fantasy Westward Journey》，符合公司在线游戏部门在 2000‑2010 年间发布游戏的条件。（关于 NetEase；c2+；直接）
  - E2@3 [13170] 《Fantasy Westward Journey》被认为是截至 2019 年全球收入最高的电子游戏之一，满足该游戏是‘截至 2019 年仍被视为收入最高的游戏’的条件。（关于 Fantasy Westward Journey；c2+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c3]、Fantasy Westward Journey[c2]）
- 状态：c1 ○ c2 ✔(E2@3) c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：Ding Lei (William Ding)｜c5 c6 c7 A
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
- 处理：排除 William Ding (Ding Lei)（No concrete evidence found that he made a foundational building gift.；依据 无依据；理由不成立）；排除 Charles Chen Yidan（His known philanthropy does not match the specific building‑gift criteria.；依据 题外；理由不成立）；排除 Tencent（Its games do not include a top‑earning title from 2000‑2010 that fits the puzzle.；依据 条件 c2；理由不成立）
- 答案链：University of Electronic Science and Technology of China（相连：NetEase[c1]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3 c7]、Ding Lei (William Ding)[c4]、Ding Lei (William Ding)[c5 c6]）
- 状态：c1 ○ c2 ✔(E1@3,E2@3) c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：Ding Lei｜c5 c6 c7 A
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：排除 Charles Chen Yidan（His alma mater Shenzhen University was founded in 1983, which is outside the required 1930‑1970 range.；依据 条件 c3；理由成立）；排除 Shenzhen University（Founded in 1983, which does not meet the 1930‑1970 founding‑year requirement.；依据 条件 c3；理由不成立）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c3]、NetEase[c1]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3 c7]）
- 状态：c1 ○ c2 ✔(E1@3,E2@3) c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #6
- 想查：Ding Lei｜c1 c2 c3 c4 c5 c6 c7 A（限定：Chinese）
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
- 处理：排除 NVIDIA (online video games division)（NVIDIA does not have an online video‑games division that released a top‑earning game between 2000‑2010, so it fails condition c2.；依据 条件 c2；理由成立）；排除 Jen‑Hsun and Lori Huang Collaborative Innovation Complex (opening in 2025)（The building’s scheduled opening in 2025 is outside the required 2018‑2021 window, violating condition c6.；依据 条件 c6；理由成立）
- 答案链：Oregon State University（相连：Jen‑Hsun and Lori Huang Collaborative Innovation Complex (opening in 2025)[c1]、Jen‑Hsun and Lori Huang Collaborative Innovation Complex (opening in 2025)[c4]、Jen‑Hsun and Lori Huang Collaborative Innovation Complex (opening in 2025)[c5 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #7
- 想查：Jen‑Hsun Huang｜c5 c6 c7 A
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：Oregon State University（相连：Jen‑Hsun and Lori Huang Collaborative Innovation Complex (opening in 2025)[c1]、Jen‑Hsun and Lori Huang Collaborative Innovation Complex (opening in 2025)[c4]、Jen‑Hsun and Lori Huang Collaborative Innovation Complex (opening in 2025)[c5 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：追已排除。档位 无进展

