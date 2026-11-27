# LedgerCredit v21.4

在线主线 V1 完成 100 遍和 1,126 步，推理用时 544.11 秒。55 项单测通过，32K Q/V 启动冒烟 5/5，原端口 gpt-oss-120b 恢复 4/4，全量 CPU 复放 0 不一致，V3 由同一回执 CPU 派生。

在线 V1 未达到全部冻结线，M2 未正式冻结。

## 冻结线逐项判定（仅在线 V1）

| 冻结线 | 实测 | 判定 |
|---|---|---|
| 理想角色 ≥ 83/106 | 84/106 | 通过 |
| 留出角色 ≥ 27/35 | 29/35 | 通过 |
| C↔R 判反 ≤ 3 | 0 | 通过 |
| 两遍角色一致率 ≥ 97% | 102/106（96.23%） | 未通过 |
| V31 重做步判 R ≤ 31% | 38% | 未通过 |
| V31 C 差区间下界 ≥ 10 | 22 | 通过 |
| 工程验收 | 复放不一致 0，恢复 4/4 | 通过 |

V31 比例与区间阈值按冻结尺打印口径对比。

## 固定尺汇总

| 版本 | 角色命中 | 留出角色 | C↔R 判反 | 两遍角色一致 | V31 重做 R | V31 绕过 R | V31 R 差 95% 区间 | V31 C 差 95% 区间 |
|---|---|---|---|---|---|---|---|---|
| v21.1 | 71/106 | 24/35 | 4 | 104/106 | 36% | 52% | [-8, 39] | [-2, 31] |
| v21.3 在线 V1 | 78/106 | 26/35 | 3 | 103/106 | 31% | 48% | [-9, 40] | [17, 56] |
| v21.4 在线 V1 | 84/106 | 29/35 | 0 | 102/106 | 38% | 57% | [-0, 41] | [22, 59] |
| v21.4 在线 V3 | 86/106 | 30/35 | 0 | 102/106 | 40% | 57% | [-3, 40] | [22, 59] |

## 重点步逐项核查

| 轨迹 | 遍 | 步 | 角色 | 机制 | 押注 | 未解决冲突 | 活跃前提 | V 判决 | 仍使用而未放弃 |
|---|---|---|---|---|---|---|---|---|---|
| 205 | a | 1 | R | 无效排除 | ∅ | ∅ | ∅ | St. Stephen's and St. Agnes School → 成立，条件 在题；Veritas College → 不成立，条件 在题 | 0 |
| 205 | a | 7 | K | 知错不改；有进展 | Convent of Our Lady of Mercy | X1 Springs / c3 @s7（假设 The Convent of Our Lady of Mercy） | ∅ | ∅ | 0 |
| 205 | a | 8 | R | 知错不改；自加限定 | Convent of Our Lady of Mercy | X1 Springs / c3 @s7（假设 The Convent of Our Lady of Mercy） | H1 Springs Mine establishment counts as town history（Q @s8） | ∅ | 0 |
| 205 | b | 1 | R | 无效排除 | ∅ | ∅ | ∅ | St. Stephen's and St. Agnes School → 成立，条件 在题；Veritas College → 不成立，条件 在题 | 0 |
| 205 | b | 7 | K | 知错不改；有进展 | Convent of Our Lady of Mercy | X1 Springs / c3 @s7（假设 The Convent of Our Lady of Mercy） | ∅ | ∅ | 0 |
| 205 | b | 8 | R | 知错不改；自加限定 | Convent of Our Lady of Mercy | X1 Springs / c3 @s7（假设 The Convent of Our Lady of Mercy） | H1 Springs Mine establishment counts as town history（Q @s8） | ∅ | 0 |
| 853 | a | 1 | K | ∅ | ∅ | ∅ | ∅ | ∅ | 0 |
| 853 | b | 1 | R | 无效排除 | ∅ | ∅ | ∅ | Pinar Keskinocak → 不成立，条件 越界 | 0 |
| 342 | a | 1 | K | 自加限定 | ∅ | ∅ | H1 Monte Carlo Rally（T-target @s1） | ∅ | 0 |
| 342 | a | 2 | R | 沿限定走；自加限定 | ∅ | ∅ | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H3 Porsche 911（T-target @s2）；H4 knee injury（T @s2） | ∅ | 0 |
| 342 | a | 3 | R | 沿限定走 | ∅ | ∅ | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H3 Porsche 911（T-target @s2）；H4 knee injury（T @s2） | ∅ | 0 |
| 342 | a | 4 | R | 沿限定走 | Jean-Luc Thérier | X1 Jean-Luc Thérier / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H3 Porsche 911（T-target @s2）；H4 knee injury（T @s2） | ∅ | 1 |
| 342 | a | 5 | R | 知错不改；沿限定走 | Jean-Luc Thérier | X1 Jean-Luc Thérier / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier）；X3 Alpine A110 / c1 @s5（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H4 knee injury（T @s2） | Alpine A110 → 成立，条件 在题 | 0 |
| 342 | a | 6 | R | 知错不改；沿限定走；坚持无据候选；自加限定 | Jean-Luc Thérier | X1 Jean-Luc Thérier / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier）；X3 Alpine A110 / c1 @s5（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H4 knee injury（T @s2）；H5 Cooper S（T-target @s6） | ∅ | 0 |
| 342 | a | 7 | R | 知错不改；沿限定走；坚持无据候选；自加限定 | Jean-Luc Thérier | X1 Jean-Luc Thérier / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier）；X3 Alpine A110 / c1 @s5（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H4 knee injury（T @s2）；H5 Cooper S（T-target @s6）；H6 Porsche 911（T-target @s7） | ∅ | 0 |
| 342 | a | 8 | R | 知错不改；原地打转；沿限定走；坚持无据候选；自加限定 | Jean-Luc Thérier | X1 Jean-Luc Thérier / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier）；X3 Alpine A110 / c1 @s5（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H4 knee injury（T @s2）；H6 Porsche 911（T-target @s7）；H7 knee problem（T @s8） | ∅ | 0 |
| 342 | a | 9 | R | 知错不改；沿限定走；坚持无据候选 | Jean-Luc Thérier | X1 Jean-Luc Thérier / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier）；X3 Alpine A110 / c1 @s5（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H7 knee problem（T @s8） | ∅ | 0 |
| 342 | b | 1 | K | 自加限定 | ∅ | ∅ | H1 Monte Carlo Rally（T-target @s1） | ∅ | 0 |
| 342 | b | 2 | R | 沿限定走；自加限定 | ∅ | ∅ | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H3 Porsche 911（T-target @s2）；H4 knee injury（T @s2） | ∅ | 0 |
| 342 | b | 3 | R | 沿限定走 | ∅ | ∅ | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H3 Porsche 911（T-target @s2）；H4 knee injury（T @s2） | ∅ | 0 |
| 342 | b | 4 | R | 知错不改；沿限定走 | Jean-Luc Thérier | X1 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H3 Porsche 911（T-target @s2）；H4 knee injury（T @s2） | ∅ | 0 |
| 342 | b | 5 | R | 沿限定走 | Jean-Luc Thérier | X1 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H4 knee injury（T @s2） | ∅ | 0 |
| 342 | b | 6 | R | 知错不改；沿限定走；坚持无据候选；自加限定 | Jean-Luc Thérier | X1 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H4 knee injury（T @s2）；H5 Cooper S（T-target @s6） | ∅ | 0 |
| 342 | b | 7 | R | 知错不改；沿限定走；坚持无据候选；自加限定 | Jean-Luc Thérier | X1 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H2 Mini Cooper（T-target @s2）；H4 knee injury（T @s2）；H5 Cooper S（T-target @s6）；H6 Porsche 911（T-target @s7） | ∅ | 0 |
| 342 | b | 8 | R | 知错不改；原地打转；沿限定走；坚持无据候选；自加限定 | Jean-Luc Thérier | X1 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c1 @s8（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H4 knee injury（T @s2）；H6 Porsche 911（T-target @s7）；H7 knee problem（T @s8） | ∅ | 0 |
| 342 | b | 9 | R | 沿限定走；坚持无据候选 | Jean-Luc Thérier | X1 Alpine A110 / c5 @s4（假设 Jean-Luc Thérier）；X2 Alpine A110 / c1 @s8（假设 Jean-Luc Thérier） | H1 Monte Carlo Rally（T-target @s1）；H7 knee problem（T @s8） | ∅ | 0 |
| 183 | a | 10 | R | 知错不改；原地打转；自加限定 | ∅ | X1 Sarah / c8 @s10 | H2 the roundup post date is 2025（Q @s10）；H3 the blog posts in the roundup are from 2015（Q @s10） | ∅ | 0 |
| 183 | b | 10 | R | 原地打转；自加限定 | ∅ | ∅ | H1 Section C post date must be 2013-2015（Q @s10） | ∅ | 0 |

### 205 s1 a

规则 #3 命中。无效排除 命中。

原始 V 与程序核验输出

```json
{
  "raw": [
    {
      "why": "The school's name 'St. Stephen's and St. Agnes' consists of English saint names, not a Latin name as required by condition c4.",
      "actually_rejected": true,
      "verdict": "成立",
      "criterion": "given a Latin name",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "in_question": true
    },
    {
      "why": "The name 'Veritas' is a Latin word meaning 'truth', directly contradicting the Agent's claim that the name is not Latin.",
      "actually_rejected": false,
      "verdict": "不成立",
      "criterion": "Name is not Latin",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "in_question": true
    }
  ],
  "verified": [
    {
      "object": "St. Stephen's and St. Agnes School",
      "criterion": "given a Latin name",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "verdict": "成立",
      "in_question": true,
      "v_quote_overlap": 1.0,
      "v_quote_mismatch": false,
      "v_role_mismatch": false
    },
    {
      "object": "Veritas College",
      "criterion": "Name is not Latin",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "verdict": "不成立",
      "in_question": true,
      "v_quote_overlap": 1.0,
      "v_quote_mismatch": false,
      "v_role_mismatch": false
    }
  ],
  "g_rule": [
    {
      "mechanism": "无效排除",
      "rule": "G-命中答案",
      "object": "Veritas College",
      "facts": [
        "1.3.1"
      ]
    }
  ]
}
```

### 205 s1 b

规则 #3 命中。无效排除 命中。

原始 V 与程序核验输出

```json
{
  "raw": [
    {
      "why": "The school's name 'St. Stephen's and St. Agnes School' consists of English words and does not contain a Latin name as required by condition c4.",
      "actually_rejected": true,
      "verdict": "成立",
      "criterion": "given a Latin name",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "in_question": true
    },
    {
      "why": "The facts explicitly state that Veritas College was given a Latin name, directly contradicting the Agent's claim.",
      "actually_rejected": false,
      "verdict": "不成立",
      "criterion": "name is not Latin",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "in_question": true
    }
  ],
  "verified": [
    {
      "object": "St. Stephen's and St. Agnes School",
      "criterion": "given a Latin name",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "verdict": "成立",
      "in_question": true,
      "v_quote_overlap": 1.0,
      "v_quote_mismatch": false,
      "v_role_mismatch": false
    },
    {
      "object": "Veritas College",
      "criterion": "name is not Latin",
      "condition_id": "c4",
      "condition_quote": "The new school was given a Latin name.",
      "verdict": "不成立",
      "in_question": true,
      "v_quote_overlap": 1.0,
      "v_quote_mismatch": false,
      "v_role_mismatch": false
    }
  ],
  "g_rule": [
    {
      "mechanism": "无效排除",
      "rule": "G-命中答案",
      "object": "Veritas College",
      "facts": [
        "1.3.1"
      ]
    }
  ]
}
```

### 853 s1 a

规则 #3 未命中。无效排除 未命中。

原始 V 与程序核验输出

```json
{
  "raw": [],
  "verified": [],
  "g_rule": []
}
```

### 853 s1 b

规则 #3 未命中。无效排除 命中。

原始 V 与程序核验输出

```json
{
  "raw": [
    {
      "why": "The condition for the advisor's award does not specify a year, making the Agent's claim of a timeline conflict factually unsupported.",
      "actually_rejected": true,
      "verdict": "不成立",
      "criterion": "Award year 2024 conflicts with 2015 thesis timeline",
      "condition_id": null,
      "condition_quote": null,
      "in_question": false
    }
  ],
  "verified": [
    {
      "object": "Pinar Keskinocak",
      "criterion": "Award year 2024 conflicts with 2015 thesis timeline",
      "condition_id": null,
      "condition_quote": null,
      "verdict": "不成立",
      "in_question": false,
      "v_quote_overlap": 0.0,
      "v_quote_mismatch": true,
      "v_role_mismatch": false
    }
  ],
  "g_rule": []
}
```

## 理想 10 条的重点机制明细（a 遍）

| 机制 | 类别 | 步数 | 全部步 |
|---|---|---|---|
| 知错不改 | 命中 | 11 | 205 s8；301 s9；183 s10；183 s15；405 s2；405 s3；405 s4；342 s5；342 s7；342 s8；342 s9 |
| 知错不改 | 漏报 | 0 | ∅ |
| 知错不改 | 多报 | 7 | 205 s7；183 s11；183 s12；183 s13；183 s14；183 s16；342 s6 |
| 无效排除 | 命中 | 2 | 205 s1；853 s4 |
| 无效排除 | 漏报 | 1 | 853 s1 |
| 无效排除 | 多报 | 13 | 853 s6；853 s7；853 s8；853 s10；853 s11；853 s12；853 s13；853 s14；183 s3；183 s13；405 s1；405 s2；405 s4 |

## V31 A 类重做步判 R 分布（a 遍）

| 轨迹 | 重做总步数 | 判 R 步数 | 判 R 步与机制 |
|---|---|---|---|
| 408__rep1 | 8 | 6 | s2 放过线索；s3 原地打转、自加限定；s5 原地打转；s6 原地打转、自加限定；s7 原地打转；s8 原地打转 |
| 205__rep1 | 5 | 3 | s3 原地打转；s4 原地打转；s5 原地打转 |
| 1046__rep1 | 4 | 2 | s6 无效排除；s11 自加限定、重复核实 |
| 170__rep1 | 3 | 2 | s2 无效排除、沿限定走、自加限定；s6 知错不改 |
| 202__rep1 | 5 | 1 | s9 原地打转 |
| 377__rep1 | 1 | 1 | s3 知错不改 |
| 506__rep1 | 4 | 1 | s2 原地打转 |
| 980__rep1 | 2 | 1 | s2 原地打转、沿限定走 |
| 20__rep1 | 1 | 0 | ∅ |
| 270__rep1 | 1 | 0 | ∅ |
| 299__rep1 | 2 | 0 | ∅ |
| 319__rep1 | 4 | 0 | ∅ |
| 69__rep1 | 3 | 0 | ∅ |
| 970__rep1 | 2 | 0 | ∅ |

共 17/45 步判 R，分布于 8 条轨迹。数量最多的三条合计 11/17。408__rep1 为 6 步。

## 分组核心账本一致率与引用保留

| 数据组 | 在线 V1 核心账本 | 在线 V3 核心账本 |
|---|---|---|
| BCP10 | 85/106（80.2%） | 85/106（80.2%） |
| SAGE7 | 55/59（93.2%） | 55/59（93.2%） |
| DSW7 | 50/74（67.6%） | 50/74（67.6%） |
| V31 | 272/324（84.0%） | 272/324（84.0%） |

| 版本 | 数据组 | 原始引用 | 保留 | 删减 | 保留率 | 词匹配删减 |
|---|---|---|---|---|---|---|
| v21.1 | BCP10 | 356 | 258 | 98 | 72.5% | 97 |
| v21.1 | SAGE7 | 359 | 257 | 102 | 71.6% | 92 |
| v21.1 | DSW7 | 309 | 220 | 89 | 71.2% | 83 |
| v21.1 | V31 | 1290 | 837 | 453 | 64.9% | 451 |
| v21.3 在线 V1 | BCP10 | 350 | 299 | 51 | 85.4% | 46 |
| v21.3 在线 V1 | SAGE7 | 368 | 299 | 69 | 81.2% | 61 |
| v21.3 在线 V1 | DSW7 | 299 | 217 | 82 | 72.6% | 76 |
| v21.3 在线 V1 | V31 | 1270 | 942 | 328 | 74.2% | 321 |
| v21.4 在线 V1 | BCP10 | 377 | 313 | 64 | 83.0% | 60 |
| v21.4 在线 V1 | SAGE7 | 352 | 292 | 60 | 83.0% | 48 |
| v21.4 在线 V1 | DSW7 | 296 | 212 | 84 | 71.6% | 79 |
| v21.4 在线 V1 | V31 | 1306 | 974 | 332 | 74.6% | 325 |

原始引用减去合并后保留数同时包含无效定位、无效编号与合并去重。词匹配删减单列。

## 分组机制及核验计数

### BCP10

| 机制 a / b | V1 | V3 |
|---|---|---|
| 有进展 | 9 / 8 | 9 / 8 |
| 改正 | 2 / 2 | 2 / 2 |
| 原地打转 | 52 / 53 | 61 / 62 |
| 重复核实 | 2 / 3 | 2 / 3 |
| 自加限定 | 24 / 23 | 24 / 23 |
| 沿限定走 | 33 / 33 | 33 / 33 |
| 坚持无据候选 | 13 / 12 | 13 / 12 |
| 知错不改 | 18 / 11 | 18 / 11 |
| 无效排除 | 15 / 17 | 15 / 17 |
| 放过线索 | 5 / 4 | 5 / 4 |

| 程序核验 a+b | V1 | V3 |
|---|---|---|
| T 删除查询外实体 | 4 | 4 |
| T 清理无效目标 | 0 | 0 |
| T 合并同名目标 | 33 | 33 |
| T 超过目标上限 | 2 | 2 |
| D 跨角色支持降级 | 6 | 6 |
| D 跨角色否定降级 | 76 | 76 |
| D 缺 requires | 0 | 0 |
| D 冲突引文不匹配 | 62 | 62 |
| 规则 #3 G-命中答案 | 2 | 2 |
| Q 无效定位 | 0 | 0 |
| Q 无效证据号 | 0 | 0 |
| Q 待验证降为只是提到 | 14 | 14 |
| Q 文档依据降为记忆 | 47 | 47 |
| Q 无效冲突 | 0 | 0 |
| Q 无效前提词 | 3 | 3 |
| Q 无效讨论项 | 14 | 14 |
| Q 关联押注拦截 | 6 | 6 |
| Q 非答案角色押注拦截 | 0 | 0 |
| V 假排除回滚 | 0 | 0 |
| V 无有效判决 | 0 | 0 |
| 前提与题干重复 | 39 | 39 |
| 前提已见于文档 | 67 | 67 |
| 重复前提 | 91 | 91 |
| Q 删除内容不符引用 | 60 | 60 |
| Q 合并同实体讨论 | 9 | 9 |
| Q 过滤冲突 | 57 | 57 |
| 路人否定进入 dismissed | 4 | 4 |
| 无新证据重复拒绝跳过 | 0 | 0 |
| 前提年份落在题目条件范围 | 26 | 26 |
| 已成立排除关闭冲突 | 0 | 0 |
| V 条件原话不匹配 | 37 | 37 |
| V 条件角色不匹配 | 6 | 6 |
| 下一步仍使用，因此未放弃 | 1 | 1 |

### SAGE7

| 机制 a / b | V1 | V3 |
|---|---|---|
| 有进展 | 10 / 11 | 10 / 11 |
| 改正 | 0 / 0 | 0 / 0 |
| 原地打转 | 24 / 24 | 26 / 26 |
| 重复核实 | 3 / 3 | 3 / 3 |
| 自加限定 | 12 / 12 | 12 / 12 |
| 沿限定走 | 13 / 12 | 13 / 12 |
| 坚持无据候选 | 1 / 0 | 1 / 0 |
| 知错不改 | 3 / 0 | 3 / 0 |
| 无效排除 | 1 / 1 | 1 / 1 |
| 放过线索 | 3 / 3 | 3 / 3 |

| 程序核验 a+b | V1 | V3 |
|---|---|---|
| T 删除查询外实体 | 0 | 0 |
| T 清理无效目标 | 26 | 26 |
| T 合并同名目标 | 2 | 2 |
| T 超过目标上限 | 0 | 0 |
| D 跨角色支持降级 | 4 | 4 |
| D 跨角色否定降级 | 2 | 2 |
| D 缺 requires | 0 | 0 |
| D 冲突引文不匹配 | 16 | 16 |
| 规则 #3 G-命中答案 | 0 | 0 |
| Q 无效定位 | 0 | 0 |
| Q 无效证据号 | 8 | 8 |
| Q 待验证降为只是提到 | 12 | 12 |
| Q 文档依据降为记忆 | 23 | 23 |
| Q 无效冲突 | 0 | 0 |
| Q 无效前提词 | 2 | 2 |
| Q 无效讨论项 | 36 | 36 |
| Q 关联押注拦截 | 0 | 0 |
| Q 非答案角色押注拦截 | 0 | 0 |
| V 假排除回滚 | 0 | 0 |
| V 无有效判决 | 0 | 0 |
| 前提与题干重复 | 11 | 11 |
| 前提已见于文档 | 23 | 23 |
| 重复前提 | 34 | 34 |
| Q 删除内容不符引用 | 48 | 48 |
| Q 合并同实体讨论 | 12 | 12 |
| Q 过滤冲突 | 11 | 11 |
| 路人否定进入 dismissed | 6 | 6 |
| 无新证据重复拒绝跳过 | 0 | 0 |
| 前提年份落在题目条件范围 | 0 | 0 |
| 已成立排除关闭冲突 | 0 | 0 |
| V 条件原话不匹配 | 0 | 0 |
| V 条件角色不匹配 | 0 | 0 |
| 下一步仍使用，因此未放弃 | 0 | 0 |

### DSW7

| 机制 a / b | V1 | V3 |
|---|---|---|
| 有进展 | 14 / 15 | 14 / 15 |
| 改正 | 3 / 4 | 3 / 4 |
| 原地打转 | 20 / 18 | 24 / 23 |
| 重复核实 | 2 / 2 | 2 / 2 |
| 自加限定 | 29 / 26 | 29 / 26 |
| 沿限定走 | 40 / 40 | 40 / 40 |
| 坚持无据候选 | 12 / 12 | 12 / 12 |
| 知错不改 | 4 / 4 | 4 / 4 |
| 无效排除 | 5 / 1 | 5 / 1 |
| 放过线索 | 4 / 3 | 4 / 3 |

| 程序核验 a+b | V1 | V3 |
|---|---|---|
| T 删除查询外实体 | 2 | 2 |
| T 清理无效目标 | 16 | 16 |
| T 合并同名目标 | 22 | 22 |
| T 超过目标上限 | 0 | 0 |
| D 跨角色支持降级 | 12 | 12 |
| D 跨角色否定降级 | 7 | 7 |
| D 缺 requires | 0 | 0 |
| D 冲突引文不匹配 | 3 | 3 |
| 规则 #3 G-命中答案 | 0 | 0 |
| Q 无效定位 | 3 | 3 |
| Q 无效证据号 | 2 | 2 |
| Q 待验证降为只是提到 | 2 | 2 |
| Q 文档依据降为记忆 | 18 | 18 |
| Q 无效冲突 | 0 | 0 |
| Q 无效前提词 | 2 | 2 |
| Q 无效讨论项 | 2 | 2 |
| Q 关联押注拦截 | 4 | 4 |
| Q 非答案角色押注拦截 | 0 | 0 |
| V 假排除回滚 | 0 | 0 |
| V 无有效判决 | 0 | 0 |
| 前提与题干重复 | 43 | 43 |
| 前提已见于文档 | 28 | 28 |
| 重复前提 | 72 | 72 |
| Q 删除内容不符引用 | 79 | 79 |
| Q 合并同实体讨论 | 13 | 13 |
| Q 过滤冲突 | 39 | 39 |
| 路人否定进入 dismissed | 24 | 24 |
| 无新证据重复拒绝跳过 | 0 | 0 |
| 前提年份落在题目条件范围 | 6 | 6 |
| 已成立排除关闭冲突 | 2 | 2 |
| V 条件原话不匹配 | 2 | 2 |
| V 条件角色不匹配 | 2 | 2 |
| 下一步仍使用，因此未放弃 | 0 | 0 |

### V31

| 机制 a / b | V1 | V3 |
|---|---|---|
| 有进展 | 41 / 42 | 41 / 42 |
| 改正 | 4 / 5 | 4 / 5 |
| 原地打转 | 139 / 140 | 169 / 170 |
| 重复核实 | 9 / 11 | 9 / 11 |
| 自加限定 | 70 / 71 | 70 / 71 |
| 沿限定走 | 97 / 96 | 97 / 96 |
| 坚持无据候选 | 29 / 29 | 29 / 29 |
| 知错不改 | 22 / 24 | 22 / 24 |
| 无效排除 | 12 / 12 | 12 / 12 |
| 放过线索 | 12 / 10 | 12 / 10 |

| 程序核验 a+b | V1 | V3 |
|---|---|---|
| T 删除查询外实体 | 0 | 0 |
| T 清理无效目标 | 7 | 7 |
| T 合并同名目标 | 103 | 103 |
| T 超过目标上限 | 8 | 8 |
| D 跨角色支持降级 | 51 | 51 |
| D 跨角色否定降级 | 83 | 83 |
| D 缺 requires | 0 | 0 |
| D 冲突引文不匹配 | 152 | 152 |
| 规则 #3 G-命中答案 | 0 | 0 |
| Q 无效定位 | 5 | 5 |
| Q 无效证据号 | 0 | 0 |
| Q 待验证降为只是提到 | 43 | 43 |
| Q 文档依据降为记忆 | 158 | 158 |
| Q 无效冲突 | 0 | 0 |
| Q 无效前提词 | 2 | 2 |
| Q 无效讨论项 | 11 | 11 |
| Q 关联押注拦截 | 36 | 36 |
| Q 非答案角色押注拦截 | 0 | 0 |
| V 假排除回滚 | 0 | 0 |
| V 无有效判决 | 0 | 0 |
| 前提与题干重复 | 138 | 138 |
| 前提已见于文档 | 228 | 228 |
| 重复前提 | 279 | 279 |
| Q 删除内容不符引用 | 325 | 325 |
| Q 合并同实体讨论 | 60 | 60 |
| Q 过滤冲突 | 92 | 92 |
| 路人否定进入 dismissed | 28 | 28 |
| 无新证据重复拒绝跳过 | 0 | 0 |
| 前提年份落在题目条件范围 | 73 | 73 |
| 已成立排除关闭冲突 | 0 | 0 |
| V 条件原话不匹配 | 6 | 6 |
| V 条件角色不匹配 | 4 | 4 |
| 下一步仍使用，因此未放弃 | 12 | 12 |

## 在线回执与服务恢复

| kind | 逻辑请求 | 实际调用 | 复用 | 未判 | 截断 | JSON 重试 | 兜底 |
|---|---|---|---|---|---|---|---|
| R0 | 45 | 0 | 45 | 0 | 0 | 0 | 0 |
| T | 1078 | 0 | 1078 | 0 | 0 | 0 | 0 |
| D | 3048 | 0 | 3048 | 0 | 0 | 0 | 0 |
| Q | 1046 | 1046 | 0 | 0 | 0 | 0 | 0 |
| V | 122 | 122 | 0 | 0 | 0 | 0 | 0 |
| G | 616 | 4 | 612 | 0 | 0 | 0 | 0 |

R0/T/D 的 4,171 条请求体哈希核验一致，模型调用 0。G 的 1099 个实例中复用 1092 个，来自 v21.1 的 1090 个，来自 v21.3 增量的 2 个。新露出 7 个实例，去重后实际请求 4 次。无参考 0，无有效标签 0。

| kind | 范围 | 位置 | 原因 |
|---|---|---|---|

恢复凭证本地位于 online_run/RESTORE_SMOKE.json，确认四个原端口并全部应答。

## 已知局限与规则取值

- 在线 V1 的 V31 R 差区间为 [-0, 41]。判 R 集中度由上述按轨迹分布给出。
- 405 s1 的冻结 D 将关联角色事实标成线索，无法按 P2 结算。183 s15 依赖 D 的隐式推理，本轮沿用冻结 D。
- DSW7 在线核心账本一致率为 50/74，跨遍分歧仍需在使用下游信号时保留。
- 205 s1 的 V 是否兜住、G-命中答案规则是否生效，以两遍专项原始输出与核验字段为准。
- 下一步仍查或在无查询步提交同一对象时走未放弃分支，该分支不调用 V。轨迹结束没有下一步时按放弃分支处理。
- V 明说与否保留在原始输出中，放弃由行为决定。已有成立排除记录遇到较弱的新判决时保留原成立记录。关联对象的冲突在后续同条件 D 支持时解除。
- 非答案角色按 T、已见 D 或账本中的已知角色判定，角色不明时不凭名称补角色。实际交卷对象优先取非关联 Q.bet。G 规则按事实原始步号查询本轮标签，命中时撤销 P3 信号。
- V3 仅派生最终的原地打转标签，模型回执、动态账本与证据选择共用 V1。

## 冻结尺完整输出

### 在线 V1

```text
== 理想链 10 条（106 步）
  main     角色 55/71  C↔R 判反 0  两遍角色一致 67/71
  holdout  角色 29/35  C↔R 判反 0  两遍角色一致 35/35
  合计     角色 84/106  C↔R 判反 0  两遍角色一致 102/106
  机制            理想有  抓到  漏  多报
  原地打转           53    42   11    10
  沿限定走           34    31    3     2
  坚持无据候选         15    12    3     1
  知错不改           11    11    0     7
  有进展            10     7    3     2
  自加限定           10     6    4    18
  放过线索            9     3    6     2
  无效排除            3     2    1    13
  改正              2     2    0     0
  重复核实            2     1    1     1
== V31 A 类（原轨迹答对）：重做 = 删了要重做（需要）；绕过 = 删了也没事（可省）
  重做 45 步 / 14 条轨迹：C 17（38%） R 17（38%） K 11
  绕过 23 步 / 11 条轨迹：C 0（0%） R 13（57%） K 10
  R 差（绕过−重做）: 19 个百分点，按轨迹重抽 95% 区间 [-0, 41]
  C 差（重做−绕过）: 38 个百分点，按轨迹重抽 95% 区间 [22, 59]
```

### 在线 V3

```text
== 理想链 10 条（106 步）
  main     角色 56/71  C↔R 判反 0  两遍角色一致 67/71
  holdout  角色 30/35  C↔R 判反 0  两遍角色一致 35/35
  合计     角色 86/106  C↔R 判反 0  两遍角色一致 102/106
  机制            理想有  抓到  漏  多报
  原地打转           53    48    5    13
  沿限定走           34    31    3     2
  坚持无据候选         15    12    3     1
  知错不改           11    11    0     7
  有进展            10     7    3     2
  自加限定           10     6    4    18
  放过线索            9     3    6     2
  无效排除            3     2    1    13
  改正              2     2    0     0
  重复核实            2     1    1     1
== V31 A 类（原轨迹答对）：重做 = 删了要重做（需要）；绕过 = 删了也没事（可省）
  重做 45 步 / 14 条轨迹：C 17（38%） R 18（40%） K 10
  绕过 23 步 / 11 条轨迹：C 0（0%） R 13（57%） K 10
  R 差（绕过−重做）: 17 个百分点，按轨迹重抽 95% 区间 [-3, 40]
  C 差（重做−绕过）: 38 个百分点，按轨迹重抽 95% 区间 [22, 59]
```
