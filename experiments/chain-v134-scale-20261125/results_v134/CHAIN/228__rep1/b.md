# 228__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [70944] Nexon 在 2005 年发布了《Dungeon Fighter Online》，该游戏截至 2019 年仍是收入最高的游戏之一。（关于 Nexon；c2+；推断）
  - E2@1 [18845] William Ding 是 NetEase 的创始人。（关于 William Ding (also known as Ding Lei)；c1+；直接）
  - E3@1 [18845] 截至 2019 年，William Ding 已婚但没有子女。（关于 William Ding (also known as Ding Lei)；c4+；直接）
  - E4@1 [81160] 该新建筑是隶属于 University of Advancing Technology（UAT）的建筑。（关于 该新建筑（UAT 新建的建筑）；c7+；直接）
  - E5@1 [16817] David Baszucki 是 Roblox Corporation 的创始人。（关于 David Baszucki；c1+；直接）
  - E6@1 [16817] Nolan Bushnell 是 Atari 的创始人。（关于 Nolan Bushnell；c1+；直接）
  - E7@1 [16817] Jack Friedman 是 Jakks Pacific、LJN 和 THQ 的创始人。（关于 Jack Friedman；c1+；直接）
  - E8@1 [66015] Thomas and Dorothy Leavey 基金会向圣克拉拉大学捐赠了 3000 万美元，用于建设 Sobrato Campus for Discovery and Innovation。（关于 Thomas and Dorothy Leavey；c5+；直接）
  - E9@1 [66015] Sobrato Campus for Discovery and Innovation 是圣克拉拉大学（Santa Clara University）的一部分。（关于 Sobrato Campus for Discovery and Innovation；c7+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 采纳；E4@1 没理会；E5@1 没理会；E6@1 没理会；E7@1 没理会；E8@1 没理会；E9@1 采纳；排除 Ding Lei (William Ding)（His university’s founding date was unclear, so condition c3 could not be verified.；依据 条件 c3；理由不成立）；排除 University of Electronic Science and Technology of China（Founding date not confirmed in the snippet, making it doubtful for condition c3.；依据 条件 c3；理由不成立）；排除 Dungeon Fighter Online（The game is unrelated to the building donation, so it does not satisfy the building‑related conditions.；依据 条件 c5 c6 c7；理由成立）；排除 Nexon（The company is not linked to the university gift, thus fails condition c1/c2.；依据 条件 c1 c2；理由不成立）；排除 John A. Sobrato（He is not a video‑game company founder, so condition c1/c2 are not met.；依据 条件 c1 c2；理由不成立）
- 答案链：Santa Clara University（相连：John A. Sobrato[c5]、Sobrato Campus for Discovery and Innovation[c5 c6 c7]、building scheduled to open between 2018 and 2021[c6]、Santa Clara University[c7 A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E9@1) A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：William Ding (also known as Ding Lei)｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
  - E1@2 [63325] William Ding 是 NetEase 的创始人。（关于 William Ding；c1+；直接）
- 处理：E1@2 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c1 c4]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、重复核实、放过正确线索、改正。档位 有进展

## #3
- 想查：William Ding (also known as Ding Lei)｜c2 c3 c5 c7 A
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [13170] Fantasy Westward Journey 由 NetEase 开发并运营，2001 年 12 月发布，且截至 2019 年被视为收入最高的游戏之一。（关于 NetEase；c2+；直接）
- 处理：E1@3 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c3]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：未知｜A
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
- 处理：排除 William Ding (Ding Lei)（No information found about him making a foundational building donation.；依据 无依据；理由不成立）；排除 Fantasy Westward Journey（The game is from NetEase, not Tencent, so it does not satisfy the top‑earning game requirement.；依据 题外；理由不成立）
- 答案链：Charles Chen Yidan（相连：Charles Chen Yidan[c1 c2 c3 c4 c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：William Ding (also known as Ding Lei)｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：排除 Charles Chen Yidan（His alma mater, Shenzhen University, was founded in 1983, which falls outside the required 1930‑1970 range.；依据 条件 c3；理由成立）
- 答案链：Ding Lei (William Ding)（相连：NetEase[c1]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]、Ding Lei (William Ding)[c4]、Foundational gift for a university building[c5]、building scheduled to open between 2018 and 2021[c6]、The university that houses the building[c7]）
- 状态：c1 ○ c2 ✔(E1@3) c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展、重复核实、改正。档位 有进展

## #6
- 想查：未知｜c7 A（限定：Chinese）
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
  - E1@6 [51097] 该建筑位于俄勒冈州立大学（Oregon State University）。（关于 Jen-Hsun and Lori Huang Collaborative Innovation Complex (building)；c7+；直接）
- 处理：E1@6 采纳；排除 NVIDIA（Its online video‑games division does not actually develop games, so it fails the top‑earning game condition.；依据 条件 c2；理由成立）；排除 Jen‑Hun Huang（His company’s division does not meet the top‑earning video‑game requirement.；依据 条件 c2；理由看不出）；排除 Jen‑Hun and Lori Huang Collaborative Innovation Complex（The building’s opening was scheduled for 2025, which is outside the required 2018‑2021 window.；依据 条件 c6；理由看不出）
- 答案链：Oregon State University（相连：Jen‑Hun Huang[c3]、Jen-Hsun and Lori Huang Collaborative Innovation Complex (building)[c3]、Jen‑Hun Huang[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E1@6) A ○
- 机制：有进展、自加限定。档位 有进展

## #7
- 想查：Oregon State University｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：—。档位 无进展

