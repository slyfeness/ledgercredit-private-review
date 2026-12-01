链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。

# narr v4 自拆需求运行回执

四条轨迹各两遍，共 8 个请求。每次只给本轮提示词、题目和轨迹，由同一份 JSON 返回需求清单和链。独立的需求调用为 0。
封存 v4 文件保持原样。原版固定需求运行先发出 8 条，完成 1 条，转为自拆版时取消 7 条。下方统计只算自拆版。

| 请求 | 首答有效 | 修复后有效 | 最终有效 | 重试 | 截断 |
| --- | --- | --- | --- | --- | --- |
| 8 | 8 | 0 | 8 | 0 | 0 |

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

| 最终失败调用 | 理由 |
| --- | --- |
| 无 | — |

| 遍 | 思考字符中位数（最小–最大） |
| --- | --- |
| pass1 | 54774（33786–78343） |
| pass2 | 63680（31081–86448） |

| 轨迹 | 遍 | 输入字符 | 最终思考字符 | 程序标记数 |
| --- | --- | --- | --- | --- |
| new20c_05 | pass1 | 36342 | 33786 | 0 |
| new20c_09 | pass1 | 60664 | 47093 | 0 |
| new20c_13 | pass1 | 96390 | 62454 | 0 |
| new20c_06 | pass1 | 111855 | 78343 | 3 |
| new20c_05 | pass2 | 36342 | 31081 | 1 |
| new20c_09 | pass2 | 60664 | 56418 | 0 |
| new20c_13 | pass2 | 96390 | 70942 | 1 |
| new20c_06 | pass2 | 111855 | 86448 | 16 |

冻结核对规则的总计如下。每遍用该遍在同一次请求中返回的清单。

```json
{
  "pass1": {
    "n_calls": 51,
    "duplicate_calls": 0,
    "rows": 51,
    "why_quotes": 52,
    "why_here": 51,
    "why_earlier": 0,
    "why_future": 1,
    "why_missing": 0,
    "read_quotes": 47,
    "read_here": 46,
    "read_earlier": 0,
    "read_future": 0,
    "read_missing": 1,
    "read_tags": 116,
    "read_tag_bad": 0,
    "read_untagged_rows": 2,
    "targets": 94,
    "target_need_bad": 0,
    "target_empty": 0,
    "rows_without_targets": 0,
    "target_late_info": 0,
    "evidence": 62,
    "ev_ok": 61,
    "ev_near": 0,
    "ev_leak": 0,
    "ev_missing": 1,
    "ev_unknown_doc": 0,
    "ev_bad": 0,
    "ev_bad_needs": 0,
    "ev_not_discussed": 25,
    "doc_refs_leak": 0,
    "program_phrase_quoted": 0,
    "empty_thought_rows": 2,
    "empty_thought_violations": 0,
    "empty_placeholders": 0,
    "coverage_ok_trajs": 4
  },
  "pass2": {
    "n_calls": 51,
    "duplicate_calls": 0,
    "rows": 51,
    "why_quotes": 53,
    "why_here": 52,
    "why_earlier": 0,
    "why_future": 0,
    "why_missing": 1,
    "read_quotes": 49,
    "read_here": 48,
    "read_earlier": 0,
    "read_future": 0,
    "read_missing": 1,
    "read_tags": 101,
    "read_tag_bad": 0,
    "read_untagged_rows": 14,
    "targets": 80,
    "target_need_bad": 15,
    "target_empty": 0,
    "rows_without_targets": 0,
    "target_late_info": 0,
    "evidence": 67,
    "ev_ok": 66,
    "ev_near": 0,
    "ev_leak": 0,
    "ev_missing": 1,
    "ev_unknown_doc": 0,
    "ev_bad": 0,
    "ev_bad_needs": 0,
    "ev_not_discussed": 38,
    "doc_refs_leak": 0,
    "program_phrase_quoted": 0,
    "empty_thought_rows": 2,
    "empty_thought_violations": 0,
    "empty_placeholders": 0,
    "coverage_ok_trajs": 4
  },
  "needs": {
    "pass1": {
      "valid": 4,
      "trajectories": 4,
      "question_words_ok": 18,
      "n_needs": 18
    },
    "pass2": {
      "valid": 4,
      "trajectories": 4,
      "question_words_ok": 19,
      "n_needs": 19
    }
  }
}
```

| 墙钟秒 | 单次中位秒 | 单次最长秒 | 输入 token | 输出 token | 思考 token |
| --- | --- | --- | --- | --- | --- |
| 969.21 | 627.27 | 969.21 | 179156 | 201952 | 156152 |

| 同样本对照 | 最终有效 | 输出 token（所有已返回尝试） |
| --- | --- | --- |
| narr v3 | 7/8 | 376870 |
| narr v3-lite | 8/8 | 224149 |
| narr v4 自拆需求 | 8/8 | 201952 |

MTP 接受率 84.26%，两副本 KV 峰值 14.84%、14.71%。
双 TP2 服务步骤 205054.91 保持常驻。结束时两个副本均无运行或排队请求。作业预计于芝加哥时间 08:20:25 到期。
