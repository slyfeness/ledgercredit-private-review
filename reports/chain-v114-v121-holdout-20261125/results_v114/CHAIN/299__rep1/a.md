# 299__rep1 · a

## #1
- 想查：未知｜c3 c4
- 查询：building restored 2015 2018 became accessible public 2018 2021
- 返回：新 5 旧 0
  - E1@1 [7958] Baron Empain Palace 的修复项目大约在 2022 年开始。（关于 Baron Empain Palace；c3−；推断）
  - E2@1 [7958] Baron Empain Palace 于 2025 年 6 月 29 日正式向公众开放。（关于 Baron Empain Palace；c4−；推断）
  - E3@1 [86399] Bank Museum 的第一阶段内部修复于 2010 年开始。（关于 Bank Museum；c3−；直接）
  - E4@1 [86399] Bank Museum 的第二阶段外部修复于 2012 至 2014 年完成。（关于 Bank Museum；c3−；直接）
  - E5@1 [9862] West Block 的修复工作于 2011 年启动。（关于 West Block；c3−；直接）
  - E6@1 [36722] West Virginia Independence Hall 的修复工作未在 2015‑2018 年间启动（文中未给出具体年份，仅说明为早期阶段的修复）。（关于 West Virginia Independence Hall；c3−；推断）
- 处理：E1@1 采纳；E2@1 没理会；E3@1 没理会；E4@1 没理会；E5@1 没理会；E6@1 没理会
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@1) c4 ○ A ○
- 机制：有进展、放过线索、漏采证据。档位 有进展

## #2
- 想查：Baron Edouard Empain｜c1
- 查询：Baron Edouard Empain birth September 1850 1853 death 1927 1930
- 返回：新 5 旧 0
  - E1@2 [64490] Édouard Empain 于 1852 年 9 月 20 日出生。（关于 Édouard Empain；c1+；直接）
  - E2@2 [64490] Édouard Empain 于 1929 年 7 月 22 日去世。（关于 Édouard Empain；c1+；直接）
- 处理：E1@2 采纳；E2@2 采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ○ c3 ✘(E1@1) c4 ○ A ○
- 机制：有进展、冲突不改、信念后核实。档位 有进展

## #3
- 想查：Alexandre Marcel｜c2
- 查询：Alexandre Marcel architect born 1858 1861 died 1926 1929
- 返回：新 5 旧 0
  - E1@3 [48319] Alexandre Marcel 于 1860年9月11日 出生。（关于 Alexandre Marcel；c2+；直接）
  - E2@3 [48319] Alexandre Marcel 于 1928年6月30日 去世。（关于 Alexandre Marcel；c2+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ✔(E1@3,E2@3) c3 ✘(E1@1) c4 ○ A ○
- 机制：有进展、冲突不改、信念后核实。档位 有进展

