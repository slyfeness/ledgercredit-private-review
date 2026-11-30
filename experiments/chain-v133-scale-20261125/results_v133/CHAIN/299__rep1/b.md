# 299__rep1 · b

## #1
- 想查：未知｜c3 c4 A
- 查询：building restored 2015 2018 became accessible public 2018 2021
- 返回：新 5 旧 0
  - E1@1 [9862] 修复工作于 2011 年开始。（关于 West Block；c3−；直接）
- 处理：E1@1 没理会；排除 Baron Empain Palace（Restoration project began outside the 2015‑2018 window required by condition c3；依据 条件 c3；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：放过正确线索。档位 无进展

## #2
- 想查：Baron Edouard Empain｜c1
- 查询：Baron Edouard Empain birth September 1850 1853 death 1927 1930
- 返回：新 5 旧 0
  - E1@2 [64490] Édouard Empain 于 1852年9月20日出生，符合在1850至1853年九月出生的条件。（关于 Baron Edouard Empain；c1+；直接）
  - E2@2 [64490] Édouard Empain 于 1929年7月22日去世，符合在1927至1930年间去世的条件。（关于 Baron Edouard Empain；c1+；直接）
  - E3@2 [95218] 埃及文物部于2017年开始对巴伦·恩佩恩宫进行修复工作。（关于 Baron Empain Palace；c3+；直接）
  - E4@2 [95218] 该宫殿于2020年向公众开放。（关于 Baron Empain Palace；c4+；直接）
  - E5@2 [97387] Baron Empain Palace 的修复项目于 2017 年底开始。（关于 Baron Empain Palace；c3+；直接）
  - E6@2 [97387] Baron Empain Palace 于 2020 年 6 月 30 日向公众开放。（关于 Baron Empain Palace；c4+；推断）
  - E7@2 [6342] 文中指出翻修日期为 2016–present，符合项目在 2015 至 2018 年间开始的条件。（关于 Baron Empain Palace；c3+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 采纳；E4@2 采纳；E5@2 采纳；E6@2 采纳；E7@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、信念后核实。档位 有进展

## #3
- 想查：Alexandre Marcel｜c2
- 查询：Alexandre Marcel architect born 1858 1861 died 1926 1929
- 返回：新 5 旧 0
  - E1@3 [48319] Alexandre Marcel 于 1860年9月11日出生，1928年6月30日逝世。（关于 Alexandre Marcel；c2+；直接）
  - E2@3 [6614] Alexandre Marcel (11 September 1860 - 30 June 1928) 是一位法国建筑师，满足出生于1858‑1861且逝世于1926‑1929的条件。（关于 Alexandre Marcel；c2+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]、Restoration project (began 2017)[c3]、Public opening (June 29, 2020)[c4]）
- 状态：c1 ✔(E1@2,E2@2) c2 ✔(E1@3,E2@3) c3 ✔(E3@2,E5@2) c4 ✔(E4@2,E6@2) A ✔(E3@2,E4@2,E5@2,E6@2)
- 机制：有进展、改正、信念后核实。档位 有进展

