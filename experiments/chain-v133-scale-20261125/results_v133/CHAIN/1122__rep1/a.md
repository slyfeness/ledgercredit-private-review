# 1122__rep1 · a

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：South Africa）
- 查询：celebrity married twice theatre performance 1988-1994 produced play 1970-1975 prosecuted prison South Africa
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：自加限定。档位 跑偏

## #2
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：South African apartheid）
- 查询：South African actress prosecuted play 1970s apartheid prison theatre
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、自加限定。档位 跑偏

## #3
- 想查：未知｜c3 c4 c5 A
- 查询：South African actress Market Theatre imprisonment play 1970s second husband
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c4 A
- 查询：South African actress imprisoned producing play 1975 theatre prosecution
- 返回：新 1 旧 4
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #5
- 想查：未知｜c2 c3 c5 A
- 查询：South African actress Theatre 1988 1994 second husband one child
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c4
- 查询：Market Theatre South African actress imprisoned 1970s
- 返回：新 0 旧 5
- 处理：排除 Thando Hlwela（Does not match the given clues；依据 无依据；理由看不出）；排除 Natalie Odendaal（Does not match the given clues；依据 无依据；理由不成立）；排除 Nana Mouskouri（Not a South African actress and does not fit the clues；依据 题外；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #7
- 想查：未知｜c4 c5 A
- 查询：South African actress imprisoned producing play theatre 1970s second husband child
- 返回：新 2 旧 3
- 处理：排除 Sian Villiers（No specific information matching the clues was found.；依据 无依据；理由不成立）；排除 Lerato Sebetso（No specific information matching the clues was found.；依据 无依据；理由不成立）
- 答案链：Natalie Odendaal（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、改正。档位 无进展

## #8
- 想查：未知｜c2 c4 A
- 查询：South African actress Theatre performance 1994 husband play prosecution prison
- 返回：新 0 旧 5
- 处理：排除 Mandla Gaduka（doesn't seem right for the clues；依据 题外；理由不成立）；排除 Noma Dumezweni（doesn't seem to match the description；依据 无依据；理由成立）；排除 Winnie Nkosi（doesn't appear to fit the given criteria；依据 无依据；理由不成立）
- 答案链：Sipho Dikololo（相连：Market Theatre[c2]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展（两遍不一致，低置信）

## #9
- 想查：未知｜c4 A
- 查询：Market Theatre actress South Africa imprisoned play
- 返回：新 0 旧 5
- 处理：排除 Sipho Dikololo（没有找到符合线索的具体信息；依据 无依据；理由不成立）；排除 Noma Dumezweni（未能匹配所有条件；依据 无依据；理由成立）；排除 Thando Hlwela（未找到符合线索的资料；依据 无依据；理由不成立）；排除 Nomsa Madlala（未能满足题目条件；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、改正。档位 无进展（两遍不一致，低置信）

## #10
- 想查：Winnie Nkosi｜A
- 查询：Winnie Nkosi Market Theatre actress South Africa
- 返回：新 2 旧 3
- 处理：排除 Sipho Dikololo（No specific information found that matches the given clues.；依据 无依据；理由不成立）；排除 Noma Dumezweni（No specific information found that matches the given clues.；依据 无依据；理由不成立）；排除 Thando Hlwela（No specific information found that matches the given clues.；依据 无依据；理由不成立）；排除 Mandla Gaduka（No specific information found that matches the given clues.；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：play produced between 1970 and 1975[c4]、Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展（两遍不一致，低置信）

## #11
- 想查：未知｜c4
- 查询："South African actress" "imprisoned" "produced" "play" 1975
- 返回：新 1 旧 4
- 处理：排除 Sipho Dikololo（未能匹配所有线索；依据 无依据；理由不成立）；排除 Noma Dumezweni（未能匹配所有线索；依据 无依据；理由不成立）；排除 Thando Hlwela（未能匹配所有线索；依据 条件 c1 c2 c3 c4 c5；理由看不出）；排除 Nomsa Madlala（未能匹配所有线索；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]、play produced between 1970 and 1975[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：Winnie Nkosi｜A
- 查询："Winnie Nkosi" actress South Africa Market Theatre
- 返回：新 1 旧 4
- 处理：排除 Sipho Dikololo（No specific information matching all clues；依据 无依据；理由不成立）；排除 Noma Dumezweni（No specific information matching all clues；依据 无依据；理由不成立）；排除 Thando Hlwela（No specific information matching all clues；依据 无依据；理由不成立）；排除 Nomsa Madlala（No specific information matching all clues；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]、play produced between 1970 and 1975[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：Winnie Nkosi｜c4 A
- 查询："Winnie Nkosi" "Market Theatre" "imprisoned" "play"
- 返回：新 2 旧 3
- 处理：排除 Sipho Dikololo（Model could not find specific information that matches all the given clues.；依据 无依据；理由不成立）；排除 Noma Dumezweni（Model could not find specific information that matches all the given clues.；依据 无依据；理由不成立）；排除 Thando Hlwela（Mentioned only as a search term; no evidence found that she fits the clues.；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]、play produced between 1970 and 1975[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

