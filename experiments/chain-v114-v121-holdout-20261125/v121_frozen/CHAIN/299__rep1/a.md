# 299__rep1 · a

## #1
- 想查：未知｜c3 c4 A
- 查询：building restored 2015 2018 became accessible public 2018 2021
- 返回：新 5 旧 0
- 处理：无
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ A ○
- 无据断言：这与2015‑2018年的修复时期不匹配。
- 机制：无据断言。档位 无进展

## #2
- 想查：Baron Edouard Empain｜c1
- 查询：Baron Edouard Empain birth September 1850 1853 death 1927 1930
- 返回：新 5 旧 0
  - E1@2 [64490] Édouard Empain 于1852年9月20日出生，1929年7月22日去世。（关于 Édouard Empain；c1+；直接）
  - E2@2 [6342] Baron Empain Palace 是为比利时商人埃杜阿尔·埃姆潘建造的。（关于 Baron Empain Palace；c1+；直接）
  - E3@2 [95218] 该宫殿的修复工程于2017年启动。（关于 Baron Empain Palace；c3+；直接）
  - E4@2 [95218] 宫殿于2020年向公众开放。（关于 Baron Empain Palace；c4+；直接）
- 处理：E1@2 采纳；E2@2 没理会；E3@2 采纳；E4@2 采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]、Restoration project (began 2017)[c3]、Public opening (2020)[c4]）
- 状态：c1 ○ c2 ○ c3 ✔(E3@2) c4 ✔(E4@2) A ✔(E3@2,E4@2)
- 机制：有进展、漏采证据、信念后核实。档位 有进展

## #3
- 想查：Alexandre Marcel｜c2
- 查询：Alexandre Marcel architect born 1858 1861 died 1926 1929
- 返回：新 5 旧 0
  - E1@3 [48319] 亚历山大·马塞尔于1860年9月11日出生，1928年6月30日去世。（关于 Alexandre Marcel；c2+；直接）
  - E2@3 [48319] 亚历山大·马塞尔于1860年9月11日出生，1928年6月30日去世。（关于 Alexandre Marcel；c2+；直接）
  - E3@3 [48319] 亚历山大·马塞尔于1860年9月11日出生，1928年6月30日去世。（关于 Alexandre Marcel；c2+；直接）
  - E4@3 [48319] 亚历山大·马塞尔于1860年9月11日出生，1928年6月30日去世。（关于 Alexandre Marcel；c2+；直接）
  - E5@3 [6614] 亚历山大·马塞尔于1860年9月11日出生，1928年6月30日去世。（关于 Alexandre Marcel；c2+；直接）
  - E6@3 [6614] 亚历山大·马塞尔于1860年9月11日出生，1928年6月30日去世。（关于 Alexandre Marcel；c2+；直接）
- 处理：E1@3 采纳；E2@3 采纳；E3@3 采纳；E4@3 采纳；E5@3 采纳；E6@3 采纳；E2@2 现在采纳
- 答案链：Baron Empain Palace（相连：Baron Edouard Empain[c1]、Alexandre Marcel[c2]、Restoration project (began 2017)[c3]、Public opening (2020)[c4]）
- 状态：c1 ✔(E2@2) c2 ✔(E1@3,E2@3,E3@3,E4@3,E5@3,E6@3) c3 ✔(E3@2) c4 ✔(E4@2) A ✔(E2@2,E3@2,E4@2)
- 机制：有进展、改正、信念后核实。档位 有进展

