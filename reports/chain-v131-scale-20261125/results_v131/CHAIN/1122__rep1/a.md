# 1122__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：South Africa）
- 查询：celebrity married twice theatre performance 1988-1994 produced play 1970-1975 prosecuted prison South Africa
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：South African actress[c1 c2 c3 c4 c5]、Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：自加限定。档位 跑偏

## #2
- 想查：未知｜c4（限定：South African apartheid）
- 查询：South African actress prosecuted play 1970s apartheid prison theatre
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：South African actress[c4]、Market Theatre[c4]、play (1970‑1975)[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：她与Market Theatre（市场剧院）有关。
- 机制：原地打转、自加限定、无据断言。档位 跑偏（两遍不一致，低置信）

## #3
- 想查：未知｜c4
- 查询：South African actress Market Theatre imprisonment play 1970s second husband
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：查询词中提到 1975 年的监禁戏剧制作。
- 机制：原地打转、无据断言。档位 无进展

## #4
- 想查：未知｜c4
- 查询：South African actress imprisoned producing play 1975 theatre prosecution
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：South African actress[c1 c2 c3 c4 c5]、Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：South African actress Theatre 1988 1994 second husband one child
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：South African actress｜c4
- 查询：Market Theatre South African actress imprisoned 1970s
- 返回：新 0 旧 5
- 处理：排除 Thando Hlwela（The name was searched but did not seem to match the clues.；依据 题外；理由不成立）；排除 Natalie Odendaal（The name was considered but appeared not to fit the given conditions.；依据 无依据；理由不成立）；排除 Nana Mouskouri（The name was tried in the search but was judged not relevant to the clues.；依据 题外；理由不成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：放过线索。档位 无进展（两遍不一致，低置信）

## #7
- 想查：South African actress｜c1 c2 c3 c4 c5 A
- 查询：South African actress imprisoned producing play theatre 1970s second husband child
- 返回：新 2 旧 3
- 处理：排除 Sian Villiers（No specific information found; likely does not match the clues；依据 无依据；理由不成立）；排除 Lerato Sebetso（No specific information found; likely does not match the clues；依据 无依据；理由不成立）
- 答案链：Natalie Odendaal（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索、改正。档位 无进展

## #8
- 想查：未知｜c2 c3 c4 A
- 查询：South African actress Theatre performance 1994 husband play prosecution prison
- 返回：新 0 旧 5
- 处理：排除 Sipho Dikololo（mentioned as not seeming right；依据 无依据；理由不成立）；排除 Mandla Gaduka（mentioned as not seeming right；依据 无依据；理由不成立）
- 答案链：Noma Dumezweni（相连：Market Theatre[c2 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展（两遍不一致，低置信）

## #9
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：Market Theatre actress South Africa imprisoned play
- 返回：新 0 旧 5
- 处理：排除 Sipho Dikololo（没有找到符合线索的具体信息；依据 无依据；理由不成立）；排除 Noma Dumezweni（没有找到符合线索的具体信息；依据 无依据；理由不成立）；排除 Thando Hlwela（没有找到符合线索的具体信息；依据 无依据；理由不成立）；排除 Nomsa Madlala（没有找到符合线索的具体信息；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #10
- 想查：Winnie Nkosi｜A
- 查询：Winnie Nkosi Market Theatre actress South Africa
- 返回：新 2 旧 3
- 处理：排除 Sipho Dikololo（No specific information found matching the clues；依据 无依据；理由看不出）；排除 Noma Dumezweni（No specific information found matching the clues；依据 无依据；理由看不出）；排除 Thando Hlwela（No specific information found matching the clues；依据 无依据；理由不成立）；排除 Mandla Gaduka（No specific information found matching the clues；依据 题外；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #11
- 想查：未知｜c4
- 查询："South African actress" "imprisoned" "produced" "play" 1975
- 返回：新 1 旧 4
- 处理：排除 Sipho Dikololo（considered but did not fit the specific clues；依据 题外；理由看不出）；排除 Noma Dumezweni（considered but did not fit the specific clues；依据 无依据；理由看不出）；排除 Thando Hlwela（considered but did not fit the specific clues；依据 无依据；理由看不出）；排除 Nomsa Madlala（considered but did not fit the specific clues；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：未知｜A
- 查询："Winnie Nkosi" actress South Africa Market Theatre
- 返回：新 1 旧 4
- 处理：排除 Sipho Dikololo（lacked matching information for the clues；依据 无依据；理由不成立）；排除 Noma Dumezweni（did not fit the described circumstances；依据 无依据；理由成立）；排除 Thando Hlwela（search did not yield relevant matches；依据 无依据；理由不成立）；排除 Nomsa Madlala（not enough evidence to satisfy the clues；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：Winnie Nkosi｜c4
- 查询："Winnie Nkosi" "Market Theatre" "imprisoned" "play"
- 返回：新 2 旧 3
- 处理：排除 Sipho Dikololo（Lacked matching information and was not confirmed as the correct actress；依据 题外；理由看不出）；排除 Noma Dumezweni（Lacked matching information and was not confirmed as the correct actress；依据 题外；理由看不出）；排除 Thando Hlwela（Lacked matching information and was not confirmed as the correct actress；依据 无依据；理由看不出）；排除 Athol Fugard（Male playwright, not a female actress fitting the clues；依据 条件 c1；理由成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：有进展。档位 有进展（两遍不一致，低置信）

