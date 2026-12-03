# 170__rep1 · b

## #1
- 想查：未知｜c2 c3 c4 c6；未知｜c5
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
- 返回：新 5 旧 0
- 处理：排除 Alan Alda（受伤年份不在 1950 年代；依据 条件 c2；理由成立）；排除 Christopher Reeve（受伤年份不在 1950 年代；依据 条件 c2；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：未知｜c2 c3 c4 c6（限定：1943, polio）；未知｜c5；计划不符
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
- 返回：新 3 旧 2
  - E1@2 [77966] Alan Alda 在 1943 年感染了小儿麻痹症。（关于 Alan Alda；c2−；直接）
- 处理：E1@2 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 无据断言：This sounds like it might be about the TV series "The Waltons" or possibly something with a polio storyline.
- 机制：有进展、自加限定、无据断言、计划不符。档位 有进展

## #3
- 想查：未知｜c2 c3 c4 c6
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 返回：新 2 旧 3
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：原地打转。档位 无进展

## #4
- 想查：未知｜c2 c3 c4 c6（限定：polio）；未知｜c5
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
- 返回：新 4 旧 1
  - E1@4 [26356] Amanda Redman 在 18 个月大时被烫伤，身上留下烧伤。（关于 Amanda Redman；c2+、c6+；直接）
  - E2@4 [26356] Amanda Redman 向编剧 Dan Sefton 提议在《The Good Karma Hospital》加入酸袭击（烧伤）剧情。（关于 Amanda Redman；c3+；直接）
  - E3@4 [26356] 编剧兼创作者 Dan Sefton 曾接受医学训练，是一名受过训练的医生。（关于 Dan Sefton；c5+；直接）
  - E4@4 [33125] Amanda Redman 参与了针对烧伤受害者的慈善工作。（关于 Amanda Redman；c6+；直接）
  - E5@4 [33125] 《The Good Karma Hospital》第三季将播出 Amanda Redman 提议的酸袭击剧情。（关于 Amanda Redman；c3+；直接）
- 处理：E1@4 采纳；E2@4 采纳；E3@4 采纳；E4@4 采纳；E5@4 采纳；排除 Amanda Redman（受伤年份不在 1950 年代；依据 条件 c2；理由成立）
- 答案链：—（相连：The Good Karma Hospital[c1]、Season 3[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：有进展、自加限定。档位 有进展

## #5
- 想查：Amanda Redman｜c2
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
- 返回：新 4 旧 1
  - E1@5 [38607] Amanda Redman在18个月大时被汤烫伤，导致全身75%面积的烧伤。（关于 Amanda Redman；c2+；直接）
  - E2@5 [38607] 这场烫伤事故发生在1958年圣诞节（Boxing Day），属于1950年代。（关于 Amanda Redman；c2+；直接）
  - E3@5 [80759] Amanda Redman在《The Good Karma Hospital》中担任副制片人（Associate Producer）。（关于 Amanda Redman；无条件；直接）
- 处理：E1@5 采纳；E2@5 采纳；E3@5 采纳
- 答案链：—（相连：The Good Karma Hospital[c1]、Season 3[c1]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 机制：追已排除、重复核实。档位 冗余

## #6
- 想查：未知｜A
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Season 3[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 状态：c1 ○ c2 ✔(E1@4,E1@5,E2@5) c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E3@4) c6 ✔(E1@4,E4@4) A ○
- 机制：改正、信念后核实。档位 无进展

## #7
- 想查：未知｜c1
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 返回：新 0 旧 5
- 处理：无
- 答案链：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Season 3[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti[c1]）
- 状态：c1 ○ c2 ✔(E1@4,E1@5,E2@5) c3 ✔(E2@4,E5@4) c4 ○ c5 ✔(E3@4) c6 ✔(E1@4,E4@4) A ○
- 机制：改正、信念后核实。档位 无进展

