# 506__rep1 · b

## #1
- 追：未知｜A
- 查询：short film 2018 13 minutes mom theatre audition son one-shot Alexa Mini
  - 拿到 E1@1 [37318] Maude 时长 10 分钟，不符合 13 分钟的要求。（关于 Maude；c2−；直接）
  - 拿到 E2@1 [37318] Maude 的情节是 Teeny 当保姆的故事，不符合母亲去试镜时发现儿子无人照看的情节。（关于 Maude；c3−；直接）
  - 拿到 E3@1 [37318] Baby Brother 时长 14 分钟，不符合 13 分钟的要求。（关于 Baby Brother；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #2
- 追：未知｜c1 c2 c3 c4 c5 A
- 查询：short film one shot Alexa Mini director architect 2018
  - 拿到 E1@2 [83893] 根据文档，'FORENSIC' 的时长不足 10 分钟，不符合 13 分钟的要求。（关于 FORENSIC；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c2 c3 c4 A
- 查询：short film mom audition son one take 2018
  - 拿到 E1@3 [51334] 该短片于 2018 年制作，时长 13 分钟。（关于 该短片；c2+；直接）
  - 拿到 E2@3 [51334] 该短片采用单镜头拍摄，使用 Alexa Mini，并在三个月排练后完成一次长镜头拍摄。（关于 该短片；c4+；直接）
- 候选线：Patision Avenue（相连：Patision Avenue[c1 c2 c3 c4 c5]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：Patision Avenue｜c1
- 查询：Patision Avenue Thanasis Neofotistos director architect
  - 拿到 E1@4 [89480] Thanasis Neofotistos 同时是电影导演和建筑师，满足导演也是建筑师的条件。（关于 Thanasis Neofotistos；c1+；直接） ✓
  - 拿到 E2@4 [89480] 短片《Patision Avenue》时长13分钟，制作于2018年，满足制作年份和时长的条件。（关于 Patision Avenue；c2+；直接） ✓
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c2]、Mother heading to theatre audition plot[c3]、Alexa Mini[c4]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ c5 ○ A ✔
- 判定：有进展

## #5
- 追：Sound designer (unspecified)｜c5
- 查询：Patision Avenue Leoforos Patision sound designer music education skip
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c2 c3 c5]、Alexa Mini[c4]、Mother heading to theatre audition plot[c3]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ c5 ○ A ✔
- 判定：—

## #6
- 追：Patision Avenue｜c3
- 查询：Patision Avenue Leoforos Patision plot mom audition son theatre play
- 候选线：Patision Avenue（相连：Patision Avenue[c1 c2 c3 c4 c5]、Leoforos Patision[c1 c2 c3 c4 c5]、Thanasis Neofotistos[c1]、Alexa Mini[c4]、Mother heading to theatre audition plot[c3]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ c5 ○ A ✔
- 判定：—

## #7
- 追：未知｜c5
- 查询：Patision Avenue sound designer composer music education
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c1 c2 c3 c4 c5]、Leoforos Patision[c1 c2 c3 c4 c5]、Alexa Mini[c4]、Mother heading to theatre audition plot[c3]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ✔ c3 ○ c4 ○ c5 ○ A ✔
- 判定：原地打转

