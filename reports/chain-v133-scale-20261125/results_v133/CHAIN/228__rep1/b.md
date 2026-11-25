# 228__rep1 · b

## #1
- 想查：未知｜c7 A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [81160] 该新建筑是University of Advancing Technology校园的一部分。（关于 University of Advancing Technology；c7+；直接）
  - E2@1 [66015] Sobrato Campus for Discovery and Innovation 是 Santa Clara University 的一部分。（关于 Sobrato Campus for Discovery and Innovation；c7+；直接）
- 处理：E1@1 没理会；E2@1 采纳；排除 University of Electronic Science and Technology of China（founding date not confirmed to meet the 1930‑1970 requirement；依据 条件 c3；理由不成立）
- 答案链：Santa Clara University（相连：John A. Sobrato[c5]、Susan Sobrato[c5]、Sobrato Campus for Discovery and Innovation[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E2@1) A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：Santa Clara University｜A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
  - E1@2 [54633] 在2021年3月，McAfee家族宣布对校园总体规划中的第一座学术建筑进行领袖捐赠：该建筑位于White Hall西侧，将容纳McAfee商学院以及工程和计算机科学系，属于Union University。（关于 该建筑；c7+；直接）
- 处理：E1@2 没理会
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei[c1 c3 c4]、NetEase[c2]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：放过正确线索、改正。档位 无进展

## #3
- 想查：Ding Lei｜c1 c2 c3 c5 c6 c7
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [34217] Lei Ding 创建了 NetEase 游戏公司。（关于 Ding Lei；c1+；直接）
- 处理：E1@3 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei[c3]、Fantasy Westward Journey[c2]、NetEase[c1]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ✔(E1@3) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：Ding Lei (William Ding)｜c5 c6 c7 A
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
- 处理：排除 Ding Lei (William Ding)（No specific information found about him making a building gift；依据 无依据；理由看不出）；排除 Charles Chen Yidan（His philanthropy does not match the building gift criteria；依据 条件 c5；理由看不出）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei[c3]、University of Electronic Science and Technology of China[c7]、Fantasy Westward Journey[c2]、NetEase[c1]）
- 状态：c1 ✔(E1@3) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：Ding Lei (William Ding)｜c5 c6 c7 A
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：排除 Charles Chen Yidan（His alma mater Shenzhen University was founded in 1983, which is outside the required 1930‑1970 range.；依据 条件 c3；理由成立）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei[c1 c3 c4]、NetEase[c1 c2]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c7]）
- 状态：c1 ✔(E1@3) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：Ding Lei｜A（限定：Chinese）
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
  - E1@6 [51097] Jen‑Hsun 和 Lori Huang 合作创新中心是俄勒冈州立大学的一座建筑。（关于 Jen‑Hsun and Lori Huang Collaborative Innovation Complex；c7+；直接）
  - E2@6 [51097] Jen‑Hsun Huang 与其妻子 Lori Huang 向俄勒冈州立大学基金会捐赠 5000 万美元，用于建设合作创新中心。（关于 Jen‑Hsun Huang 与 Lori Huang；c5+；直接）
- 处理：E1@6 采纳；E2@6 采纳；排除 Jen‑Hun Huang（His company's online video‑games division did not release a top‑earning game between 2000 and 2010, so it fails the game‑release condition.；依据 条件 c2；理由成立）；排除 NVIDIA（NVIDIA is primarily a GPU manufacturer and does not have an online video‑games division that released a top‑earning game, violating the game‑related condition.；依据 条件 c2；理由成立）；排除 Jen‑Hun and Lori Huang Collaborative Innovation Complex (opening in 2025)（The scheduled opening year 2025 falls outside the required 2018‑2021 window.；依据 条件 c6；理由成立）
- 答案链：Oregon State University（相连：Jen‑Hun Huang[c1 c2 c4 c5]、Jen‑Hsun and Lori Huang Collaborative Innovation Complex[c4 c5]、Jen‑Hun Huang[c5 c6]、Oregon State University[c7 c3]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E2@6) c6 ○ c7 ✔(E1@6) A ○
- 机制：有进展、自加限定。档位 有进展

## #7
- 想查：Jen‑Hun Huang｜c1 c5 c6 c7
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：—。档位 无进展

