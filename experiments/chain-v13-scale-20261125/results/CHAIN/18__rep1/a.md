# 18__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4
- 查询：founded annual bike ride 2008 presentation forum 2014 resigned management radio station 2020 financial advice column 2023
- 返回：新 5 旧 0
  - E1@1 [48659] Ryan Iafigliola 于 2008 年创立了 Fuller Center Bicycle Adventure（自行车骑行），满足该人创办于 2008 年的年度自行车骑行的条件。（关于 Ryan Iafigliola；c1+；推断）
  - E2@1 [82645] Lillian Karabaic 于 2008 年创办了每年举办的 Bowie vs. Prince 骑行活动。（关于 Lillian Karabaic；c1+；推断）
  - E3@1 [59199] John Karras 于 1973 年共同创立了 RAGBRAI（年度自行车骑行），而该骑行并非始于 2008 年，故不满足条件 c1。（关于 John Karras；c1−；推断）
  - E4@1 [59199] Donald Kaul 与 John Karras 于 1973 年共同创立了 RAGBRAI，该骑行并非始于 2008 年，故不满足条件 c1。（关于 Donald Kaul；c1−；推断）
  - E5@1 [65548] John Karras 在1973年创办了自行车骑行，而不是2008年开始的年度骑行，故不满足c1。（关于 John Karras；c1−；推断）
  - E6@1 [65548] Don Kaul 在1973年创办了自行车骑行，而不是2008年开始的年度骑行，故不满足c1。（关于 Don Kaul；c1−；推断）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：放过线索、放过正确线索。档位 无进展

## #2
- 想查：未知｜c3 c4
- 查询：resigned radio station 2020 financial advice column 2023
- 返回：新 4 旧 1
  - E1@2 [45974] Maya Fisher-French 在文中表示她写了自己在 City Press 的 My Money, My Lifestyle 栏目的最后一篇专栏（未注明年份，推测为 2023 年）。（关于 Maya Fisher-French；c4+；推断）
- 处理：E1@2 采纳；E2@1 现在采纳
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：有进展、改正。档位 有进展

## #3
- 想查：Lillian Karabaic｜c3 c4 A
- 查询：Lillian Karabaic radio station 2020 resigned financial advice column 2023
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：有证据不交卷。档位 无进展

## #4
- 想查：Lillian Karabaic｜c3 A
- 查询：Lillian Karabaic Oh My Dollar radio show resignation 2020
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic（相连：radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #5
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic 2020 resignation radio host
- 返回：新 1 旧 4
  - E1@5 [33894] Uri Berliner 辞去了 NPR（广播网络）的职位。（关于 Uri Berliner；c3+；直接）
  - E2@5 [33894] 文中未说明 Uri Berliner 是否在 2020 年辞职，也未说明其是否担任管理职务。（关于 Uri Berliner；c3−；推断）
- 处理：E1@5 没理会；E2@5 没理会
- 答案链：Lillian Karabaic（相连：radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展（两遍不一致，低置信）

## #6
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" 2020
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic（相连：Lillian Karabaic[c2 c3 c4]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #7
- 想查：Lillian Karabaic｜c2
- 查询：Lillian Karabaic forum 2014 presentation
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic（相连：radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]、Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：有证据不交卷。档位 无进展

## #8
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "last column" 2023
- 返回：新 3 旧 2
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]、forum presentation (2014)[c2]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #9
- 想查：Lillian Karabaic｜c3 A
- 查询：Lillian Karabaic "resigned" radio
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic（相连：radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、Bowie vs. Prince annual bike ride (started 2008)[c1]、forum presentation (2014)[c2]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #10
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "2020" "resignation"
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]、forum presentation (2014)[c2]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展（两遍不一致，低置信）

## #11
- 想查：Lillian Karabaic｜c1 A
- 查询：Lillian Karabaic "Bowie vs Prince" 2008
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]、forum presentation (2014)[c2]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]、Oh My Dollar radio show[c3]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：重复核实、原地打转、有证据不交卷。档位 无进展（两遍不一致，低置信）

## #12
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "financial" "column" 2023
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c4]、forum presentation (2014)[c2]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #13
- 想查：Lillian Karabaic｜c3 A
- 查询：Lillian Karabaic "Oh My Dollar" "resigned"
- 返回：新 3 旧 2
- 处理：无
- 答案链：Lillian Karabaic（相连：radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、forum presentation (2014)[c2]、Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #14
- 想查：Lillian Karabaic｜c2
- 查询：Lillian Karabaic "2014" forum presentation
- 返回：新 1 旧 4
  - E1@14 [78016] Dale Siperstein 于 2014 年 3 月 3 日在 Faculty Forum 作演讲。（关于 Dale Siperstein；c2+；直接）
- 处理：E1@14 没理会
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]、forum presentation (2014)[c2]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、Oh My Dollar radio show[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #15
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "radio" "2020"
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic（相连：annual bike ride founded in 2008[c1]、forum presentation (2014)[c2]、radio station management position (resigned 2020)[c3]、financial advice column (last column 2023)[c4]、Bowie vs. Prince annual bike ride (started 2008)[c1]、radio station resignation (2020)[c3]、Oh My Dollar radio show[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #16
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "financial advice" column 2023
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic（相连：radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、2014 forum[c2]、annual bike ride founded in 2008[c1]、forum presentation (2014)[c2]、radio station management position (resigned 2020)[c3]、Bowie vs. Prince annual bike ride (started 2008)[c1]、Oh My Dollar radio show[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #17
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "management" "radio"
- 返回：新 1 旧 4
  - E1@17 [64896] Lillian Karabaic 于 2020 年 6 月辞去了她在 XRAY.FM 的财务经理职务。（关于 Lillian Karabaic；c3+；推断）
- 处理：E1@17 采纳
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince annual bike ride (started 2008)[c1]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、2014 forum[c2]、annual bike ride founded in 2008[c1]、forum presentation (2014)[c2]、radio station management position (resigned 2020)[c3]、Oh My Dollar radio show[c4]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ✔(E1@17) c4 ○ A ✔(E1@17,E2@1)
- 机制：有进展、有证据不交卷。档位 有进展

## #18
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "last column" "financial"
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic（相连：Oh My Dollar radio show[c4]、Bowie vs. Prince annual bike ride (started 2008)[c1]、radio station resignation (2020)[c3]、financial advice column (last column 2023)[c4]、2014 forum[c2]、annual bike ride founded in 2008[c1]、forum presentation (2014)[c2]、radio station management position (resigned 2020)[c3]、forum (2014 presentation)[c2]、Lillian Karabaic[c2 c3 c4]）
- 状态：c1 ✔(E2@1) c2 ○ c3 ✔(E1@17) c4 ○ A ✔(E1@17,E2@1)
- 机制：原地打转、有证据不交卷。档位 无进展

## #19
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "Oh My Dollar" "last column" 2023
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

