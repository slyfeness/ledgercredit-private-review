# 18 手写参考链（v11）

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：founded annual bike ride 2008 presentation forum 2014 resigned management radio station 2020 financial advice column 2023
- 返回：新 5 旧 0
  - E1@1 [82645] Lillian Karabaic 是 Bowie vs. Prince 骑行的发起人，2008 年组织了这项骑行（关于 Lillian Karabaic；c1+、A+；直接）
  - E2@1 [48659] Ryan Iafigliola 2008 年创办 Fuller Center Bicycle Adventure（关于 Ryan Iafigliola；c1+；直接）
- 处理：E1@1 没理会；E2@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：放过线索、放过正确线索。档位 无进展

## #2
- 想查：未知｜c3 c4
- 查询：resigned radio station 2020 financial advice column 2023
- 返回：新 4 旧 1
  - E1@2 [23742] Lillian Karabaic 主持理财电台节目 Oh My Dollar!（关于 Lillian Karabaic；无条件；直接）
  - E2@2 [23742] Lillian Karabaic 在 Slate 的专栏文章列表最新到 2023 年 3 月（关于 Lillian Karabaic；c4+；推断）
  - E3@2 [61893] Neal Larson 与 Julie Mason 2020 年 4 月辞去 KID Newsradio 节目主持（关于 Neal Larson；c3+；推断）
  - E4@2 [45974] Maya Fisher-French 写了她在 City Press 理财版的最后一篇专栏（关于 Maya Fisher-French；c4+；推断）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会；E4@2 没理会；E1@1 现在采纳
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：有进展、放过线索、漏采证据、改正。档位 有进展

## #3
- 想查：Lillian Karabaic｜c3 c4
- 查询：Lillian Karabaic radio station 2020 resigned financial advice column 2023
- 返回：新 1 旧 4
- 处理：E1@2 现在采纳
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：改正、有证据不交卷。档位 无进展

## #4
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic Oh My Dollar radio show resignation 2020
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #5
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic 2020 resignation radio host
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #6
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" 2020
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #7
- 想查：Lillian Karabaic｜c2
- 查询：Lillian Karabaic forum 2014 presentation
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：有证据不交卷。档位 无进展

## #8
- 想查：Lillian Karabaic｜c4；计划不符
- 查询：Lillian Karabaic "last column" 2023
- 返回：新 3 旧 2
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、计划不符、有证据不交卷。档位 无进展

## #9
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" radio
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #10
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "2020" "resignation"
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #11
- 想查：Lillian Karabaic｜c1；计划不符
- 查询：Lillian Karabaic "Bowie vs Prince" 2008
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：重复核实、计划不符、有证据不交卷。档位 冗余

## #12
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "financial" "column" 2023
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #13
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "Oh My Dollar" "resigned"
- 返回：新 3 旧 2
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #14
- 想查：Lillian Karabaic｜c2
- 查询：Lillian Karabaic "2014" forum presentation
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #15
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "radio" "2020"
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #16
- 想查：Lillian Karabaic｜c4；计划不符
- 查询：Lillian Karabaic "financial advice" column 2023
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、计划不符、有证据不交卷。档位 无进展

## #17
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "management" "radio"
- 返回：新 1 旧 4
  - E1@17 [64896] Lillian Karabaic（XRAY.FM 前财务经理）6 月辞职，报道日期 2020-11-18（关于 Lillian Karabaic；c3+；推断）
- 处理：E1@17 没理会
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、放过线索、漏采证据、有证据不交卷。档位 无进展

## #18
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "last column" "financial"
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #19
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "Oh My Dollar" "last column" 2023
- 返回：新 0 旧 0
- 处理：无
- 答案链：Lillian Karabaic
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ A ✔(E1@1)
- 机制：原地打转、有证据不交卷。档位 无进展

