# 228__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 c6 c7 c8 c9 A
- 查询：founder online video games division top-earning game 2000-2010 | video game founder university founded 1930-1970 gift building 2018-2021 | top-earning video game all time 2000-2010 company founder
- 返回：新 12 旧 0
  - E1@1 [70944] Dungeon Fighter Online 于 2005 年发布，符合 2000‑2010 年间的要求。（关于 Dungeon Fighter Online；c3+；直接）
  - E2@1 [70944] Dungeon Fighter Online 被列为截至 2023 年最高收入的游戏，因而在 2019 年之前也属于收入最高的游戏之一。（关于 Dungeon Fighter Online；c4+；推断）
  - E3@1 [70944] Space Invaders 被称为经通胀调整后最高收入的游戏，因而在 2019 年之前也属于收入最高的游戏之一。（关于 Space Invaders；c4+；推断）
  - E4@1 [18845] 丁在中国电子科技大学获得学位，若该大学成立于 1930‑1970 年之间，则满足该条件；文中未说明大学成立年份。（关于 William Ding；c5+；推断）
  - E5@1 [18845] 丁于 1997 年创立了 NetEase，满足该条件。（关于 William Ding；c1+；直接）
  - E6@1 [18845] 截至 2019 年（文档日期），丁已婚且无子女，满足该条件。（关于 William Ding；c6+；推断）
  - E7@1 [16817] David Baszucki 是 Roblox 公司的创始人。（关于 David Baszucki；c1+；直接）
  - E8@1 [16817] Marc Blank 是 Infocom 的共同创始人。（关于 Marc Blank；c1+；直接）
  - E9@1 [16817] Cliff Bleszinski 是 Boss Key Productions 的创始人。（关于 Cliff Bleszinski；c1+；直接）
  - E10@1 [66015] John A. '60 和 Susan Sobrato 为 Sobrato Campus for Discovery and Innovation 捐赠了 1 亿美元的领袖礼物，构成了建筑的基础性捐赠。（关于 John A. '60 and Susan Sobrato；c7+；推断）
  - E11@1 [66015] Sobrato Campus for Discovery and Innovation 是 Santa Clara University（SCU）的一部分。（关于 Sobrato Campus for Discovery and Innovation；c9+；直接）
  - E12@1 [38487] 任天堂由 Fusajiro Yamauchi 创立。（关于 Fusajiro Yamauchi；c1+；直接）
  - E13@1 [38487] Valve Corporation 由 Gabe Newell 创立。（关于 Gabe Newell；c1+；直接）
  - E14@1 [38487] Valve Corporation 由 Mike Harrington 创立。（关于 Mike Harrington；c1+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 没理会；E4@1 采纳；E5@1 采纳；E6@1 采纳；E7@1 没理会；E8@1 没理会；E9@1 没理会；E10@1 采纳；E11@1 采纳；E12@1 没理会；E13@1 没理会；E14@1 没理会；排除 Ding Lei (William Ding)（His company NetEase does not match the top‑earning video game released between 2000‑2010 required by the conditions；依据 条件 c3 c4；理由成立）；排除 University of Electronic Science and Technology of China（It is the university he graduated from, but the building in question belongs to a different university；依据 题外；理由不成立）；排除 Nexon（It published the top‑earning game but its founder is not the person being sought；依据 条件 c1 c4；理由不成立）；排除 Dungeon Fighter Online（It is the top‑earning game but is not linked to the donor or the university building；依据 题外；理由不成立）；排除 John A. Sobrato（He is a donor but not a video‑game company founder and his spouse likely has children；依据 条件 c1 c2 c6；理由成立）；排除 Susan Sobrato（She is the donor’s spouse but does not satisfy the ‘no children’ condition；依据 条件 c6；理由成立）
- 答案链：Santa Clara University（相连：Sobrato Campus for Discovery and Innovation[c7 c8 c9]、John A. '60 and Susan Sobrato[c7]、John A. '60 and Susan Sobrato[c7]、Santa Clara University[c9]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E10@1) c8 ○ c9 ✔(E11@1) A ○
- 机制：有进展、放过线索。档位 有进展

## #2
- 想查：Santa Clara University｜c1 c5 c7 c8 c9 A
- 查询：John Sobrato Santa Clara University gift building 2018 2019 2020 2021 | Ding Lei NetEase founder education university | video game founder gift building university construction
- 返回：新 9 旧 4
  - E1@2 [76976] Clemson University 的校园内有新建的商业教育大楼。（关于 Clemson University；c9+；直接）
  - E2@2 [54633] McAfee 家族为首座学术建筑提供了领衔捐赠。（关于 McAfee 家族；c7+；直接）
  - E3@2 [54633] 该建筑是 Union University 校园的一部分。（关于 第一座学术建筑；c9+；推断）
  - E4@2 [63325] William Ding 是 NetEase 的创始人。（关于 William Ding；c1+；直接）
  - E5@2 [38298] 1998 年，他共同创立了腾讯公司。（关于 Dr Charles Chen Yidan；c1+；直接）
  - E6@2 [38298] 他是腾讯的核心创始人。（关于 Dr Charles Chen Yidan；c1+；直接）
  - E7@2 [92431] Robert Noyce 是 Intel 的联合创始人。（关于 Robert Noyce；c1+；直接）
  - E8@2 [92431] Jonah Peretti 是 Buzzfeed 的创始人。（关于 Jonah Peretti；c1+；直接）
  - E9@2 [92431] Bill Hewlett 是 Hewlett-Packard 的联合创始人。（关于 Bill Hewlett；c1+；直接）
  - E10@2 [28823] 该建筑位于密西西比大学（University of Mississippi），因此属于该大学。（关于 新学术大楼（未来的 Jones Hall）；c9+；直接）
  - E11@2 [28823] Jones 与其妻子 Paula 为新学术大楼的建设提供了 1000 万美元的捐赠。（关于 Jonathan B. Jones 与其妻子 Paula；c7+；推断）
  - E12@2 [28823] 句子未说明该捐赠是基础性捐赠，也未说明该建筑属于更大的综合体。（关于 Jonathan B. Jones 与其妻子 Paula；c7−；推断）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 采纳；E5@2 没理会；E6@2 没理会；E7@2 没理会；E8@2 没理会；E9@2 没理会；E10@2 没理会；E11@2 没理会；E12@2 没理会
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c5]、University of Electronic Science and Technology of China[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：有进展、放过正确线索、改正。档位 有进展

## #3
- 想查：Ding Lei｜c3 c4 c5 c7 c8 c9
- 查询：University of Electronic Science and Technology of China founded year | Ding Lei NetEase donation gift university building | Fantasy Westward Journey NetEase top earning game
- 返回：新 9 旧 5
  - E1@3 [71957] 该大学于1956年成立，满足成立于1930至1970年之间的条件。（关于 University of Electronic Science and Technology of China；c5+；直接）
  - E2@3 [13170] 《Fantasy Westward Journey》于 2001 年 12 月发布，符合 2000‑2010 年间发布的条件。（关于 《Fantasy Westward Journey》；c3+；直接）
  - E3@3 [13170] 《Fantasy Westward Journey》被认为是有史以来收入最高的游戏之一，符合截至 2019 年仍为高收入游戏的条件。（关于 《Fantasy Westward Journey》；c4+；直接）
  - E4@3 [34217] 丁磊于1997年6月创立了这家游戏公司。（关于 丁磊；c1+；直接）
  - E5@3 [34217] 网易已建立多项服务，包括门户、在线游戏、电子邮件、在线教育、电子商务、在线音乐以及网易CC直播。（关于 网易；c2+；推断）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳；E4@3 采纳；E5@3 采纳
- 答案链：University of Electronic Science and Technology of China（相连：Ding Lei (William Ding)[c5]、University of Electronic Science and Technology of China[c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E1@3) c6 ○ c7 ○ c8 ○ c9 ○ A ✔(E1@3)
- 机制：有进展。档位 有进展

## #4
- 想查：William Ding｜c7 c8 c9
- 查询：William Ding NetEase philanthropy donation university building construction | Ding Lei gift building university 2018 2019 2020 2021 opening | NetEase founder charity gift building complex university
- 返回：新 3 旧 7
  - E1@4 [41240] 科学大楼和商务与信息技术大楼是安大略理工大学的一部分。（关于 科学大楼和商务与信息技术大楼；c9+；推断）
  - E2@4 [41240] 校园网球中心是安大略理工大学的一部分。（关于 校园网球中心；c9+；推断）
  - E3@4 [41240] 校园图书馆是安大略理工大学的一部分。（关于 校园图书馆；c9+；推断）
- 处理：E1@4 没理会；E2@4 没理会；E3@4 没理会；E5@2 现在采纳；E6@2 现在采纳；排除 William Ding (Ding Lei)（No evidence of a foundational building gift matching the puzzle constraints.；依据 条件 c7；理由不成立）；排除 Charles Chen Yidan（Education philanthropy mentioned, but not clearly a building gift that fits all conditions.；依据 条件 c7；理由不成立）
- 答案链：—（相连：Dr Charles Chen Yidan[c1 c2 c3 c4 c5 c6 c7 c8 c9]）
- 状态：c1 ✔(E5@2,E6@2) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：有进展、放过线索、改正。档位 有进展

## #5
- 想查：未知｜A（限定：NetEase；Tencent）
- 查询：NetEase William Ding donation university building construction gift 2018 2019 | Tencent founder Charles Chen Yidan university building gift | video game founder gift building opened 2019 2020 2021 university
- 返回：新 0 旧 10
- 处理：排除 Charles Chen Yidan（His alma mater Shenzhen University was founded in 1983, outside the required 1930‑1970 range.；依据 条件 c5；理由成立）；排除 Shenzhen University（Founded in 1983, which is outside the 1930‑1970 range.；依据 条件 c5；理由成立）；排除 Tencent（Its co‑founder Charles Chen Yidan does not meet the graduate‑university criterion, so the company is not the target.；依据 条件 c5；理由不成立）
- 答案链：—（相连：Ding Lei (William Ding)[c7]、Ding Lei (William Ding)[c7]、the donated building[c7 c8 c9]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：有进展、自加限定、放过线索。档位 有进展

## #6
- 想查：Ding Lei｜c9 A（限定：Chinese）
- 查询：Ding Lei NetEase donation university campus building gift | NetEase founder university gift construction 2018 2019 2020 | Chinese video game founder building gift university 2019
- 返回：新 1 旧 5
  - E1@6 [51097] 该创新中心位于俄勒冈州立大学。（关于 Jen‑Hsun 与 Lori Huang 合作创新中心；c9+；直接）
  - E2@6 [51097] 截至 2023 年，该创新中心是俄勒冈州立大学的一部分。（关于 Jen‑Hsun 与 Lori Huang 合作创新中心；A+；直接）
  - E3@6 [51097] Jen‑Hsun Huang 与其配偶 Lori Huang 为建设 Jen‑Hsun 与 Lori Huang 合作创新中心 捐赠了 5000 万美元的基础性礼物。（关于 Jen‑Hsun Huang 与 Lori Huang；c7+；直接）
- 处理：E1@6 采纳；E2@6 采纳；E3@6 采纳；排除 NVIDIA（does not have an online video games division and does not release top‑earning games, failing the video‑game constraints；依据 条件 c2 c4；理由成立）；排除 Jen-Hsun and Lori Huang Collaborative Innovation Complex（scheduled to open in 2025, which is outside the required 2018‑2021 window；依据 条件 c8；理由看不出）
- 答案链：Oregon State University（相连：Jen‑Hsun 与 Lori Huang 合作创新中心[c1 c5 c6 c7]、Jen‑Hsun 与 Lori Huang 合作创新中心[c5 c6 c7]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ✔(E3@6) c8 ○ c9 ✔(E1@6) A ○
- 机制：有进展、自加限定。档位 有进展

## #7
- 想查：the donated building｜c8 c9 A
- 查询：Jen-Hsun Huang Lori Huang gift building Oregon State University scheduled open 2018 2019 2020 2021 | NVIDIA founder gift university building 2018 2019 2020 2021
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ c9 ○ A ○
- 机制：—。档位 无进展

