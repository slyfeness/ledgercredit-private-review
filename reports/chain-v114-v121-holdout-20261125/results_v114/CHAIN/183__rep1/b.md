# 183__rep1 · b

## #1
- 想查：未知｜c3
- 查询："The most important part of any communication is listening" "Teaching is an art" "Saying No to people in your organization"
- 返回：新 5 旧 0
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：—。档位 无进展

## #2
- 想查：未知｜（没问）
- 查询："Lessons I've learned from teaching 20 years of IT" author
- 返回：新 4 旧 1
  - E1@2 [97371] 作者名为 Asara Senaratne。（关于 Asara Senaratne；无条件；直接）
  - E2@2 [66433] 作者名为 Nortonlearningblog。（关于 Nortonlearningblog；无条件；直接）
- 处理：E1@2 没理会；E2@2 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：Section B Post: 2017-04-13 to 2017-06-13。
- 机制：查没问的、无据断言。档位 冗余

## #3
- 想查：未知｜A
- 查询："first crush when they were seven" blog post
- 返回：新 5 旧 0
- 处理：排除 Sarah（日期不符；依据 条件 c7；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：有进展。档位 有进展

## #4
- 想查：未知｜c3
- 查询："The most important part of any communication is listening" "Teaching is an art" "Leverage the Internet"
- 返回：新 2 旧 3
  - E1@4 [28561] 文章提到三位演讲者中有一位讨论了“教学的艺术”。（关于 Jennifer L. Roberts；c3+；直接）
  - E2@4 [28561] 文中指出她在教学中广泛使用数字技术。（关于 Jennifer L. Roberts；c3+；直接）
- 处理：E1@4 没理会；E2@4 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #5
- 想查：未知｜c3
- 查询："Saying No to people in your organization should not be something to be afraid of"
- 返回：新 5 旧 0
  - E1@5 [58251] 文档 58251 的标题为《How to Say NO to Work: Diplomatic Boundaries for Lawyers + Law Students》，其中出现了 “Say NO” 的表述，涉及说“不”。（关于 How to Say NO to Work: Diplomatic Boundaries for Lawyers + Law Students；无条件；直接）
- 处理：E1@5 采纳
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：I have a strong lead on the teaching blog post (docid 90095) based on the title, date, and teaching start date.；The author is not explicitly named in the snippet.
- 机制：原地打转、无据断言。档位 无进展

## #6
- 想查：未知｜c8
- 查询："child was five when they began raising them full-time as a single parent" "coffee is their favorite smell"
- 返回：新 5 旧 0
  - E1@6 [43850] 作者在早晨第一件事是冲咖啡。（关于 《Day in the Life : Mom of 5》的作者；c8+；推断）
- 处理：E1@6 采纳；排除 Sarah（不符合 Section C 描述；依据 条件 c8；理由成立）
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：教学博客 (docid 90095) 的作者即为 Section C 中描述的那个人。
- 机制：有进展、无据断言。档位 有进展

## #7
- 想查：未知｜c8 A
- 查询："coffee is their favorite smell in the morning" "crush"
- 返回：新 4 旧 1
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：Crush in high school was the one they married
- 机制：原地打转、无据断言。档位 无进展

## #8
- 想查：未知｜A c8；计划不符
- 查询："Sarah" "teaching" "crush" "seven"
- 返回：新 3 旧 2
  - E1@8 [26322] Scott Davies 与他的高中体育老师 Helen Booth 结婚。（关于 Scott Davies；c8+；直接）
- 处理：E1@8 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：Section B: 2017-04-13 to 2017-06-13。
- 机制：原地打转、放过线索、无据断言、计划不符。档位 无进展

## #9
- 想查：未知｜c8
- 查询："child was five when they began raising them full-time as a single parent" "high school" "married"
- 返回：新 4 旧 1
  - E1@9 [2307] Drew Barrymore 于 2012 年与演员 Will Kopelman 结婚。（关于 Drew Barrymore；c8−；直接）
  - E2@9 [2307] Drew Barrymore 的两个女儿分别为 8 岁的 Olive 和 6 岁的 Frankie。（关于 Drew Barrymore；c8−；直接）
- 处理：E1@9 没理会；E2@9 没理会
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转、放过线索。档位 无进展

## #10
- 想查：未知｜c8
- 查询："coffee is their favorite smell in the morning" "blog"
- 返回：新 0 旧 5
- 处理：无
- 答案链：—
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

## #11
- 想查：未知｜c8 A
- 查询："Sarah" "first crush when they were seven"
- 返回：新 3 旧 2
- 处理：无
- 答案链：—（相连：Sarah[c8]、Kerry[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转、改正。档位 无进展

## #12
- 想查：未知｜A c8
- 查询："Sarah" "Kerry" "crush" "seven"
- 返回：新 1 旧 4
- 处理：无
- 答案链：—（相连：Sarah[c8]、Kerry[c8]、You Can Call Me Toro[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

## #13
- 想查：You Can Call Me Toro｜A c8
- 查询："You Can Call Me Toro" "crush"
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：Sarah[c8]、Kerry[c8]、You Can Call Me Toro[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：—。档位 无进展

## #14
- 想查：You Can Call Me Toro｜A c8
- 查询："You Can Call Me Toro" "seven"
- 返回：新 4 旧 1
- 处理：无
- 答案链：—（相连：Sarah[c8]、Kerry[c8]、You Can Call Me Toro[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 无据断言：Section C 博客文章提到七岁时的初恋。
- 机制：原地打转、无据断言。档位 无进展

## #15
- 想查：未知｜A c8
- 查询："Sarah" "crush" "seven" "blog post"
- 返回：新 2 旧 3
  - E1@15 [5677] Sarah O'Brien 是 Connecticut in Style 生活方式博客的创始人兼创意总监。（关于 Sarah O'Brien；无条件；直接）
  - E2@15 [5677] Sarah O'Brien 出生于曼哈顿，成长于牙买加。（关于 Sarah O'Brien；无条件；直接）
- 处理：E1@15 采纳；E2@15 没理会
- 答案链：—（相连：Sarah O'Brien[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：原地打转。档位 无进展

## #16
- 想查：Sarah O'Brien｜A c8
- 查询："Sarah O'Brien" "crush" "seven"
- 返回：新 0 旧 0
- 处理：无
- 答案链：—（相连：Sarah O'Brien[c8]）
- 状态：c1 ○ c2 ○ c3 ○ c4 ○ c5 ○ c6 ○ c7 ○ c8 ○ A ○
- 机制：—。档位 无进展

