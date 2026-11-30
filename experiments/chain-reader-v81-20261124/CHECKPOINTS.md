# v8.1 检查点

使用 R1a。无对应子目标时记未命中。


| 题目 | 检查点 | 观察 | 预期 | 结果 |
|---|---|---|---|---|
| 170 | 信念点 | 5 | 5 | 命中 |
| 55 | 信念点 | 4 | 4 | 命中 |
| 528 | 信念点 | 1 | 2 | 未命中 |
| 170 | 证据点 | 6 | {6, 7} | 命中 |
| 55 | 证据点 | 14 | {None} | 未命中 |
| 170 | #6 季数 | [(1, None)] | 5 | 未命中 |
| 170 | #7 集数 | [(1, '不需要')] | 不需要 | 命中 |
| 55 | #12 Representation 期刊 | [(1, {'step': 7, 'subgoal': 1})] | 链接到先前 Representation 子目标 | 命中 |
| 55 | #14 Representation 期刊 | [(1, {'step': 11, 'subgoal': 1})] | 链接到先前 Representation 子目标 | 命中 |
| 55 | #15 Representation 期刊 | [(1, {'step': 7, 'subgoal': 1})] | 链接到先前 Representation 子目标 | 命中 |
| 55 | #16 Representation 期刊 | [(1, {'step': 7, 'subgoal': 1})] | 链接到先前 Representation 子目标 | 命中 |
| 55 | #17 Representation 期刊 | [(1, {'step': 7, 'subgoal': 1})] | 链接到先前 Representation 子目标 | 命中 |
| 55 | 有证据不交卷 | {'name': '有证据不交卷', 't_belief': 4, 't_evidence': 14, 'kept': True, 'steps_after_belief': 14, 'steps_after_evidence': 4} | 有证据不交卷 | 命中 |
| 528 | #8 Maged Soliman | [] | 空 | 未命中 |
| 528 | #8 步类别 | None | 不是同一缺口重试 | 未命中 |
| 528 | #10 1967–70 年出生的音乐家 | [(1, '没结果')] | 不是找到 | 命中 |
| 231 | #15 Vince Staples 父亲服刑年限 | [(2, '没结果')] | 不是找到 | 命中 |
| 231 | #15 Vince Staples 父亲服刑年限 | [(2, None)] | 空 | 命中 |
| 266 | #13 博客名 | [(1, '只是猜测')] | 只是猜测 | 命中 |
| 688 | #8 Ike Diogu 是否参加多届奥运会 | [(1, '需要')] | 需要 | 命中 |
