# 299__rep1 · b

## #1
- 想查：未知｜c3 c4（限定：2015‑2018）
- 查询：building restored 2015 2018 became accessible public 2018 2021
- 返回：新 5 旧 0
  - E1@1 [7958] 巴伦·恩帕因宫的修复项目大约在2022年开始，未在2015‑2018年间。（关于 Baron Empain Palace；c3−；推断）
  - E2@1 [7958] 巴伦·恩帕因宫于2025年6月29日正式向公众开放，未在2018‑2021年间。（关于 Baron Empain Palace；c4−；推断）
  - E3@1 [86399] Bank Museum的首次内部修复阶段于2010年开始，第二阶段于2012‑2014年完成，均不在2015‑2018年间。（关于 Bank Museum；c3−；直接）
  - E4@1 [9862] West Block的修复工作于2011年启动，未在2015‑2018年间。（关于 West Block；c3−；直接）
- 处理：E1@1 采纳；E2@1 没理会；E3@1 没理会；E4@1 没理会
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@1) c4 ○ A ○
- 机制：有进展、自加限定、放过线索、漏采证据。档位 有进展

## #2
- 想查：Baron Edouard Empain｜c1
- 查询：Baron Edouard Empain birth September 1850 1853 death 1927 1930
- 返回：新 5 旧 0
  - E1@2 [64490] Édouard Empain 于 1852 年 9 月 20 日出生。（关于 Édouard Empain；c1+；直接）
  - E2@2 [64490] Édouard Empain 于 1929 年 7 月 22 日去世。（关于 Édouard Empain；c1+；直接）
  - E3@2 [64490] Édouard Empain 的职业是工业家（即商人）。（关于 Édouard Empain；c1+；直接）
- 处理：E1@2 采纳；E2@2 采纳；E3@2 没理会
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@1) c4 ○ A ○
- 机制：有进展、冲突不改、信念后核实。档位 有进展

## #3
- 想查：Alexandre Marcel｜c2
- 查询：Alexandre Marcel architect born 1858 1861 died 1926 1929
- 返回：新 5 旧 0
  - E1@3 [48319] Alexandre Marcel 出生于 1860年9月11日。（关于 Alexandre Marcel；c2+；直接）
  - E2@3 [48319] Alexandre Marcel 于 1928年6月30日 去世。（关于 Alexandre Marcel；c2+；直接）
  - E3@3 [6614] birth_date: 11 09 1860。（关于 Alexandre Marcel；c2+；直接）
  - E4@3 [6614] death_date: 30 06 1928。（关于 Alexandre Marcel；c2+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳；E4@3 采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ✔(E1@3,E2@3,E3@3,E4@3) c3 ✘(E1@1) c4 ○ A ○
- 机制：有进展、冲突不改、信念后核实。档位 有进展

