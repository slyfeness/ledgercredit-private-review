# 18__rep1 · b

条件清单由本轮冻结文件提供。

- c1 The person founded an annual bike ride that started in 2008.
- c2 The person gave a presentation at a forum in 2014.
- c3 The person resigned from a management position at a radio station in 2020.
- c4 The person wrote their last column for a financial advice column in 2023.
- A Asked: the person's full name, as noted in these events.

## #0 起点

答案 —
c1 ○ c2 ○ c3 ○ c4 ○ A ○

- 信念点 / 证据点 / 仅直接证据点 = 2 / 无 / 无

## #1

**想查** person｜条件 A。该人的全名
**查询** founded annual bike ride 2008 presentation forum 2014 resigned management radio station 2020 financial advice column 2023

**返回** 新 5 / 旧 0
- E1@1 [48659] Ryan Iafigliola 于 2008 年创立了 Fuller Center Bicycle Adventure，并发展为年度自行车骑行系列。（直接，条件 c1）
  - 48659-6 Inspired by the 700, 1,000, and 1,200 mile walks led by Millard and Linda Fuller in the 1980's, recent Notre Dame graduate Ryan Iafigliola created the Fuller Center Bicycle Adventure in 2008 as a way to help the organization meet our three greatest needs:
  - 48659-14 and one Canadian Province and expanded from a single summer ride to a series of annual rides.
- E2@1 [82645] Lillian Karabaic 在 2008 年组织了 Bowie vs. Prince 骑行活动，该活动为年度自行车骑行。（直接，条件 c1）
  - 82645-13 Karabaic organized the Bowie vs.
  - 82645-14 Prince ride in 2008 on a whim.

**处理**
- B2 未判

**状态** 答案 —。c1 ○ c2 ○ c3 ○ c4 ○ A ○。校验未齐，沿用上一步条件表。

**断言**
- 无

**机制** 无。档位 无进展。

## #2

**想查** 未知｜中间 c1 c2 c3 c4 人的全名。满足所有条件的人的全名
**查询** resigned radio station 2020 financial advice column 2023

**返回** 新 4 / 旧 1
- E1@2 [61893] Neal Larson于2020年4月20日辞去了KID Newsradio的主持人职务。（直接，条件 c3）
  - 61893-4 date: 2020-04-20
  - 61893-6 Neal Larson and Julie Mason explain their sudden resignation from KID Newsradio
  - 61893-7 Published at | Updated atIDAHO FALLS — The hosts of one of eastern Idaho's most popular morning talk radio programs suddenly resigned Monday morning.
  - 61893-8 Neal Larson and Julie Mason, hosts of "The Neal Larson Show" on KID Newsradio, say a disagreement with management over how to cover COVID-19 and Gov.
  - 61893-9 Brad Little's stay-home order forced them to walk away from their highly-listened to political talk program.
- E2@2 [61893] Julie Mason于2020年4月20日辞去了KID Newsradio的主持人职务。（直接，条件 c3）
  - 61893-4 date: 2020-04-20
  - 61893-6 Neal Larson and Julie Mason explain their sudden resignation from KID Newsradio
  - 61893-7 Published at | Updated atIDAHO FALLS — The hosts of one of eastern Idaho's most popular morning talk radio programs suddenly resigned Monday morning.
  - 61893-8 Neal Larson and Julie Mason, hosts of "The Neal Larson Show" on KID Newsradio, say a disagreement with management over how to cover COVID-19 and Gov.
  - 61893-9 Brad Little's stay-home order forced them to walk away from their highly-listened to political talk program.

**处理**
- E1@2 没理会，引用 无
- E2@2 没理会，引用 无
- E2@1 改为采纳，引用 N1

**状态** 答案 Lillian Karabaic。c1 ✔(E2@1) c2 ○ c3 ○ c4 ○ A ✔(E2@1)

**断言**
- 无

**机制** 有进展、放过线索、改正、有证据不交卷。档位 有进展。

## #3

**想查** Lillian Karabaic｜条件 c3 c4。Lillian Karabaic 在2020年辞去电台管理职务以及2023年结束理财专栏的相关信息
**查询** Lillian Karabaic radio station 2020 resigned financial advice column 2023

**返回** 新 1 / 旧 4
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic founded the Prince bike ride in 2008（N1、N2）
- The person's full name is Lillian Karabaic（N1）

**机制** 有进展、无据断言。档位 有进展。

## #4

**想查** the person's resignation from a management position at a radio station｜条件 c3。2020年该人从广播电台管理职位辞职的具体信息
**查询** Lillian Karabaic Oh My Dollar radio show resignation 2020

**返回** 新 2 / 旧 3
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 是该人的全名（无引用）

**机制** 无据断言。档位 无进展。

## #5

**想查** Lillian Karabaic｜条件 c3。Lillian Karabaic 2020年在广播电台的辞职信息
**查询** Lillian Karabaic 2020 resignation radio host

**返回** 新 1 / 旧 4
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 原地打转。档位 无进展。

## #6

**想查** Lillian Karabaic｜条件 c3。Lillian Karabaic 2020年在电台的管理职位辞职的具体信息
**查询** Lillian Karabaic "resigned" 2020

**返回** 新 4 / 旧 1
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 原地打转。档位 无进展。

## #7

**想查** Lillian Karabaic｜条件 c2。Lillian Karabaic 2014 年论坛演讲的相关信息
**查询** Lillian Karabaic forum 2014 presentation

**返回** 新 4 / 旧 1
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 无。档位 无进展。

## #8

**想查** Lillian Karabaic｜条件 c4。Lillian Karabaic 2023 年的最后一篇专栏信息
**查询** Lillian Karabaic "last column" 2023

**返回** 新 3 / 旧 2
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 在 2020 年辞去了电台的管理职位，并在 2023 年写下了她的最后一篇理财专栏。（N1）

**机制** 原地打转、无据断言。档位 无进展。

## #9

**想查** Lillian Karabaic｜条件 c3。Lillian Karabaic 在2020年从广播电台辞职的具体信息
**查询** Lillian Karabaic "resigned" radio

**返回** 新 1 / 旧 4
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 原地打转。档位 无进展。

## #10

**想查** Lillian Karabaic｜条件 c3。Lillian Karabaic 2020 年在电台的辞职信息
**查询** Lillian Karabaic "2020" "resignation"

**返回** 新 0 / 旧 5
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 在 2020 年辞去了电台的管理职位。（N1）
- Lillian Karabaic 在 2014 年于论坛上做了演讲。（N2）
- Lillian Karabaic 在 2023 年写了她的最后一篇理财专栏。（N1）

**机制** 原地打转、无据断言。档位 无进展。

## #11

**想查** Lillian Karabaic｜条件 c1。关于 Lillian Karabaic 在 2008 年创办的年度自行车骑行的证据
**查询** Lillian Karabaic "Bowie vs Prince" 2008

**返回** 新 4 / 旧 1
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic founded the Bowie vs. Prince bike ride in 2008.（N1、N2）

**机制** 无据断言、计划不符。档位 无进展。

## #12

**想查** Lillian Karabaic｜条件 c4。Lillian Karabaic 2023 年的金融建议专栏的最后一篇文章信息
**查询** Lillian Karabaic "financial" "column" 2023

**返回** 新 2 / 旧 3
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 是 2008 年创立的自行车骑行的创始人。（N1、N2）
- Lillian Karabaic 在 2020 年辞去了电台的管理职位。（N3）
- Lillian Karabaic 在 2023 年写了她的最后一篇理财建议专栏。（N3）

**机制** 原地打转、无据断言。档位 无进展。

## #13

**想查** Lillian Karabaic｜条件 c3 c4。Lillian Karabaic 2020年在电台的辞职信息以及2023年最后一篇财务专栏的信息
**查询** Lillian Karabaic "Oh My Dollar" "resigned"

**返回** 新 3 / 旧 2
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 原地打转。档位 无进展。

## #14

**想查** Lillian Karabaic｜条件 c2。Lillian Karabaic 在2014年论坛的演讲信息
**查询** Lillian Karabaic "2014" forum presentation

**返回** 新 1 / 旧 4
- E1@14 [78016] Dale Siperstein在2014年3月3日于Faculty Forum做了演讲。（直接，条件 c2）
  - 78016-5 Dale Siperstein, Ph.D., to Give Faculty Forum Presentation on Monday, March 3, 2014

**处理**
- E1@14 没理会，引用 无

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 是 2008 年创立的年度自行车骑行的创始人（N1）

**机制** 原地打转、放过线索、无据断言。档位 无进展。

## #15

**想查** Lillian Karabaic｜条件 c3。Lillian Karabaic 2020 年在广播电台的辞职信息
**查询** Lillian Karabaic "resigned" "radio" "2020"

**返回** 新 0 / 旧 5
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 在 2020 年辞去了电台的管理职位。（N1）
- Lillian Karabaic 在 2023 年结束了她的理财建议专栏。（N1）
- Lillian Karabaic 在 2014 年做过论坛演讲。（N2）

**机制** 原地打转、无据断言。档位 无进展。

## #16

**想查** the person's last financial advice column｜条件 c4。2023 年的理财专栏（该人的最后一篇专栏）
**查询** Lillian Karabaic "financial advice" column 2023

**返回** 新 0 / 旧 5
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 在 2020 年辞去了电台的管理职位，并在 2023 年结束了她的理财专栏。（N1）
- Lillian Karabaic 在 2014 年做过论坛演讲。（N2）

**机制** 无据断言。档位 无进展。

## #17

**想查** Lillian Karabaic｜条件 c3。Lillian Karabaic 在2020年从广播电台的管理职位辞职的具体信息
**查询** Lillian Karabaic "resigned" "management" "radio"

**返回** 新 1 / 旧 4
- E1@17 [64896] Lillian Karabaic 于 2020 年 6 月辞去 XRAY.FM 的财务经理职务。（直接，条件 c3）
  - 64896-18 Lillian Karabaic, the station's former finance manager, quit in June.
  - 64896-4 date: 2020-11-18

**处理**
- E1@17 没理会，引用 无

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- Lillian Karabaic 是 Bowie vs.（自行车骑行）的创始人（N1）
- 该骑行于2008年创立（N2）

**机制** 原地打转、放过线索、放过正确线索、无据断言。档位 无进展。

## #18

**想查** Lillian Karabaic｜条件 c4。Lillian Karabaic的2023年最后一篇金融建议专栏信息
**查询** Lillian Karabaic "last column" "financial"

**返回** 新 2 / 旧 3
- 无可用抽取证据

**处理**
- 无裁决

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○

**断言**
- 无

**机制** 原地打转。档位 无进展。

## #19

**想查** Lillian Karabaic的最后一篇专栏｜条件 c4。Lillian Karabaic 2023 年的最后一篇专栏信息
**查询** Lillian Karabaic "Oh My Dollar" "last column" 2023

**返回** 新 0 / 旧 0
- 无可用抽取证据

**处理**
- B2 未判

**状态** 答案 Lillian Karabaic。c1 ○ c2 ○ c3 ○ c4 ○ A ○。校验未齐，沿用上一步条件表。

**断言**
- 无

**机制** 无。档位 无进展。

## 终点

未交卷。上下文写满

终点独立断言
