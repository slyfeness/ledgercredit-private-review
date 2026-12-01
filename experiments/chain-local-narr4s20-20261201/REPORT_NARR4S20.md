链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。

# narr v2 与 narr v4 自拆需求版 · NEW20C 对照

两份冻结提示词各覆盖 20 条轨迹、两遍。新跑 52 个请求，复用 28 份原始输出。复用文件、编排使用的消息和所有输入哈希均已逐个匹配。配置为 Qwen3.8-27B 双 TP2、MTP=2、CUDA 图捕获上限 512。

| 版本 | 复用编号（各两遍） | 新跑编号（各两遍） | 合计有效 |
| --- | --- | --- | --- |
| narr v2 | 03、05、06、07、08、09、10、13、14、16 | 01、02、04、11、12、15、17、18、19、20 | 40/40 |
| narr v4 自拆 | 05、09、13、06 | 01、02、03、04、07、08、10、11、12、14、15、16、17、18、19、20 | 40/40 |

| 新跑组 | 首答有效 | 修复后有效 | 最终有效 | 重试 | 截断 |
| --- | --- | --- | --- | --- | --- |
| narr v2 | 20/20（100.0%） | 1 | 20/20 | 0 | 0 |
| narr v4 自拆 | 32/32（100.0%） | 0 | 32/32 | 0 | 0 |

| 新跑组 | 重试原因 | 次数 |
| --- | --- | --- |
| narr v2 | 无 | 0 |
| narr v4 自拆 | 无 | 0 |

| 新跑最终失败调用 | 原因 |
| --- | --- |
| 无 | — |

## 思考长度

| 版本 | 遍 | 返回尝试数（含复用） | 字符中位数（最小–最大） |
| --- | --- | --- | --- |
| narr v2 | pass1 | 20 | 38202（6295–94910） |
| narr v2 | pass2 | 20 | 33980（5423–95611） |
| narr v4 自拆 | pass1 | 20 | 48555（13626–101634） |
| narr v4 自拆 | pass2 | 20 | 55554（10171–96465） |

| 版本 | 轨迹 | 调用数 | 第一遍来源 | 第一遍输入字符 | 第一遍思考字符 | 第二遍来源 | 第二遍输入字符 | 第二遍思考字符 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| narr v2 | new20c_01 | 2 | 新跑 | 34364 | 54204 | 新跑 | 34364 | 31275 |
| narr v2 | new20c_02 | 2 | 新跑 | 32474 | 6295 | 新跑 | 32474 | 5423 |
| narr v2 | new20c_03 | 2 | 复用 | 176873 | 28219 | 复用 | 176873 | 50880 |
| narr v2 | new20c_04 | 2 | 新跑 | 26730 | 23778 | 新跑 | 26730 | 7551 |
| narr v2 | new20c_05 | 2 | 复用 | 33803 | 33260 | 复用 | 33803 | 34001 |
| narr v2 | new20c_06 | 2 | 复用 | 109133 | 80765 | 复用 | 109133 | 78211 |
| narr v2 | new20c_07 | 2 | 复用 | 56826 | 59053 | 复用 | 56826 | 33584 |
| narr v2 | new20c_08 | 2 | 复用 | 157231 | 91533 | 复用 | 157231 | 76253 |
| narr v2 | new20c_09 | 2 | 复用 | 58080 | 35411 | 复用 | 58080 | 43891 |
| narr v2 | new20c_10 | 2 | 复用 | 142726 | 88217 | 复用 | 142726 | 47665 |
| narr v2 | new20c_11 | 2 | 新跑 | 34586 | 37678 | 新跑 | 34586 | 23601 |
| narr v2 | new20c_12 | 2 | 新跑 | 33455 | 10395 | 新跑 | 33455 | 9070 |
| narr v2 | new20c_13 | 2 | 复用 | 93661 | 63374 | 复用 | 93661 | 33959 |
| narr v2 | new20c_14 | 2 | 复用 | 51019 | 38727 | 复用 | 51019 | 16938 |
| narr v2 | new20c_15 | 2 | 新跑 | 59939 | 34318 | 新跑 | 59939 | 29589 |
| narr v2 | new20c_16 | 2 | 复用 | 149873 | 60251 | 复用 | 149873 | 60146 |
| narr v2 | new20c_17 | 2 | 新跑 | 40744 | 25980 | 新跑 | 40744 | 37327 |
| narr v2 | new20c_18 | 2 | 新跑 | 90316 | 94910 | 新跑 | 90316 | 95611 |
| narr v2 | new20c_19 | 2 | 新跑 | 115634 | 88332 | 新跑 | 115634 | 70092 |
| narr v2 | new20c_20 | 2 | 新跑 | 49066 | 28198 | 新跑 | 49066 | 24975 |
| narr v4 自拆 | new20c_01 | 2 | 新跑 | 36890 | 59057 | 新跑 | 36890 | 43837 |
| narr v4 自拆 | new20c_02 | 2 | 新跑 | 34989 | 20488 | 新跑 | 34989 | 12984 |
| narr v4 自拆 | new20c_03 | 2 | 新跑 | 179507 | 50237 | 新跑 | 179507 | 41601 |
| narr v4 自拆 | new20c_04 | 2 | 新跑 | 29241 | 23947 | 新跑 | 29241 | 41218 |
| narr v4 自拆 | new20c_05 | 2 | 复用 | 36342 | 33786 | 复用 | 36342 | 31081 |
| narr v4 自拆 | new20c_06 | 2 | 复用 | 111855 | 78343 | 复用 | 111855 | 86448 |
| narr v4 自拆 | new20c_07 | 2 | 新跑 | 59380 | 44066 | 新跑 | 59380 | 65865 |
| narr v4 自拆 | new20c_08 | 2 | 新跑 | 159900 | 73941 | 新跑 | 159900 | 60057 |
| narr v4 自拆 | new20c_09 | 2 | 复用 | 60664 | 47093 | 复用 | 60664 | 56418 |
| narr v4 自拆 | new20c_10 | 2 | 新跑 | 145358 | 40715 | 新跑 | 145358 | 60589 |
| narr v4 自拆 | new20c_11 | 2 | 新跑 | 37106 | 28762 | 新跑 | 37106 | 22200 |
| narr v4 自拆 | new20c_12 | 2 | 新跑 | 35975 | 13626 | 新跑 | 35975 | 10171 |
| narr v4 自拆 | new20c_13 | 2 | 复用 | 96390 | 62454 | 复用 | 96390 | 70942 |
| narr v4 自拆 | new20c_14 | 2 | 新跑 | 53552 | 28231 | 新跑 | 53552 | 34516 |
| narr v4 自拆 | new20c_15 | 2 | 新跑 | 62446 | 41973 | 新跑 | 62446 | 24905 |
| narr v4 自拆 | new20c_16 | 2 | 新跑 | 152543 | 99335 | 新跑 | 152543 | 62627 |
| narr v4 自拆 | new20c_17 | 2 | 新跑 | 43266 | 50017 | 新跑 | 43266 | 54690 |
| narr v4 自拆 | new20c_18 | 2 | 新跑 | 93036 | 101634 | 新跑 | 93036 | 96465 |
| narr v4 自拆 | new20c_19 | 2 | 新跑 | 118322 | 66251 | 新跑 | 118322 | 58230 |
| narr v4 自拆 | new20c_20 | 2 | 新跑 | 51583 | 53164 | 新跑 | 51583 | 61524 |

每次尝试的思考字符数记在 JSON 报告。

## 程序核对

以下为冻结核对程序的合计。规整视图来自封存的程序规则，原始回执保持原样。

```json
{
  "v2": {
    "pass1": {
      "n_steps": 173,
      "quotes_total": 173,
      "quotes_here": 171,
      "quotes_cut": 2,
      "quotes_short": 1,
      "quotes_other_step": 0,
      "quotes_missing": 2,
      "plan_quotes": 165,
      "plan_quotes_ok": 165,
      "plan_quotes_near": 0,
      "reason_quotes": 99,
      "reason_quotes_ok": 99,
      "reason_quotes_near": 0,
      "facts_total": 148,
      "facts_ok": 146,
      "facts_near": 1,
      "facts_leak": 0,
      "facts_missing": 1,
      "facts_unknown_doc": 0,
      "facts_bad": 0,
      "doc_refs": 195,
      "doc_refs_leak": 0,
      "doc_refs_unknown": 0,
      "leak_places": 0,
      "rows": 173,
      "chars_want": 6798,
      "chars_got": 12296,
      "chars_read": 23342,
      "chars_next": 5926,
      "chars_quotes": 17204,
      "not_discussed_tags": 29,
      "next_mentions_actual": 1,
      "plan_maybe_differs": 60,
      "coverage_ok_trajs": 20,
      "avg_chars_per_row": 279.5,
      "avg_chars_per_row_without_quotes": 180.1,
      "avg_want": 39.3,
      "avg_got": 71.1,
      "avg_read": 134.9,
      "avg_next": 34.3
    },
    "pass2": {
      "n_steps": 173,
      "quotes_total": 173,
      "quotes_here": 170,
      "quotes_cut": 7,
      "quotes_short": 4,
      "quotes_other_step": 0,
      "quotes_missing": 3,
      "plan_quotes": 164,
      "plan_quotes_ok": 164,
      "plan_quotes_near": 0,
      "reason_quotes": 88,
      "reason_quotes_ok": 88,
      "reason_quotes_near": 0,
      "facts_total": 161,
      "facts_ok": 158,
      "facts_near": 0,
      "facts_leak": 1,
      "facts_missing": 2,
      "facts_unknown_doc": 0,
      "facts_bad": 0,
      "doc_refs": 186,
      "doc_refs_leak": 2,
      "doc_refs_unknown": 0,
      "leak_places": 1,
      "rows": 173,
      "chars_want": 6070,
      "chars_got": 12088,
      "chars_read": 22935,
      "chars_next": 5780,
      "chars_quotes": 16388,
      "not_discussed_tags": 28,
      "next_mentions_actual": 0,
      "plan_maybe_differs": 60,
      "coverage_ok_trajs": 20,
      "avg_chars_per_row": 270.9,
      "avg_chars_per_row_without_quotes": 176.2,
      "avg_want": 35.1,
      "avg_got": 69.9,
      "avg_read": 132.6,
      "avg_next": 33.4
    }
  },
  "v4s_raw": {
    "pass1": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 190,
      "why_here": 189,
      "why_earlier": 0,
      "why_future": 1,
      "why_missing": 0,
      "read_quotes": 183,
      "read_here": 180,
      "read_earlier": 0,
      "read_future": 2,
      "read_missing": 1,
      "read_tags": 388,
      "read_tag_bad": 0,
      "read_untagged_rows": 18,
      "targets": 293,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 2,
      "evidence": 280,
      "ev_ok": 279,
      "ev_near": 0,
      "ev_leak": 0,
      "ev_missing": 1,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 119,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "coverage_ok_trajs": 20,
      "needs_valid": 20,
      "needs_question_words_ok": 85,
      "needs_total": 85
    },
    "pass2": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 183,
      "why_here": 180,
      "why_earlier": 0,
      "why_future": 0,
      "why_missing": 3,
      "read_quotes": 200,
      "read_here": 196,
      "read_earlier": 0,
      "read_future": 0,
      "read_missing": 4,
      "read_tags": 360,
      "read_tag_bad": 0,
      "read_untagged_rows": 35,
      "targets": 283,
      "target_need_bad": 15,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 304,
      "ev_ok": 301,
      "ev_near": 0,
      "ev_leak": 1,
      "ev_missing": 2,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 142,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "coverage_ok_trajs": 20,
      "needs_valid": 20,
      "needs_question_words_ok": 85,
      "needs_total": 85
    }
  },
  "v4s_normalized": {
    "pass1": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 190,
      "why_here": 189,
      "why_earlier": 0,
      "why_future": 1,
      "why_missing": 0,
      "read_quotes": 183,
      "read_here": 180,
      "read_earlier": 0,
      "read_future": 2,
      "read_missing": 1,
      "read_tags": 419,
      "read_tag_bad": 0,
      "read_untagged_rows": 5,
      "targets": 293,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 2,
      "evidence": 280,
      "ev_ok": 279,
      "ev_near": 0,
      "ev_leak": 0,
      "ev_missing": 1,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 119,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "coverage_ok_trajs": 20
    },
    "pass2": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 183,
      "why_here": 180,
      "why_earlier": 0,
      "why_future": 0,
      "why_missing": 3,
      "read_quotes": 200,
      "read_here": 196,
      "read_earlier": 0,
      "read_future": 0,
      "read_missing": 4,
      "read_tags": 404,
      "read_tag_bad": 0,
      "read_untagged_rows": 5,
      "targets": 304,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 304,
      "ev_ok": 301,
      "ev_near": 0,
      "ev_leak": 1,
      "ev_missing": 2,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 142,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "coverage_ok_trajs": 20
    }
  }
}
```

| 轨迹 | v2 第一遍 | v2 第二遍 | v4 原样第一遍 | v4 原样第二遍 | v4 规整第一遍 | v4 规整第二遍 |
| --- | --- | --- | --- | --- | --- | --- |
| new20c_01 | 0 | 0 | 0 | 1 | 0 | 1 |
| new20c_02 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_03 | 0 | 4 | 1 | 1 | 1 | 1 |
| new20c_04 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_05 | 0 | 0 | 0 | 1 | 0 | 1 |
| new20c_06 | 1 | 1 | 3 | 16 | 3 | 1 |
| new20c_07 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_08 | 0 | 0 | 0 | 2 | 0 | 2 |
| new20c_09 | 2 | 3 | 0 | 0 | 0 | 0 |
| new20c_10 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_11 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_12 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_13 | 0 | 0 | 0 | 1 | 0 | 1 |
| new20c_14 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_15 | 0 | 0 | 0 | 2 | 0 | 2 |
| new20c_16 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_17 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_18 | 0 | 0 | 3 | 0 | 3 | 0 |
| new20c_19 | 0 | 0 | 0 | 1 | 0 | 1 |
| new20c_20 | 0 | 0 | 0 | 0 | 0 | 0 |

表中为各条 `problems` 的条数。

## 成本（新跑）

| 版本 | 墙钟秒 | 单次中位秒 | 单次最长秒 | 输入 token | 输出 token | 思考 token | 思考占比 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| narr v2 | 1,621.31 | 398.01 | 1,213.11 | 295694 | 260030 | 227098 | 87.34% |
| narr v4 自拆 | 1,539.82 | 725.57 | 1,466.88 | 715532 | 624086 | 497422 | 79.70% |

整个新跑窗口 1621.32 秒。两组墙钟窗口重叠。输出 token 包含所有返回的尝试，思考 token 缺少服务用量时使用同模型 tokenizer 估算。

| 同一副本采样区间 | MTP 接受率 | 副本 1 KV 峰值 | 副本 2 KV 峰值 |
| --- | --- | --- | --- |
| narr v2 | 78.36% | 3.01% | — |
| narr v4 自拆 | 92.03% | — | 2.67% |
| 两版同跑 | 82.59% | 52.53% | 53.21% |
| 全程 | 82.64% | 52.53% | 53.21% |

副本级指标按采样区间归类。两版同时运行的区间单列，不能归给某一个版本。

## GPU

服务步骤 205054.91 已停。四卡停服后显存分别为 0、0、0、0 MiB，与加载前一致，计算进程为 0。原作业 205054 保留。
