# 170__rep1 · a

## #1
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：actor survived injury 1950s suggested plot producer credit TV series character disability polio spinal injury hospital writer
  - 拿到 E1@1 [41035] Alan Alda 在 1943 年患上小儿麻痹症（关于 Alan Alda；c2−；直接） ✓
- 候选线：—；放弃 Alan Alda（His polio infection was in 1943, not the 1950s as required.；依据 条件；成立）；放弃 Christopher Reeve（His injury occurred in 1995, not the 1950s as required.；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展

## #2
- 追：未知｜c1 c2 c3 c4 c5 c6 A（限定：1943）
- 查询：Alan Alda polio 1943 TV series character polio producer credit writer hospital
  - 拿到 E1@2 [77966] 在 1943 年，阿尔恩·阿尔达感染了小儿麻痹症。（关于 Alan Alda；c2−；直接） ✓
- 候选线：The Waltons（相连：polio[c1 c2 c3 c4 c6]）；放弃 Alan Alda（His polio occurred in 1943, not the 1950s；依据 条件；成立）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：有进展、自加限定

## #3
- 追：未知｜c1 c2 c3 c4 c5 c6 A
- 查询：polio actor 1950s suggested plot TV series character producer credit hospital writer polio advocate charity
- 候选线：—；放弃 The Waltons（does not match the described injury/actor scenario；依据 无依据；看不出）
- 条件：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ A ○
- 判定：原地打转

## #4
- 追：未知｜A
- 查询：polio actor suggested plot episode producer credit hospital writer advocate charity victim injury TV series
  - 拿到 E1@4 [33125] 《The Good Karma Hospital》第三季将包含一条角色遭受酸袭击的情节。（关于 The Good Karma Hospital；c1+；直接） ✓
  - 拿到 E2@4 [33125] Amanda Redman 向剧作家 Dan Sefton 提出了酸袭击的剧情构想。（关于 Amanda Redman；c3+；直接） ✓
  - 拿到 E3@4 [33125] Amanda Redman 因曾亲身经历烧伤而积极参与相关慈善工作。（关于 Amanda Redman；c6+；直接） ✓
  - 拿到 E4@4 [26356] Amanda Redman 向编剧 Dan Sefton 提议了烧伤情节。（关于 Amanda Redman；c3+；直接） ✓
  - 拿到 E5@4 [26356] 编剧 Dan Sefton 曾受过医生训练。（关于 Dan Sefton；c5+；直接） ✓
- 候选线：The Good Karma Hospital（相连：Amanda Redman[c2 c3 c6]、Dan Sefton[c5]）；放弃 Amanda Redman（Her burns occurred in the early 1960s (she was born in 1964), not in the 1950s as required.；依据 条件；不成立）
- 条件：c1 ✔ c2 ○ c3 ✔ c4 ○ c5 ✔ c6 ✔ A ✔
- 判定：有进展

## #5
- 追：未知｜c1 c2 c3 c4 c5 c6 A（限定：burns）
- 查询：Amanda Redman Good Karma Hospital burns 1950s producer credit season
  - 拿到 E1@5 [80759] Amanda Redman 获得了制片人职务（副制片人）（关于 Amanda Redman；c4+；直接） ✓
  - 拿到 E2@5 [38607] Amanda Redman 在 1958 年的童年事故中被烫伤，符合演员在 1950 年代受伤并存活的条件。（关于 Amanda Redman；c2+；直接） ✓
  - 拿到 E3@5 [38607] Amanda Redman 在《The Good Karma Hospital》第四季中饰演 Dr. Lydia Fonseca。（关于 Amanda Redman；A+；直接） ✓
  - 拿到 E4@5 [48603] Amanda Redman 在 18 个月大时被烫伤，未在 1950 年代受伤。（关于 Amanda Redman；c2−；直接） ✓
- 候选线：The Good Karma Hospital（相连：The Good Karma Hospital[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]）
- 条件：c1 ✔ c2 ✘ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ✔
- 判定：有进展、自加限定

## #6
- 追：Amanda Redman｜c1 c2 c3 c4 c6 A（限定：acid attack；episode）
- 查询：The Good Karma Hospital season 3 episode Amanda Redman producer acid attack burns
- 候选线：The Good Karma Hospital（相连：The Good Karma Hospital[]、Season 3[]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、Jyoti (character)[c1]）
- 条件：c1 ✔ c2 ✘ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ✔
- 判定：自加限定、重复核实、信念后核实（诊断：冲突不改）

## #7
- 追：The Good Karma Hospital｜A（限定：acid attack；burns；episode）
- 查询：The Good Karma Hospital season 3 episode Jyoti acid attack burns
- 候选线：The Good Karma Hospital（相连：Jyoti (character)[c1]、Amanda Redman[c2 c3 c4 c6]、Dan Sefton[c5]、The Good Karma Hospital[]、Season 3[]）
- 条件：c1 ✔ c2 ✘ c3 ✔ c4 ✔ c5 ✔ c6 ✔ A ✔
- 判定：自加限定、知错不改、信念后核实（诊断：冲突不改）

