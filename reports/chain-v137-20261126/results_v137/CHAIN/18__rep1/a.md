# 18__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4
- 查询：founded annual bike ride 2008 presentation forum 2014 resigned management radio station 2020 financial advice column 2023
  - 拿到 E1@1 [48659] Ryan Iafigliola 于 2008 年创立了 Fuller Center Bicycle Adventure，这是一项年度自行车骑行活动。（关于 Ryan Iafigliola；c1+；直接）
  - 拿到 E2@1 [82645] Lillian Karabaic 在 2008 年组织了 Bowie vs. Prince 年度自行车骑行，满足条件 c1。（关于 Lillian Karabaic；c1+；直接）
  - 拿到 E3@1 [59199] John Karras co‑founded RAGBRAI, which began in 1973, not in 2008.（关于 John Karras；c1−；推断）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 判定：放过线索、放过正确线索

## #2
- 追：未知｜c3 c4
- 查询：resigned radio station 2020 financial advice column 2023
  - 拿到 E1@2 [23742] Lillian Karabaic 在 2023 年 3 月发表了多篇金融建议专栏文章。（关于 Lillian Karabaic；c4+；推断） ✓
  - 拿到 E2@2 [61893] Neal Larson 在 2020 年辞去了在 KID Newsradio 的职务。（关于 Neal Larson；c3+；直接）
  - 拿到 E3@2 [45974] 若该金融建议专栏是 “My Money, My Lifestyle”，Maya Fisher-French 写了最后一篇专栏，满足条件 c4。（关于 Maya Fisher-French；c4+；推断）
  - 现在接住：E2@1
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：有进展、放过线索、改正

## #3
- 追：Lillian Karabaic｜c3 c4
- 查询：Lillian Karabaic radio station 2020 resigned financial advice column 2023
- 候选线：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Lillian Karabaic[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：有证据不交卷

## #4
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic Oh My Dollar radio show resignation 2020
- 候选线：Lillian Karabaic（相连：radio station (management position)[c3]、financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Lillian Karabaic[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #5
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic 2020 resignation radio host
- 候选线：Lillian Karabaic（相连：radio station (management position)[c3]、financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Lillian Karabaic[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #6
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" 2020
- 候选线：Lillian Karabaic（相连：2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]、Lillian Karabaic[c1]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #7
- 追：Lillian Karabaic｜c2
- 查询：Lillian Karabaic forum 2014 presentation
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c3]、Lillian Karabaic[c2]、Lillian Karabaic[c4]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：有证据不交卷

## #8
- 追：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "last column" 2023
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c1 c2 c3 c4]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #9
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" radio
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c1 c2 c3 c4]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #10
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "2020" "resignation"
- 候选线：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、Lillian Karabaic[c1 c2 c3 c4]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #11
- 追：Lillian Karabaic｜c1
- 查询：Lillian Karabaic "Bowie vs Prince" 2008
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c1]、Bowie vs. Prince bike ride[c1]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：重复核实、有证据不交卷

## #12
- 追：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "financial" "column" 2023
- 候选线：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、Lillian Karabaic[c1]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #13
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "Oh My Dollar" "resigned"
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c1 c2 c3 c4]、Bowie vs. Prince bike ride[c1]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #14
- 追：Lillian Karabaic｜c2
- 查询：Lillian Karabaic "2014" forum presentation
- 候选线：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Lillian Karabaic[c1 c2 c3 c4]、2008 annual bike ride founding[c1]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #15
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "radio" "2020"
- 候选线：Lillian Karabaic（相连：Annual bike ride founded in 2008[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Bowie vs. Prince bike ride[c1]、Lillian Karabaic[c1 c2 c3 c4]、2008 annual bike ride founding[c1]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #16
- 追：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "financial advice" column 2023
- 候选线：Lillian Karabaic（相连：2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Annual bike ride founded in 2008[c1]、Bowie vs. Prince bike ride[c1]、Lillian Karabaic[c1 c2 c3 c4]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #17
- 追：Lillian Karabaic｜c3
- 查询：Lillian Karabaic "resigned" "management" "radio"
  - 拿到 E1@17 [64896] Lillian Karabaic 于2020年6月辞去电台的财务经理职务。（关于 Lillian Karabaic；c3+；推断） ✓
- 候选线：Lillian Karabaic（相连：Bowie vs. Prince bike ride[c1]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Annual bike ride founded in 2008[c1]、Lillian Karabaic[c1 c2 c3 c4]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ A ✔
- 判定：有进展、有证据不交卷

## #18
- 追：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "last column" "financial"
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c3 c4]、Bowie vs. Prince bike ride[c1]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

## #19
- 追：Lillian Karabaic｜c4
- 查询：Lillian Karabaic "Oh My Dollar" "last column" 2023
- 候选线：Lillian Karabaic（相连：Lillian Karabaic[c3 c4]、Bowie vs. Prince bike ride[c1]、2008 annual bike ride founding[c1]、2014 forum presentation[c2]、radio station (management position)[c3]、financial advice column[c4]、Annual bike ride founded in 2008[c1]、Oh My Dollar radio show[c3]）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ✔ A ✔
- 判定：原地打转、有证据不交卷

