# 506__rep1 · b

## #1
- 追：未知｜c2 c3 c4
- 查询：short film 2018 13 minutes mom theatre audition son one-shot Alexa Mini
  - 拿到 E1@1 [37318] 《Maude》时长 10 分钟，不符合 13 分钟的要求。（关于 Maude；c2−；直接）
  - 拿到 E2@1 [37318] 《Baby Brother》时长 14 分钟，不符合 13 分钟的要求。（关于 Baby Brother；c2−；直接）
  - 拿到 E3@1 [37318] 《The Burden》时长 14 分钟，不符合 13 分钟的要求。（关于 The Burden；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #2
- 追：未知｜c1 c2 c4
- 查询：short film one shot Alexa Mini director architect 2018
  - 拿到 E1@2 [77294] 句子 77294-6 表明导演是 León Siminiani，而建筑师是 Ana García López，暗示导演并非建筑师。（关于 León Siminiani；c1−；推断）
  - 拿到 E2@2 [77294] 句子 77294-14 说明该短片时长为 30 分钟，而条件要求 13 分钟。（关于 《Arquitectura emocional 1959》；c2−；直接）
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c2 c3 c4
- 查询：short film mom audition son one take 2018
  - 拿到 E1@3 [51334] 该短片于 2018 年制作，符合 c2 条件中的年份要求。（关于 该短片；c2+；直接）
  - 拿到 E2@3 [51334] 该短片时长 13 分钟，符合 c2 条件中的时长要求。（关于 该短片；c2+；直接）
  - 拿到 E3@3 [51334] 该短片使用 Alexa Mini 拍摄，且在三个月排练后以单镜头一次拍摄完成，符合 c4 条件。（关于 该短片；c4+；直接）
- 候选线：Patision Avenue（相连：Patision Avenue[c1 c2 c3 c4 c5]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：Patision Avenue｜c1；Thanasis Neofotistos｜c1
- 查询：Patision Avenue Thanasis Neofotistos director architect
  - 拿到 E1@4 [89480] Patision Avenue 的导演 Thanasis Neofotistos 同时是建筑师，满足条件 c1。（关于 Patision Avenue；c1+；推断） ✓
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c2]、Mother heading to theatre audition plot[c3]、Alexa Mini[c4]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ A ✔
- 判定：有进展

## #5
- 追：Patision Avenue｜c5
- 查询：Patision Avenue Leoforos Patision sound designer music education skip
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c2 c3 c5]、Alexa Mini[c4]、Mother heading to theatre audition plot[c3]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ A ✔
- 判定：—

## #6
- 追：Patision Avenue｜c3；Leoforos Patision｜c3
- 查询：Patision Avenue Leoforos Patision plot mom audition son theatre play
- 候选线：Patision Avenue（相连：Patision Avenue[c1 c2 c3 c4 c5]、Leoforos Patision[c1 c2 c3 c4 c5]、Thanasis Neofotistos[c1]、Alexa Mini[c4]、Mother heading to theatre audition plot[c3]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ A ✔
- 判定：—

## #7
- 追：未知｜（没问）
- 查询：Patision Avenue sound designer composer music education
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c1 c2 c3 c4 c5]、Leoforos Patision[c1 c2 c3 c4 c5]、Alexa Mini[c4]、Mother heading to theatre audition plot[c3]、3 months rehearsals and one‑take shooting[c4]、Sound designer (unspecified)[c5]）
- 条件：c1 ✔ c2 ○ c3 ○ c4 ○ c5 ○ A ✔
- 判定：查没问的

