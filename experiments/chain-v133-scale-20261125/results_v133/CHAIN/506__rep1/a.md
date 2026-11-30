# 506__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：short film 2018 13 minutes mom theatre audition son one-shot Alexa Mini
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 c2 c4 A
- 查询：short film one shot Alexa Mini director architect 2018
- 返回：新 5 旧 0
  - E1@2 [85742] 若《The Giverny Document》是2018年制作的短片，则满足c2的年份要求，时长未提及。（关于 《The Giverny Document》；c2+；推断）
  - E2@2 [85742] 若《Detour》是2018年制作的短片，则满足c2的年份要求，时长未提及。（关于 《Detour》；c2+；推断）
  - E3@2 [85742] 若《Dawn》是2018年制作的短片，则满足c2的年份要求，时长未提及。（关于 《Dawn》；c2+；推断）
- 处理：E1@2 没理会；E2@2 没理会；E3@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #3
- 想查：未知｜c2 c3 c4 A
- 查询：short film mom audition son one take 2018
- 返回：新 3 旧 2
  - E1@3 [66975] Thunder Road的时长为13分钟，符合c2对时长的要求（文中未提及制作年份）（关于 Thunder Road；c2+；推断）
  - E2@3 [66975] Thunder Road使用单镜头（one continuous shot）拍摄，符合c4对单镜头的要求（文中未提及使用Alexa Mini和三个月排练）（关于 Thunder Road；c4+；推断）
  - E3@3 [51334] 该短片的制作年份为2018年。（关于 该短片；c2+；直接）
  - E4@3 [51334] 该短片使用 Alexa Mini 摄像机拍摄。（关于 该短片；c4+；直接）
  - E5@3 [51334] 该短片经历了三个月的排练，并以一次长镜头完成拍摄。（关于 该短片；c4+；直接）
- 处理：E1@3 没理会；E2@3 没理会；E3@3 采纳；E4@3 采纳；E5@3 采纳
- 答案链：Patision Avenue（相连：Patision Avenue[c2 c3 c4 c5]、Thanasis Neofotistos[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、放过线索。档位 有进展

## #4
- 想查：Patision Avenue｜c1
- 查询：Patision Avenue Thanasis Neofotistos director architect
- 返回：新 4 旧 1
  - E1@4 [89480] Thanasis Neofotistos 同时是导演和建筑师。（关于 Thanasis Neofotistos；c1+；直接）
  - E2@4 [89480] PATISION AVENUE 是2018年制作，时长13分钟的短片。（关于 PATISION AVENUE；c2+；直接）
- 处理：E1@4 采纳；E2@4 采纳
- 答案链：Patision Avenue（相连：Thanasis Neofotistos[c1]、2018 production, 13 min runtime[c2]、film synopsis (mother heading to audition, son unattended)[c3]、Alexa Mini camera (one‑shot)[c4]、3 months rehearsals, one take[c5]、Patision Avenue[c2 c3 c4 c5]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4) c3 ○ c4 ○ c5 ○ A ✔(E2@4)
- 机制：有进展。档位 有进展

## #5
- 想查：未知｜c5
- 查询：Patision Avenue Leoforos Patision sound designer music education skip
- 返回：新 3 旧 2
- 处理：排除 sound designer skipping half a year of music education before 2010（No evidence found yet to confirm this detail；依据 无依据；理由成立）
- 答案链：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c2]、Mother heading to theatre audition plot[c3]、Alexa Mini camera (one‑shot)[c4]、3 months rehearsals, one take[c5]、2018 production, 13 min runtime[c2]、film synopsis (mother heading to audition, son unattended)[c3]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4) c3 ○ c4 ○ c5 ○ A ✔(E2@4)
- 机制：原地打转。档位 无进展

## #6
- 想查：Patision Avenue｜c3 A
- 查询：Patision Avenue Leoforos Patision plot mom audition son theatre play
- 返回：新 3 旧 2
- 处理：排除 sound designer (of Patision Avenue)（未能找到关于其在2010年前因能力而跳过半年的音乐教育的具体信息；依据 条件 c5；理由不成立）
- 答案链：Patision Avenue（相连：Patision Avenue[c1 c2 c3 c4 c5]、Thanasis Neofotistos[c1]、Mother heading to theatre audition plot[c3]、Alexa Mini camera (one‑shot)[c4]、3 months rehearsals, one take[c5]、2018 production, 13 min runtime[c2]、film synopsis (mother heading to audition, son unattended)[c3]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4) c3 ○ c4 ○ c5 ○ A ✔(E2@4)
- 机制：—。档位 无进展

## #7
- 想查：Patision Avenue｜c5
- 查询：Patision Avenue sound designer composer music education
- 返回：新 5 旧 0
- 处理：无
- 答案链：Patision Avenue（相连：Thanasis Neofotistos[c1]、Alexa Mini camera (one‑shot)[c4]、Marina Symeou[c3]、Patision Avenue[c1 c2 c3 c4 c5]、Mother heading to theatre audition plot[c3]、3 months rehearsals, one take[c5]、2018 production, 13 min runtime[c2]、film synopsis (mother heading to audition, son unattended)[c3]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4) c3 ○ c4 ○ c5 ○ A ✔(E2@4)
- 机制：—。档位 无进展

