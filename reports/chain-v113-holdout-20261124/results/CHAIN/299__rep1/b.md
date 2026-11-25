# 299__rep1 · b

## #1
- 想查：未知｜c3 c4
- 查询：building restored 2015 2018 became accessible public 2018 2021
- 返回：新 5 旧 0
- 处理：排除 Baron Empain Palace（restoration period 2022‑2023 not within 2015‑2018；依据 条件 c3；理由成立）
- 答案链：—（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、放过正确线索。档位 有进展

## #2
- 想查：Baron Edouard Empain｜c1
- 查询：Baron Edouard Empain birth September 1850 1853 death 1927 1930
- 返回：新 5 旧 0
  - E1@2 [64490] Édouard Empain 于 1852 年 9 月 20 日出生。（关于 Édouard Empain；c1+；直接）
  - E2@2 [64490] Édouard Empain 于 1929 年 7 月 22 日去世。（关于 Édouard Empain；c1+；直接）
- 处理：E1@2 采纳；E2@2 采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 机制：有进展、改正、信念后核实。档位 有进展

## #3
- 想查：Alexandre Marcel｜c2
- 查询：Alexandre Marcel architect born 1858 1861 died 1926 1929
- 返回：新 5 旧 0
  - E1@3 [48319] Alexandre Marcel 于 1860年9月11日出生。（关于 Alexandre Marcel；c2+；直接）
  - E2@3 [48319] Alexandre Marcel 于 1928年6月30日去世。（关于 Alexandre Marcel；c2+；直接）
- 处理：E1@3 采纳；E2@3 采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ✔(E1@3,E2@3) c3 ○ c4 ○ A ○
- 机制：有进展、信念后核实。档位 有进展

