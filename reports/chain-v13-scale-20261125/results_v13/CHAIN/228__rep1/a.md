# 228__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c7 c8 A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [70944] Dungeon Fighter Online 于 2005 年发布，符合 2000‑2010 年之间的发行年份要求。（关于 Dungeon Fighter Online；c3+；推断）
  - E2@1 [70944] Dungeon Fighter Online 被认为是截至 2023 年的最高收入游戏，因而在 2019 年之前也属于收入最高的游戏之一。（关于 Dungeon Fighter Online；c4+；推断）
  - E3@1 [18845] William Ding 是 NetEase 的创始人。（关于 William Ding；c1+；直接）
  - E4@1 [18845] NetEase 是全球最大的在线和移动游戏业务之一，拥有在线游戏部门。（关于 NetEase；c2+；直接）
  - E5@1 [18845] 丁毕业于电子科技大学，若该校创立于 1930‑1970 年间，则满足。（关于 William Ding；c5+；推断）
  - E6@1 [81160] 该建筑是University of Advancing Technology（UAT）的一部分。（关于 UAT的新建筑；c9+；推断）
  - E7@1 [16817] David Baszucki 是 Roblox Corporation 的创始人兼 CEO。（关于 David Baszucki；c1+；直接）
  - E8@1 [16817] Marc Blank 是 Infocom 的联合创始人。（关于 Marc Blank；c1+；直接）
  - E9@1 [16817] Cliff Bleszinski 是 Boss Key Productions 的创始人。（关于 Cliff Bleszinski；c1+；直接）
  - E10@1 [66015] John A. Sobrato 与 Susan Sobrato 为建设 Sobrato Campus for Discovery and Innovation 捐赠了 1 亿美元的领袖礼金。（关于 John A. Sobrato and Susan Sobrato；c7+；推断）
  - E11@1 [66015] Sobrato Campus for Discovery and Innovation 位于圣克拉拉大学（SCU），是该大学的一部分。（关于 Sobrato Campus for Discovery and Innovation；c9+；直接）
  - E12@1 [38487] 任天堂于1889年9月由山内房治郎创立。（关于 山内房治郎；c1+；直接）
  - E13@1 [38487] Valve公司于1996年由前微软员工加布·纽厄尔和迈克·哈灵顿创立。（关于 加布·纽厄尔；c1+；直接）
  - E14@1 [38487] Valve公司于1996年由前微软员工加布·纽厄尔和迈克·哈灵顿创立。（关于 迈克·哈灵顿；c1+；直接）
- 处理：E1@1 采纳；E2@1 没理会；E3@1 采纳；E4@1 没理会；E5@1 采纳；E6@1 没理会；E7@1 没理会；E8@1 没理会；E9@1 没理会；E10@1 采纳；E11@1 采纳；E12@1 没理会；E13@1 没理会；E14@1 没理会；排除 Ding Lei (William Ding)（He is the video‑game company founder but not the donor of the building, so fails the building‑gift condition；依据 条件 c1 c7；理由不成立）；排除 NetEase（The company is not the donor of the building and does not satisfy the building‑gift requirement；依据 题外；理由不成立）；排除 Dungeon Fighter Online (2005) / Nexon（The game/company is unrelated to the building donation and does not meet the founder/donation criteria；依据 条件 c1 c7；理由成立）；排除 John A. Sobrato (and Susan Sobrato)（They are donors, not founders of an online video‑games division, thus fail the founder and top‑earning‑game conditions；依据 条件 c1 c4；理由不成立）；排除 University of Electronic Science and Technology of China（Founding date not confirmed in the snippet, making it uncertain for the university‑founding‑date condition；依据 条件 c5；理由不成立）
- 答案链：Santa Clara University（相连：John A. Sobrato and Susan Sobrato[c7]、Sobrato Campus for Discovery and Innovation[c7 c8 c9]、Santa Clara University[c9]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E10@1) c8 ○ c9 ✔(E11@1) A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：Santa Clara University｜A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
  - E1@2 [76976] 该建筑是克莱姆森大学校园的一部分（关于 Wilbur O. and Ann Powers College of Business；c9+；直接）
  - E2@2 [76976] 截至2023年，该建筑是克莱姆森大学的一部分（关于 Wilbur O. and Ann Powers College of Business；A+；推断）
  - E3@2 [54633] McAfee 家族宣布对首座学术建筑进行领衔捐赠。（关于 McAfee Family；c7+；推断）
  - E4@2 [54633] 该建筑是 Union University（联合大学）校园规划的一部分。（关于 首座学术建筑；c9+；推断）
  - E5@2 [60579] Cottrell Hall 是 High Point University 的一部分。（关于 Cottrell Hall；c9+；推断）
  - E6@2 [60579] Cottrell Hall 属于 High Point University。（关于 Cottrell Hall；c9+；推断）
  - E7@2 [63325] William Ding 是 NetEase 的创始人。（关于 William Ding；c1+；直接）
  - E8@2 [38298] 他是腾讯的核心创始人。（关于 Dr Charles Chen Yidan；c1+；直接）
  - E9@2 [38298] 他在1998年共同创立了腾讯公司。（关于 Dr Charles Chen Yidan；c1+；直接）
  - E10@2 [38298] 他毕业于深圳大学、南京大学和新加坡管理大学，这些大学的创办年份均不在1930至1970年之间。（关于 Dr Charles Chen Yidan；c5−；推断）
  - E11@2 [92431] Robert Noyce 是 Intel 的联合创始人。（关于 Robert Noyce；c1+；直接）
  - E12@2 [92431] Bill Hewlett 是 Hewlett-Packard 的联合创始人。（关于 Bill Hewlett；c1+；直接）
  - E13@2 [92431] Jonah Peretti 是 Buzzfeed 的创始人。（关于 Jonah Peretti；c1+；直接）
  - E14@2 [28823] Jonathan B. Jones 与其妻子 Paula 为新学术楼的建设提供了 1000 万美元的基础性捐赠。（关于 Jonathan B. Jones；c7+；推断）
  - E15@2 [28823] 该建筑（Jones Hall）是密西西比大学（University of Mississippi）的一部分。（关于 Jones Hall；c9+；直接）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E5@2 没理会；E6@2 没理会；E7@2 采纳；E8@2 没理会；E9@2 没理会；E10@2 没理会；E11@2 没理会；E12@2 没理会；E13@2 没理会；E14@2 没理会；E15@2 没理会；E4@1 现在采纳
- 答案链：Santa Clara University（相连：Ding Lei (William Ding)[c1]、NetEase[c2]、Fantasy Westward Journey[c3 c4]、Ding Lei (William Ding)[c6]、building (unspecified)[c7 c8 c9]、University of Electronic Science and Technology of China[c5]、John A. Sobrato and Susan Sobrato[c7]、Sobrato Campus for Discovery and Innovation[c7 c8 c9]、Santa Clara University[c9]）
- 状态：c1 ○ c2 ✔(E4@1) c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E10@1) c8 ○ c9 ✔(E11@1) A ○
- 无据断言：创始人毕业于成立于 1930-1970 年之间的大学。
- 机制：有进展、放过正确线索、改正、无据断言。档位 有进展（两遍不一致，低置信）

## #3
- 想查：Ding Lei｜c3 c4 c5 c7 c8 c9 A
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [30042] Charles Chen Yidan 是 Tencent Holdings Limited 的核心创始人。（关于 Charles Chen Yidan；c1+；直接）
  - E2@3 [30042] Charles Chen Yidan 于 1998 年共同创立了腾讯。（关于 Charles Chen Yidan；c1+；直接）
  - E3@3 [30042] Anant Agarwal 是 edX 的创始人兼首席执行官。（关于 Anant Agarwal；c1+；直接）
  - E4@3 [13170] 《Fantasy Westward Journey》于 2001 年 12 月发布，符合 2000‑2010 年间发布的条件。（关于 Fantasy Westward Journey；c3+；直接）
  - E5@3 [13170] 《Fantasy Westward Journey》被认为是有史以来收入最高的游戏之一，且截至 2019 年仍保持此称号，符合条件。（关于 Fantasy Westward Journey；c4+；直接）
  - E6@3 [34217] Lei Ding 于1997年6月创立了该游戏公司。（关于 Lei Ding；c1+；直接）
  - E7@3 [34217] NetEase 提供在线游戏服务，表明其拥有在线视频游戏部门。（关于 NetEase；c2+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 没理会；E4@3 采纳；E5@3 采纳；E6@3 采纳；E7@3 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c5]、University of Electronic Science and Technology of China[c5]）
- 状态：c1 ✔(E6@3) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：未知｜c9 A
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
  - E1@4 [41240] 最早的两座学术建筑是如今的科学大楼和商务与信息技术大楼。（关于 Science Building；c9+；推断）
  - E2@4 [41240] 正式开放了校园网球中心。（关于 Campus Tennis Centre；c9+；推断）
  - E3@4 [41240] 开放了校园图书馆。（关于 Campus Library；c9+；推断）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E8@2 现在采纳；E9@2 现在采纳；E1@3 现在采纳；E2@3 现在采纳；排除 Ding Lei（No specific information found about him making a building gift.；依据 无依据；理由成立）；排除 Charles Chen Yidan（His philanthropic activities (e.g., supporting Wuhan College) do not match the building gift criteria.；依据 条件 c7；理由不成立）；排除 Fantasy Westward Journey（It is a NetEase game, not a Tencent game, so it does not satisfy the online video games division condition for Tencent.；依据 题外；理由不成立）；排除 Wuhan College（The building gift associated with it does not fit the required criteria.；依据 无依据；理由不成立）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c5]、Ding Lei (William Ding)[c6 c7]、Ding Lei (William Ding)[c7 c8 c9]、University of Electronic Science and Technology of China[c5]）
- 状态：c1 ✔(E6@3) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：有进展、放过线索、改正。档位 有进展（两遍不一致，低置信）

## #5
- 想查：University of Electronic Science and Technology of China｜A
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：E10@2 现在采纳；排除 Charles Chen Yidan（His university was founded outside the required 1930-1970 range.；依据 条件 c5；理由成立）；排除 Shenzhen University（It was founded outside the required 1930-1970 range.；依据 条件 c5；理由不成立）
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c5]、University of Electronic Science and Technology of China[c5]）
- 状态：c1 ✔(E6@3) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：有进展、放过线索、改正。档位 有进展（两遍不一致，低置信）

## #6
- 想查：Ding Lei｜c7 c8 c9 A
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
  - E1@6 [51097] Jen-Hsun Huang 是 NVIDIA 的创始人。（关于 Jen-Hsun Huang；c1+；直接）
  - E2@6 [51097] Jen-Hsun Huang 与其配偶 Lori Huang 向俄勒冈州立大学基金会捐赠了5000万美元，用于建设 Jen-Hsun 与 Lori Huang 协作创新综合体。（关于 Jen-Hsun Huang 和 Lori Huang；c7+；推断）
  - E3@6 [51097] Jen-Hsun 与 Lori Huang 协作创新综合体 位于俄勒冈州立大学。（关于 Jen-Hsun 与 Lori Huang 协作创新综合体；c9+；直接）
- 处理：E1@6 采纳；E2@6 采纳；E3@6 采纳；排除 NVIDIA（does not have an online video games division or release top‑earning games；依据 条件 c2 c4；理由成立）；排除 GeForce（is a GPU brand, not an online video games division；依据 条件 c2；理由成立）；排除 Jen-Hsun and Lori Huang Collaborative Innovation Complex（scheduled to open in 2025, outside the required 2018‑2021 window；依据 条件 c8；理由不成立）
- 答案链：Oregon State University（相连：Jen-Hsun Huang[c1 c5 c6 c7]、Lori Huang[c5 c6 c7]、Jen-Hsun Huang[c7 c8 c9]、Oregon State University[c9 c5]）
- 状态：c1 ✔(E1@6) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E2@6) c8 ○ c9 ✔(E3@6) A ○
- 机制：有进展、追已排除、放过线索。档位 有进展

## #7
- 想查：Jen-Hsun Huang｜c1 c7 c8 c9
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：Oregon State University（相连：Jen-Hsun Huang[c1 c5 c6 c7]、Lori Huang[c5 c6 c7]、Jen-Hsun Huang[c7 c8 c9]、Oregon State University[c9 c5]）
- 状态：c1 ✔(E1@6) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E2@6) c8 ○ c9 ✔(E3@6) A ○
- 机制：追已排除、重复核实。档位 无进展（两遍不一致，低置信）

