# 1122__rep1 · b

## #1
- 想查：未知｜c1 c2 c3 c4 c5 A（限定：South Africa）
- 查询：celebrity married twice theatre performance 1988-1994 produced play 1970-1975 prosecuted prison South Africa
- 返回：新 5 旧 0
- 处理：无
- 答案链：—（相连：South African actress (unspecified)[c1 c2 c3 c4 c5]、Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：自加限定。档位 跑偏

## #2
- 想查：未知｜c4 A
- 查询：South African actress prosecuted play 1970s apartheid prison theatre
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：South African actress (unspecified)[c4]、Market Theatre[c4]、play produced between 1970 and 1975[c4]、imprisonment for theatre production[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #3
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：South African actress Market Theatre imprisonment play 1970s second husband
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：South African actress (unspecified)[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c4
- 查询：South African actress imprisoned producing play 1975 theatre prosecution
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：South African actress (unspecified)[c1 c2 c3 c4 c5]、Market Theatre[c2 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #5
- 想查：未知｜c2 c3 c5 A
- 查询：South African actress Theatre 1988 1994 second husband one child
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #6
- 想查：未知｜c4 A
- 查询：Market Theatre South African actress imprisoned 1970s
- 返回：新 0 旧 5
- 处理：排除 Natalie Odendaal（doesn't seem right for the clues；依据 无依据；理由看不出）；排除 Nana Mouskouri（doesn't seem right for the clues；依据 无依据；理由不成立）
- 答案链：Thando Hlwela（相连：Thando Hlwela[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #7
- 想查：未知｜c1 c2 c3 c4 c5 A
- 查询：South African actress imprisoned producing play theatre 1970s second husband child
- 返回：新 2 旧 3
- 处理：排除 Sian Villiers（searched but no evidence that she matches the given clues；依据 无依据；理由不成立）；排除 Lerato Sebetso（searched but does not appear to satisfy the criteria；依据 无依据；理由不成立）
- 答案链：Natalie Odendaal（相连：Market Theatre[c2 c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索、改正。档位 无进展

## #8
- 想查：未知｜c2 c4 A
- 查询：South African actress Theatre performance 1994 husband play prosecution prison
- 返回：新 0 旧 5
- 处理：排除 Mandla Gaduka（search results indicated they didn't seem right for the clues；依据 题外；理由不成立）
- 答案链：Sipho Dikololo（相连：Sipho Dikololo[c1 c2 c3 c4 c5]、Market Theatre[c4]、South African actress (unspecified)[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #9
- 想查：未知｜A
- 查询：Market Theatre actress South Africa imprisoned play
- 返回：新 0 旧 5
- 处理：排除 Sipho Dikololo（没有找到符合所有线索的具体信息；依据 无依据；理由不成立）；排除 Noma Dumezweni（没有找到符合所有线索的具体信息；依据 无依据；理由不成立）；排除 Thando Hlwela（没有找到符合所有线索的具体信息；依据 无依据；理由不成立）；排除 Nomsa Madlala（没有找到符合所有线索的具体信息；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：我尝试搜索 Sipho Dikololo、Noma Dumezweni 或 Winnie Nkosi 等南非女演员。
- 机制：原地打转、放过线索、无据断言。档位 无进展

## #10
- 想查：Winnie Nkosi｜A
- 查询：Winnie Nkosi Market Theatre actress South Africa
- 返回：新 2 旧 3
- 处理：排除 Sipho Dikololo（does not appear to match the given clues；依据 无依据；理由不成立）；排除 Noma Dumezweni（does not appear to match the given clues；依据 无依据；理由看不出）；排除 Thando Hlwela（does not appear to match the given clues；依据 无依据；理由成立）；排除 Mandla Gaduka（does not appear to match the given clues；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Winnie Nkosi[c1 c2 c3 c4 c5]、Market Theatre[c4]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：—。档位 无进展

## #11
- 想查：未知｜c4 A
- 查询："South African actress" "imprisoned" "produced" "play" 1975
- 返回：新 1 旧 4
- 处理：排除 Sipho Dikololo（Mentioned as a possible name but dismissed as not matching the specific clues.；依据 条件 c1 c2 c3 c4 c5；理由成立）；排除 Noma Dumezweni（Considered but found not to fit the described circumstances.；依据 无依据；理由看不出）；排除 Thando Hlwela（Searched for but lacked evidence aligning with the criteria.；依据 无依据；理由不成立）；排除 Nomsa Madlala（Considered and then ruled out due to insufficient matching information.；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]、Winnie Nkosi[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：Winnie Nkosi｜A
- 查询："Winnie Nkosi" actress South Africa Market Theatre
- 返回：新 1 旧 4
- 处理：排除 Sipho Dikololo（No specific information matching the clues；依据 题外；理由不成立）；排除 Noma Dumezweni（No specific information matching the clues；依据 无依据；理由不成立）；排除 Thando Hlwela（No specific information matching the clues；依据 题外；理由不成立）；排除 Nomsa Madlala（No specific information matching the clues；依据 无依据；理由不成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]、Winnie Nkosi[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：Winnie Nkosi｜c4
- 查询："Winnie Nkosi" "Market Theatre" "imprisoned" "play"
- 返回：新 2 旧 3
- 处理：排除 Sipho Dikololo（Insufficient evidence; does not appear to match the specific clues；依据 无依据；理由不成立）；排除 Noma Dumezweni（Insufficient evidence; does not appear to match the specific clues；依据 条件 c1 c2 c3 c4 c5；理由成立）；排除 Athol Fugard（Mentioned only as a general playwright, not the actress sought；依据 题外；理由成立）
- 答案链：Winnie Nkosi（相连：Market Theatre[c4]、second husband (produced play together)[c4]、play produced between 1970 and 1975[c4]、married twice[c3]、one child from second marriage[c5]、last theatre performance (1988‑1994)[c2]、grew up in various cities due to parents' professions[c1]、Winnie Nkosi[c1 c2 c3 c4 c5]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ A ○
- 无据断言：她与市场剧院（Market Theatre）有关联。；她可能是Winnie Nkosi、Sipho Dikololo或Noma Dumezweni。
- 机制：放过线索、无据断言。档位 无进展

