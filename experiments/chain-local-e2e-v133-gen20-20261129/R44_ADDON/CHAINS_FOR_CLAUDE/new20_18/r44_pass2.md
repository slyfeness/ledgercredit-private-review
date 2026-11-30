# new20_18 r44 第 2 遍

## 已证实环节和答案出现

```json
{
  "verified": [
    {
      "fact": "Ursula Graham Bower 生卒年 1914-1988，1945 年获 MBE",
      "basis": "第 1 步文档 wiki25:5867650"
    },
    {
      "fact": "Mary Soames 为丘吉尔最幼子，生卒年 1922-2014，1945 年获 MBE",
      "basis": "第 5 步文档 wiki25:6158544"
    }
  ],
  "answer_seen": [
    {
      "step": 5,
      "doc": "wiki25:6158544"
    }
  ]
}
```

## 方向与产出

```json
[
  {
    "what": "Mary Soames",
    "kind": "候选",
    "from_step": 3,
    "to_step": 6,
    "yield": "第 5 步文档证实了生卒年和 MBE",
    "is_gold": "不适用"
  },
  {
    "what": "非军事人员限定",
    "kind": "限定",
    "from_step": 1,
    "to_step": 6,
    "yield": "无产出（文档显示 Mary 为军事服务获奖，Agent 未处理此矛盾）",
    "is_gold": "不适用"
  },
  {
    "what": "计算逻辑：年份差 vs 实足年龄",
    "kind": "方向",
    "from_step": 5,
    "to_step": 6,
    "yield": "第 6 步改为实足年龄计算导致答案错误",
    "is_gold": "否"
  }
]
```

## 第 1 步

**want**

查 Ursula Graham Bower 生卒年和 1945 MBE 信息

**got**

新文档 wiki25:5867650：1914-1988，1945 年 4 月获 MBE

**turn**

agent 说「So her lifespan is 1988 - 1914 = 74 years.」——文档支持生卒年，计算正确；仍押找丘吉尔最幼子。

## 第 2 步

**want**

查丘吉尔最幼子 1945 MBE 非军事人员

**got**

新文档：丘吉尔生平、时间线、雕像等，无子女具体信息

**turn**

agent 说「I need to find the youngest child of Winston Churchill who received an MBE in 1945 and was non-military.」——文档未提供子女信息，agent 继续搜索；无候选。

## 第 3 步

**want**

再查丘吉尔子女 1945 MBE

**got**

旧文档（第 2 步）

**turn**

agent 说「Churchill had three daughters: Diana, Sarah, and Mary.」——凭记忆，文档未证；仍押找 Mary。

## 第 4 步

**本步检索返回为空**

**want**

查丘吉尔子女 Diana Sarah Mary 生卒年 MBE

**got**

无新文档

**turn**

agent 说「Mary (Mary Soames) was the youngest child, born in 1925.」——凭记忆（实际 1922），文档未证；仍押 Mary。

## 第 5 步

**want**

查 Mary Soames MBE 1945

**got**

新文档 wiki25:6158544：1922-2014，1945 年获 MBE，军事服务（meritorious military services）

**turn**

agent 说「Difference: 92 - 74 = 18 years」——文档证实生卒年，计算得 18（年份差）；但忽略文档中「military services」与题目「non-military」的矛盾；押 Mary，计算结果 18。

## 第 6 步

**want**

验证 Ursula 生卒年

**got**

旧文档（第 1 步）

**turn**

agent 说「I'll submit 17 as the answer.」——改为按实足年龄计算（91-74=17），与第 5 步年份差逻辑（18）冲突；提交 17，导致错误。

## 关键转折

```json
[
  {
    "step": 5,
    "kind": "拿到答案",
    "what": "找到 Mary Soames 并计算出 18",
    "why": "文档提供了计算 18 所需的全部数据，但 Agent 未提交而是选择验证"
  },
  {
    "step": 6,
    "kind": "错过",
    "what": "改变计算逻辑从年份差变为实足年龄",
    "why": "导致答案从正确的 18 变为错误的 17，且未处理「非军事」约束矛盾"
  }
]
```

## 最终结局

提交 17，标准答案 18。失败原因：第 6 步将计算逻辑从年份差（92-74=18）改为实足年龄差（91-74=17），且未处理文档中 Mary 为「军事服务」获奖与题目「非军事」要求的矛盾。
