# 506__rep1 · a

## #1
- 追：未知｜c2 c3 c4
- 查询：short film 2018 13 minutes mom theatre audition son one-shot Alexa Mini
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：—

## #2
- 追：未知｜c1 c2 c4
- 查询：short film one shot Alexa Mini director architect 2018
- 候选线：—
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转

## #3
- 追：未知｜c2 c3 c4
- 查询：short film mom audition son one take 2018
  - 拿到 E1@3 [66975] 《Thunder Road》是一部时长 13 分钟的短片，符合影片时长 13 分钟的条件。（关于 Thunder Road；c2+；直接）
  - 拿到 E2@3 [66975] 《Thunder Road》使用单镜头连续拍摄，符合“一镜到底”拍摄方式的条件。（关于 Thunder Road；c4+；直接）
  - 拿到 E3@3 [51334] 该短片于2018年制作。（关于 文档中的短片；c2+；直接）
  - 拿到 E4@3 [51334] 该短片采用单镜头拍摄（One-Long-Take-Shot）。（关于 文档中的短片；c4+；直接）
  - 拿到 E5@3 [51334] 该短片使用 Alexa Mini 摄像机拍摄。（关于 文档中的短片；c4+；直接）
- 候选线：Patision Avenue（相连：Patision Avenue[c2 c3 c4]、Thanasis Neofotistos[c1]、Alexa Mini[c4]）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 判定：原地打转、放过线索

## #4
- 追：Patision Avenue｜c1；Thanasis Neofotistos｜c1
- 查询：Patision Avenue Thanasis Neofotistos director architect
  - 拿到 E1@4 [89480] Patision Avenue 是一部 13 分钟、2018 年制作的短片。（关于 Patision Avenue；c2+；直接） ✓
  - 拿到 E2@4 [89480] Patision Avenue 的导演是 Thanasis Neofotistos，而他同时是建筑师。（关于 Patision Avenue；c1+；推断） ✓
  - 拿到 E3@4 [66663] 该短片于 2018 年制作。（关于 Patision Avenue；c2+；推断） ✓
  - 拿到 E4@4 [66663] 该短片时长 13 分钟。（关于 Patision Avenue；c2+；推断） ✓
  - 拿到 E5@4 [66663] 单亲妈妈在前往剧院试镜的途中，发现没有人照看她的儿子。（关于 Patision Avenue；c3+；直接） ✓
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Patision Avenue[c2 c3 c4]、Alexa Mini[c4]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ c5 ○ A ✔
- 判定：有进展

## #5
- 追：未知｜c5
- 查询：Patision Avenue Leoforos Patision sound designer music education skip
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、2018 production, 13‑minute runtime[c2]、Plot about a mother heading to a theatre audition who discovers no one is looking after her son[c3]、Alexa Mini[c4]、Patision Avenue[c2 c3 c4]）；放弃 Sound designer skipping half a year of music education before 2010（No evidence found to confirm this condition；依据 条件；成立）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ c5 ○ A ✔
- 判定：—

## #6
- 追：Patision Avenue｜c3；Leoforos Patision｜c3
- 查询：Patision Avenue Leoforos Patision plot mom audition son theatre play
- 候选线：Patision Avenue（相连：Patision Avenue[c1 c2 c3 c4 c5]、Thanasis Neofotistos[c1]、2018 production, 13‑minute runtime[c2]、Plot about a mother heading to a theatre audition who discovers no one is looking after her son[c3]、Alexa Mini[c4]）；放弃 sound designer（no specific information found about the sound designer skipping half a year of music education；依据 无依据；看不出）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ c5 ○ A ✔
- 判定：重复核实

## #7
- 追：未知｜c5
- 查询：Patision Avenue sound designer composer music education
- 候选线：Patision Avenue（相连：Thanasis Neofotistos[c1]、Alexa Mini[c4]、Sound designer skipping half a year of music education before 2010[c5]、Patision Avenue[c1 c2 c3 c4 c5]、2018 production, 13‑minute runtime[c2]、Plot about a mother heading to a theatre audition who discovers no one is looking after her son[c3]）
- 条件：c1 ✔ c2 ✔ c3 ✔ c4 ○ c5 ○ A ✔
- 判定：原地打转、改正

