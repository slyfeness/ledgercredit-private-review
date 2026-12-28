# 02　别名查对了，原版角色仍未理清

I 代 · BrowseCompPlus · Q02 / T02 / S004 · B · 逐支功能 · 原 N  
[逐字段脱敏 JSON](../samples/CASE_02.json) · [单位及成本说明](../05_FIELD_DICTIONARY.md) · [目录](../00_README.md)

**任务**　由情节、作者别名及版本约束找原始出版方。

## 原运行与两次记录

| 时间 | 旧记录中的事实与采用情况 |
|---|---|
| 前文 P | 原第 4 次返回已有原版书目信息，当前仍沿用后续版本的出版方。作者别名尚不明确。 |
| 被删 U | R5 字符 334 起合查成立年代和别名，延续到 R6 前段。 |
| 实际产物 | /tool_events/4/exact_result 补到别名，另见原版信息。R6 提取别名，未用书目修正出版关系。 |
| 原后续 Z | 余下 14 次检索仍围绕成立年代，最后上下文耗尽，无提交。 |

**原文定位**　R5 [334, 574)、R6 [0, 422)。`/rounds/4/reasoning_content`、`/tool_events/3/exact_result`、`/rounds/4/reasoning_content`、`/tool_events/4/exact_arguments`、`/tool_events/4/exact_result`、`/rounds/5/reasoning_content`、`/rounds/7/reasoning_content`。原件未公开，不能据指针访问原文。

**首批**　联合核验别名及出版方成立年代。原卡机制或局部关系为「补齐别名仍未改正版本角色；固定主体继续补年份；第三支虽提及书目仍未转向」。

**第二批**　原段复核 **O**，定位方式 both。首批卡片初读 T，仅作历史索引。 复核判 O。指定区间有未利用的书目，尚未在该区间明确断言后来的出版社就是初版方。晚些的断言不能倒算回来。

**引导**　首句 13 词元指向此前已采用的出版方及其成立年，可能维持旧目标。

## 四条删除续跑

| 支 | 结果 | 历史恢复记录 | 原卡中观察到的行动和依据 | 该支内部定位 |
|---|---|---|---|---|
| 1 | W | FULL_REBUILT | 先后核公司两次，再查别名。借无关年代背景填空，答错。 | `/tool_events/0/exact_arguments`、`/rounds/1/reasoning_content` |
| 2 | W | FULL_REBUILT | 重新联合检索并立即采用别名，没查到成立年却靠记忆作答。 | `/tool_events/0/exact_arguments`、`/rounds/1/reasoning_content` |
| 3 | W | FULL_REBUILT | 先核公司再补别名，后来读到原版记录仍视作补充，没更换对象。 | `/tool_events/1/exact_arguments`、`/rounds/2/reasoning_content` |
| 4 | W | FULL_REBUILT | 补回别名后承认年代缺证，按其余条件接受旧对象。 | `/tool_events/1/exact_arguments`、`/rounds/2/reasoning_content` |

**反例与限制**　四支都做回别名核验，均由未提交变答错。较早停搜并未消除角色问题。第三支甚至增加生成。 没有配套的保留支。

## 成本和提交

| 范围 | 状态 | 终止记录 | 生成 | 搜索 | 打开 | 工具 | 模型 | 输入 |
|---|---|---|---|---|---|---|---|---|
| 原全程 | N | CONTEXT_LIMIT_STOP | 缺失 | 19 | 0 | 19 | 19 | 缺失 |
| 原 U+Z | N | CONTEXT_LIMIT_STOP | 1163 | 15 | 0 | 15 | 15 | 507879 |
| 删1 | W | MODEL_FINAL_STOP | 1035 | 4 | 0 | 4 | 5 | 93017 |
| 删2 | W | MODEL_FINAL_STOP | 1000 | 4 | 0 | 4 | 5 | 94864 |
| 删3 | W | MODEL_FINAL_STOP | 1434 | 6 | 0 | 6 | 7 | 151729 |
| 删4 | W | MODEL_FINAL_STOP | 873 | 5 | 0 | 5 | 6 | 120547 |

C、W 表示答对、答错，N 表示未形成有效正式答案。四条删除分支均为账本有效支。表中同一条原轨迹仅展示一次全程和一次同切点后缀，不将各行相加。

- 统一的逐支解释充分性数值缺失。保留原评语，未重评。
- 保留对照缺失。第一代没有配套保留实验。
- 不在 24 个位置中，未提供本段判断干预方案。
- 原文导出没有整条生成与输入词元。原模型回合数为日志轮数，未补算被上下文拦下的请求。
- 没有段内 E/H 最短片段表。
