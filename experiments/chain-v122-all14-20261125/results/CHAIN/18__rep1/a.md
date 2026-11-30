# 18__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 A
- 查询：founded annual bike ride 2008 presentation forum 2014 resigned management radio station 2020 financial advice column 2023
- 返回：新 5 旧 0
  - E1@1 [48659] Ryan Iafigliola 于 2008 年创立了 Fuller Center Bicycle Adventure，后发展为年度骑行。（关于 Ryan Iafigliola；c1+；推断）
- 处理：E1@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：放过线索。档位 无进展

## #2
- 想查：未知｜c3 c4 A
- 查询：resigned radio station 2020 financial advice column 2023
- 返回：新 4 旧 1
  - E1@2 [61893] Neal Larson 在 2020 年因与管理层意见不合而辞去了在 KID Newsradio 的主持人职务。（关于 Neal Larson；c3+；推断）
  - E2@2 [61893] Julie Mason 在 2020 年因与管理层意见不合而辞去了在 KID Newsradio 的主持人职务。（关于 Julie Mason；c3+；推断）
- 处理：E1@2 没理会；E2@2 没理会
- 答案链：Lillian Karabaic（相连：annual bike ride founded in 2008[c1]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：Lillian Karabaic｜c3 c4 A
- 查询：Lillian Karabaic radio station 2020 resigned financial advice column 2023
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]、annual bike ride founded in 2008[c1]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有证据不交卷。档位 无进展

## #4
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic Oh My Dollar radio show resignation 2020
- 返回：新 2 旧 3
  - E1@4 [76922] Jon King 于 2022 年在 WHMI 辞去管理职位（关于 Jon King；c3−；直接）
- 处理：E1@4 没理会
- 答案链：Lillian Karabaic（相连：radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]、annual bike ride founded in 2008[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #5
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic 2020 resignation radio host
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic（相连：Lillian Karabaic[c3 c4]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]、annual bike ride founded in 2008[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #6
- 想查：Lillian Karabaic｜c3 A
- 查询：Lillian Karabaic "resigned" 2020
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic（相连：annual bike ride founded in 2008[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Lillian Karabaic[c3 c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #7
- 想查：Lillian Karabaic｜c2
- 查询：Lillian Karabaic forum 2014 presentation
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic（相连：Lillian Karabaic[c1 c2 c3 c4]、annual bike ride founded in 2008[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有证据不交卷。档位 无进展

## #8
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "last column" 2023
- 返回：新 3 旧 2
- 处理：无
- 答案链：Lillian Karabaic（相连：Lillian Karabaic[c2 c3 c4]、annual bike ride founded in 2008[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #9
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" radio
- 返回：新 1 旧 4
- 处理：无
- 答案链：Lillian Karabaic（相连：Lillian Karabaic[c1 c2 c3 c4]、annual bike ride founded in 2008[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #10
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "2020" "resignation"
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Lillian Karabaic[c1 c2 c3 c4]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #11
- 想查：Lillian Karabaic｜c1 A
- 查询：Lillian Karabaic "Bowie vs Prince" 2008
- 返回：新 4 旧 1
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Lillian Karabaic[c1 c2 c3 c4]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #12
- 想查：Lillian Karabaic｜c4 A
- 查询：Lillian Karabaic "financial" "column" 2023
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Lillian Karabaic[c1 c2 c3 c4]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #13
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "Oh My Dollar" "resigned"
- 返回：新 3 旧 2
- 处理：无
- 答案链：Lillian Karabaic（相连：Lillian Karabaic[c1 c2 c3 c4]、Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #14
- 想查：Lillian Karabaic｜c2
- 查询：Lillian Karabaic "2014" forum presentation
- 返回：新 1 旧 4
  - E1@14 [78016] Dale Siperstein 于 2014 年在论坛上做了演讲。（关于 Dale Siperstein, Ph.D.；c2+；直接）
- 处理：E1@14 没理会
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Lillian Karabaic[c1 c2 c3 c4]、2014 forum presentation[c2]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #15
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "radio" "2020"
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、Lillian Karabaic[c1 c2 c3 c4]、2014 forum presentation[c2]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #16
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "financial advice" column 2023
- 返回：新 0 旧 5
- 处理：无
- 答案链：Lillian Karabaic（相连：Lillian Karabaic[c1 c2 c3 c4]、Bowie vs. Prince bike ride[c1]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、2014 forum presentation[c2]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：原地打转、有证据不交卷。档位 无进展

## #17
- 想查：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "management" "radio"
- 返回：新 1 旧 4
  - E1@17 [64896] Lillian Karabaic 于2020年6月辞去XRAY.FM的财务经理职务。（关于 Lillian Karabaic；c3+；推断）
- 处理：E1@17 采纳
- 答案链：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、Lillian Karabaic[c1 c2 c3 c4]、radio station management position resignation in 2020[c3]、financial advice column last column in 2023[c4]、2014 forum presentation[c2]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]、Oh My Dollar financial advice column[c4]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@17) c4 ○ A ✔(E1@17)
- 机制：有进展、有证据不交卷。档位 有进展

## #18
- 想查：Lillian Karabaic｜c4 A
- 查询：Lillian Karabaic "last column" "financial"
- 返回：新 2 旧 3
- 处理：无
- 答案链：Lillian Karabaic（相连：radio station management position resignation in 2020[c3]、Oh My Dollar financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Lillian Karabaic[c1 c2 c3 c4]、financial advice column last column in 2023[c4]、2014 forum presentation[c2]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@17) c4 ○ A ✔(E1@17)
- 机制：原地打转、有证据不交卷。档位 无进展

## #19
- 想查：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "Oh My Dollar" "last column" 2023
- 返回：新 0 旧 0
- 处理：无
- 答案链：Lillian Karabaic（相连：radio station management position resignation in 2020[c3]、Oh My Dollar financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Lillian Karabaic[c1 c2 c3 c4]、financial advice column last column in 2023[c4]、2014 forum presentation[c2]、annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]）
- 状态：c1 ○ c2 ○ c3 ✔(E1@17) c4 ○ A ✔(E1@17)
- 机制：原地打转、有证据不交卷。档位 无进展

