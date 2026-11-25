# 183__rep1 · b

## #1
- 想查：未知｜c3
- 查询："The most important part of any communication is listening" "Teaching is an art" "Saying No to people in your organization"
- 返回：新 5 旧 0
  - E1@1 [90095] 该博客文章发表于 2018 年 4 月 13 日，为该月的第二个星期五。（关于 《Lessons I've learned from teaching 20 years of IT》博客文章；c1+；推断）
  - E2@1 [90095] 作者在 1998 年 4 月 13 日开始教学，正好与博客文章的月份和日期相同。（关于 作者（博客文章作者）；c2+；直接）
  - E3@1 [90095] 作者在 1990 年代（1998 年）开始教学。（关于 作者（博客文章作者）；c2+；直接）
- 处理：E1@1 采纳；E2@1 采纳；E3@1 采纳
- 答案链：—（相连：《Lessons I've learned from teaching 20 years of IT》博客文章[c1 c2]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：有进展。档位 有进展

## #2
- 想查：作者（博客文章作者）｜（没问）
- 查询："Lessons I've learned from teaching 20 years of IT" author
- 返回：新 4 旧 1
  - E1@2 [97371] 作者的姓名是 Asara Senaratne。（关于 Asara Senaratne；无条件；直接）
- 处理：E1@2 没理会
- 答案链：—（相连：《Lessons I've learned from teaching 20 years of IT》博客文章[c1 c2]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：查没问的。档位 冗余

## #3
- 想查：未知｜c7 c8
- 查询："first crush when they were seven" blog post
- 返回：新 5 旧 0
- 处理：排除 Sarah（日期不匹配；依据 条件 c7；理由成立）
- 答案链：—（相连：《Lessons I've learned from teaching 20 years of IT》博客文章[c1 c2]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：《Lessons I've learned from teaching 20 years of IT》博客文章｜c3
- 查询："The most important part of any communication is listening" "Teaching is an art" "Leverage the Internet"
- 返回：新 2 旧 3
- 处理：排除 Sarah（日期不匹配；依据 条件 c7；理由成立）
- 答案链：—（相连：《Lessons I've learned from teaching 20 years of IT》博客文章[c1 c2]）
- 状态：c1 ✔(E1@1) c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：—。档位 无进展

## #5
- 想查：《Lessons I've learned from teaching 20 years of IT》博客文章｜c3
- 查询："Saying No to people in your organization should not be something to be afraid of"
- 返回：新 5 旧 0
- 处理：无
- 答案链：Sarah
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：The author is not explicitly named in the snippet.
- 机制：原地打转、改正、无据断言。档位 无进展

## #6
- 想查：未知｜c7 c8
- 查询："child was five when they began raising them full-time as a single parent" "coffee is their favorite smell"
- 返回：新 5 旧 0
- 处理：排除 Sarah（内容与 Section C 描述不符；依据 条件 c8；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：有进展。档位 有进展

## #7
- 想查：未知｜c8
- 查询："coffee is their favorite smell in the morning" "crush"
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：Crush in high school was the one they married.
- 机制：原地打转、无据断言。档位 无进展

## #8
- 想查：作者（博客文章作者）｜c7 c8
- 查询："Sarah" "teaching" "crush" "seven"
- 返回：新 3 旧 2
  - E1@8 [26322] Scott Davies 与高中体育老师 Helen Booth 结婚。（关于 Scott Davies；c8+；直接）
  - E2@8 [26322] Helen Booth 是 Scott Davies 在高中时的体育老师。（关于 Helen Booth；c8+；直接）
- 处理：E1@8 没理会；E2@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：Section C 博客文章提到作者七岁时的初恋
- 机制：无据断言。档位 无进展

## #9
- 想查：未知｜c8
- 查询："child was five when they began raising them full-time as a single parent" "high school" "married"
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

## #10
- 想查：未知｜c8
- 查询："coffee is their favorite smell in the morning" "blog"
- 返回：新 0 旧 5
- 处理：无
- 答案链：—（相连：Sarah[c8]、Kerry[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：文中没有提到七岁时的初恋。
- 机制：原地打转、改正、无据断言。档位 无进展

## #11
- 想查：未知｜A c8
- 查询："Sarah" "first crush when they were seven"
- 返回：新 3 旧 2
- 处理：无
- 答案链：Sarah（相连：Sarah[c8]、Kerry[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

## #12
- 想查：未知｜A c8
- 查询："Sarah" "Kerry" "crush" "seven"
- 返回：新 1 旧 4
- 处理：无
- 答案链：Sarah（相连：Sarah[c8]、Kerry[c8]、You Can Call Me Toro[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：You Can Call Me Toro｜c8 A
- 查询："You Can Call Me Toro" "crush"
- 返回：新 4 旧 1
- 处理：排除 Kerry（Kerry是配偶，不是七岁时的初恋；依据 无依据；理由看不出）
- 答案链：Jeremiah（相连：Kerry[c8]、You Can Call Me Toro[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：放过线索。档位 无进展

## #14
- 想查：You Can Call Me Toro｜c8 A
- 查询："You Can Call Me Toro" "seven"
- 返回：新 4 旧 1
- 处理：无
- 答案链：Jeremiah（相连：Kerry[c8]、You Can Call Me Toro[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：Section C 博客文章提到了“七岁时的初恋”。
- 机制：原地打转、无据断言。档位 无进展

## #15
- 想查：未知｜A c8
- 查询："Sarah" "crush" "seven" "blog post"
- 返回：新 2 旧 3
- 处理：无
- 答案链：—（相连：Sarah O'Brien[c8]、Kerry[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

## #16
- 想查：未知｜A c8
- 查询："Sarah O'Brien" "crush" "seven"
- 返回：新 0 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

