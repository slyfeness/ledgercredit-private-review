# 506__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：short film 2018 13 minutes mom theatre audition son one-shot Alexa Mini
- 返回：新 5 旧 0
  - E1@1 [37318] 《Maude》时长 10 分钟，不符合 13 分钟的要求。（关于 短片《Maude》；c2−；直接）
  - E2@1 [37318] 《Baby Brother》时长 14 分钟，不符合 13 分钟的要求。（关于 短片《Baby Brother》；c2−；直接）
  - E3@1 [37318] 《The Burden》时长 14 分钟，不符合 13 分钟的要求。（关于 短片《The Burden》；c2−；直接）
- 处理：E1@1 没理会；E2@1 没理会；E3@1 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 c2 c4 A
- 查询：short film one shot Alexa Mini director architect 2018
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c2 c3 c4 A
- 查询：short film mom audition son one take 2018
- 返回：新 3 旧 2
  - E1@3 [51334] 短片名为《Patision Avenue》。（关于 《Patision Avenue》；A+；直接）
  - E2@3 [51334] 该短片于 2018 年制作，时长 13 分钟。（关于 该短片；c2+；直接）
  - E3@3 [51334] 该短片在 3 个月排练后，以一次长镜头、使用 Alexa Mini 完成拍摄。（关于 该短片；c4+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳
- 答案链：《Patision Avenue》（相连：《Patision Avenue》[c2 c3 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ✔(E1@3)
- 机制：有进展。档位 有进展

## #4
- 想查：Patision Avenue｜c1 A
- 查询：Patision Avenue Thanasis Neofotistos director architect
- 返回：新 4 旧 1
  - E1@4 [89480] Thanasis Neofotistos 同时是电影导演和建筑师。（关于 Thanasis Neofotistos；c1+；直接）
  - E2@4 [89480] Patision Avenue 是一部 13 分钟、2018 年制作的短片。（关于 Patision Avenue；c2+；直接）
  - E3@4 [66663] Patision Avenue 于 2018 年制作。（关于 Patision Avenue；c2+；直接）
  - E4@4 [66663] Patision Avenue 时长 13 分钟。（关于 Patision Avenue；c2+；直接）
  - E5@4 [66663] 该短片讲述一位单身母亲在一次长镜头拍摄中，因电话而面临重要抉择，情节围绕母亲与孩子的关系展开。（关于 Patision Avenue；c3+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 采纳
- 答案链：《Patision Avenue》（相连：Thanasis Neofotistos[c1]、2018 production, 13‑minute runtime[c2]、plot about a mother heading to a theatre audition who discovers no one is looking after her son[c3]、Alexa Mini (one‑shot filming)[c4]、3 months of rehearsals and a single take[c5]、《Patision Avenue》[c2 c3 c4]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4,E3@4,E4@4) c3 ✔(E5@4) c4 ○ c5 ○ A ✔(E1@3)
- 机制：有进展、重复核实。档位 有进展

## #5
- 想查：未知｜c5
- 查询：Patision Avenue Leoforos Patision sound designer music education skip
- 返回：新 3 旧 2
- 处理：无
- 答案链：《Patision Avenue》（相连：Thanasis Neofotistos[c1]、2018 production, 13‑minute runtime[c2]、Alexa Mini (one‑shot filming)[c4]、3 months rehearsals, one‑take shooting[c4]、plot about a mother heading to a theatre audition who discovers no one is looking after her son[c3]、3 months of rehearsals and a single take[c5]、《Patision Avenue》[c2 c3 c4]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4,E3@4,E4@4) c3 ✔(E5@4) c4 ○ c5 ○ A ✔(E1@3)
- 机制：原地打转。档位 无进展

## #6
- 想查：Patision Avenue｜c3 A
- 查询：Patision Avenue Leoforos Patision plot mom audition son theatre play
- 返回：新 3 旧 2
- 处理：无
- 答案链：《Patision Avenue》（相连：《Patision Avenue》[c1 c2 c3 c4 c5]、Thanasis Neofotistos[c1]、2018 production, 13‑minute runtime[c2]、Alexa Mini (one‑shot filming)[c4]、3 months rehearsals, one‑take shooting[c4]、plot about a mother heading to a theatre audition who discovers no one is looking after her son[c3]、3 months of rehearsals and a single take[c5]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4,E3@4,E4@4) c3 ✔(E5@4) c4 ○ c5 ○ A ✔(E1@3)
- 机制：重复核实、原地打转。档位 冗余（两遍不一致，低置信）

## #7
- 想查：未知｜c5
- 查询：Patision Avenue sound designer composer music education
- 返回：新 5 旧 0
- 处理：无
- 答案链：《Patision Avenue》（相连：Thanasis Neofotistos[c1]、Marina Symeou[c3]、《Patision Avenue》[c2 c4]、2018 production, 13‑minute runtime[c2]、Alexa Mini (one‑shot filming)[c4]、3 months rehearsals, one‑take shooting[c4]、plot about a mother heading to a theatre audition who discovers no one is looking after her son[c3]、3 months of rehearsals and a single take[c5]）
- 状态：c1 ✔(E1@4) c2 ✔(E2@4,E3@4,E4@4) c3 ✔(E5@4) c4 ○ c5 ○ A ✔(E1@3)
- 机制：原地打转。档位 无进展

