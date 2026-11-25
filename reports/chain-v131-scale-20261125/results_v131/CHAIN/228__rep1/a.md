# 228__rep1 · a

## #1
- 想查：未知｜A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [68547] 表格中显示 Call of Duty 于 2003 年由 Activision 发布，收入 300 亿美元，属于 2000‑2010 年间发布且截至 2019 年仍是最高收入游戏之一。（关于 Activision；c2+；推断）
  - E2@1 [68547] 表格中显示 Dungeon Fighter Online 于 2005 年由 Nexon 发布，收入 245.1 亿美元，属于 2000‑2010 年间发布且截至 2019 年仍是最高收入游戏之一。（关于 Nexon；c2+；推断）
  - E3@1 [70944] Nexon 于 2005 年发布了《Dungeon Fighter Online》，该游戏截至 2019 年仍是收入最高的游戏之一。（关于 Nexon；c2+；推断）
  - E4@1 [18845] William Ding 是 NetEase 的创始人。（关于 William Ding；c1+；直接）
  - E5@1 [18845] William Ding 已婚且截至 2019 年没有子女。（关于 William Ding；c4+；直接）
  - E6@1 [18845] William Ding 毕业于电子科技大学（创立于 1956 年），满足 c3。（关于 William Ding；c3+；推断）
  - E7@1 [59859] Carnegie Mellon University 成立于 1900 年，不在 1930‑1970 的范围内。（关于 Carnegie Mellon University；c3−；直接）
  - E8@1 [66015] Sobrato Campus for Discovery and Innovation 位于圣克拉拉大学（Santa Clara University）。（关于 Sobrato Campus for Discovery and Innovation；c7+；直接）
  - E9@1 [66015] Thomas 和 Dorothy Leavey 基金会向圣克拉拉大学捐赠 3000 万美元，用于建设 Sobrato Campus for Discovery and Innovation 这一更大综合体的一部分。（关于 Thomas and Dorothy Leavey Foundation；c5+；直接）
- 处理：E1@1 没理会；E2@1 采纳；E3@1 采纳；E4@1 采纳；E5@1 采纳；E6@1 采纳；E7@1 没理会；E8@1 采纳；E9@1 没理会；排除 Ding Lei（他的毕业院校创办年份不明确，可能不符合条件c3；依据 条件 c3；理由不成立）；排除 Nexon（未提供具体创始人信息，无法满足条件c1；依据 条件 c1；理由成立）；排除 John A. Sobrato（不是视频游戏公司的创始人，违背条件c1；依据 条件 c1；理由不成立）；排除 University of Electronic Science and Technology of China（创办年份不确定，可能不符合条件c3；依据 条件 c3；理由不成立）
- 答案链：Santa Clara University（相连：John A. Sobrato[c5 c6 c7]、Susan Sobrato[c5 c6 c7]、Sobrato Campus for Discovery and Innovation[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E8@1) A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：William Ding｜c1 c2 c3 c4 c5 c6 c7 A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
  - E1@2 [76976] 该建筑位于克莱姆森大学校园内。（关于 Clemson University；c7+；直接）
  - E2@2 [76976] 该建筑于2021年5月10日开放，符合2018至2021年的开放时间范围。（关于 Clemson University；c6+；直接）
  - E3@2 [63325] William Ding 是 NetEase 的创始人。（关于 William Ding；c1+；直接）
  - E4@2 [28823] 该建筑是密西西比大学（University of Mississippi）的一部分。（关于 新建的学术大楼（即将命名为 Jones Hall）；c7+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 采纳；E4@2 没理会
- 答案链：Santa Clara University（相连：Ding Lei[c1 c3 c4]、NetEase[c1 c2]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]、Ding Lei[c4]、Building (gift)[c5 c6 c7]、John A. Sobrato[c5 c6 c7]、Susan Sobrato[c5 c6 c7]、Sobrato Campus for Discovery and Innovation[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E8@1) A ○
- 机制：重复核实、放过正确线索、改正。档位 无进展（两遍不一致，低置信）

## #3
- 想查：Ding Lei｜c2 c3 c5 c6 c7
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [71957] 该大学于1956年成立，满足成立年份在1930至1970之间的条件。（关于 University of Electronic Science and Technology of China；c3+；直接）
  - E2@3 [13170] NetEase 于 2001 年发布《Fantasy Westward Journey》，该游戏截至 2019 年是收入最高的游戏之一。（关于 Ding Lei；c2+；推断）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei[c1 c2 c3 c4]、Fantasy Westward Journey[c2]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ○ c2 ✔(E2@3) c3 ✔(E1@3) c4 ○ c5 ○ c6 ○ c7 ○ A ✔(E1@3)
- 机制：有进展。档位 有进展

## #4
- 想查：William Ding｜c5 c6 c7 A
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
- 处理：排除 Charles Chen Yidan（His company Tencent's games do not satisfy the top‑earning video‑game requirement (the noted game belongs to NetEase, not Tencent).；依据 条件 c2；理由成立）
- 答案链：University of Electronic Science and Technology of China（相连：William Ding[c1 c3 c4 c5]、NetEase[c1]、Fantasy Westward Journey[c2]、Ding Lei[c4]、Ding Lei[c5 c6 c7]、University of Electronic Science and Technology of China[c3]）
- 状态：c1 ✔(E3@2,E4@1) c2 ✔(E2@3) c3 ✔(E1@3,E6@1) c4 ✔(E5@1) c5 ○ c6 ○ c7 ○ A ✔(E1@3)
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #5
- 想查：未知｜c1 c2 c3 c5 c6 c7 A
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：排除 Charles Chen Yidan（His alma mater, Shenzhen University, was founded in 1983, which is outside the 1930‑1970 range.；依据 条件 c3；理由成立）；排除 Shenzhen University（Founded in 1983, which does not meet the required 1930‑1970 founding window.；依据 条件 c3；理由成立）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei[c3]、Fantasy Westward Journey[c2]、NetEase[c1]、University of Electronic Science and Technology of China[c3]、William Ding[c1 c3 c4 c5]）
- 状态：c1 ✔(E3@2,E4@1) c2 ✔(E2@3) c3 ✔(E1@3,E6@1) c4 ✔(E5@1) c5 ○ c6 ○ c7 ○ A ✔(E1@3)
- 机制：有进展。档位 有进展（两遍不一致，低置信）

## #6
- 想查：Ding Lei｜c5 c6 c7 A
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
- 处理：排除 Jen‑Hun Huang（Founder of NVIDIA, but NVIDIA lacks an online video‑games division and did not release a top‑earning game between 2000‑2010, so he does not satisfy c2.；依据 条件 c2；理由成立）；排除 NVIDIA（Primarily a GPU company; it does not have an online video‑games division that released a top‑earning game, thus fails c2.；依据 条件 c2；理由成立）
- 答案链：Oregon State University（相连：Jen‑Hun Huang[c1]、Lori Huang[c4]、Jen‑Hun Huang[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：有进展。档位 有进展

## #7
- 想查：Oregon State University｜c5 c6 c7 A
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：Oregon State University（相连：Jen‑Hun Huang[c1]、Lori Huang[c4]、Jen‑Hun Huang[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ A ○
- 机制：—。档位 无进展

