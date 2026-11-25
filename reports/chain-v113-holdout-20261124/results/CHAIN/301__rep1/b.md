# 301__rep1 · b

## #1
- 想查：未知｜c1 c3 A
- 查询：cyber fraud 2015 2020 royal family spouse law history LLM degree
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜c1 A
- 查询：Pawan Kumar Bansal cyber fraud royal family spouse
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：配偶出生于皇室家族
- 机制：原地打转、无据断言。档位 无进展

## #3
- 想查：未知｜c1；未知｜c3 c4
- 查询：2023 article cyber fraud individual spouse law history LLM college firm
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c1 c2 c3 A
- 查询：royal family spouse born 2011 2020 marriage law degree history LLM
- 返回：新 5 旧 0
  - E1@4 [34207] 该王室家族称为温莎王朝（House of Windsor）。（关于 House of Windsor；A+；直接）
- 处理：E1@4 采纳
- 答案链：—（相连：House of Windsor[A]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展

## #5
- 想查：未知｜c1 c2 c5；未知｜c3 c4
- 查询：individual cyber fraud 2015 2020 businessperson spouse law history LLM firm
- 返回：新 1 旧 4
  - E1@5 [13280] 该律所 “Cyrus Mehta & Partners PLLC” 的名称中包含所有者的姓名 “Cyrus Mehta”。（关于 Cyrus Mehta；c4+；直接）
- 处理：E1@5 没理会
- 答案链：Prince Harry
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #6
- 想查：Prince Harry｜c1 c2 c5
- 查询：Prince Harry business cyber fraud 2015 2020 Meghan Markle
- 返回：新 3 旧 2
  - E1@6 [72263] Prince Harry于2018年5月与Meghan Markle结婚（关于 Prince Harry；c2+；直接）
  - E2@6 [72263] Prince Harry的儿子Archie于2019年出生（关于 Prince Harry；c5+；直接）
  - E3@6 [72263] Prince Harry的女儿Lilibet于2021年出生（关于 Prince Harry；c5+；直接）
- 处理：E1@6 没理会；E2@6 采纳；E3@6 采纳
- 答案链：Prince Harry（相连：Prince Harry[c2 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ✔(E2@6,E3@6) A ✔(E2@6,E3@6)
- 机制：有进展、放过线索、漏采证据。档位 有进展

## #7
- 想查：Prince Harry｜c1 c3；计划不符
- 查询：Prince Harry business venture fraud 2015 2020 Meghan Markle degree law history
- 返回：新 1 旧 4
- 处理：排除 Prince Harry（配偶Meghan未满足c3；依据 条件 c3；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展、计划不符。档位 有进展

## #8
- 想查：未知｜c3 c4 A
- 查询：spouse born royal family degree law history LLM business firm name
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #9
- 想查：未知｜c1 c2 c3 c4；计划不符
- 查询：individual cyber fraud 2015 2020 married 2018 spouse law history degree LLM firm
- 返回：新 2 旧 3
- 处理：无
- 答案链：House of Windsor
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ✔(E1@4)
- 机制：原地打转、计划不符。档位 无进展

