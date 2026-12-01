# LEDGER v5 运行回执

质量由 Claude 判断；程序检查只代表出处和结构，疑点不等于错误。

## 哈希与测试

35 项封存文件、8 条运行输入、1 条封存离线测试夹具全部哈希通过，复制后再次通过；封存离线测试 ALL TESTS PASSED；9 项客户端专项测试通过。冻结代码和提示词未修改。

## 思考开关自检

| 模式 | reasoning_content 字符数 | content 字符数 | 结果 |
| --- | --- | --- | --- |
| off | 0 | 14 | True |
| on | 206 | 15 | True |

## 速度和用量

顺序：off/pass1 → off/pass2 → on/pass1。双 TP2、MTP=2、CUDA 图上限 512、上下文 98304，temperature=0.6、top_p=0.95。只通过逐请求 enable_thinking 区分模式。

阶段墙钟含本阶段分词、排队、生成、统计；请求墙钟从第一个请求发出至最后一个返回。token 包含所有尝试，思考 token 无服务端拆分值时用同模型 tokenizer 估算。

| 组 | 遍 | 阶段 | 调用/尝试 | 阶段墙钟秒 | 请求墙钟秒 | 输出 token | 其中思考 | 最长单次秒 | 截断 | 最终失败 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| off | pass1 | evid | 103/104 | 162.8 | 93.13 | 12215 | 0 | 85.89 | 0 | 0 |
| off | pass1 | stage | 119/119 | 65.05 | 63.48 | 57701 | 0 | 36.2 | 0 | 0 |
| off | pass1 | claim | 87/91 | 17.51 | 16.35 | 9328 | 0 | 8.15 | 0 | 0 |
| off | pass2 | evid | 103/103 | 174.74 | 124.79 | 14662 | 0 | 124.79 | 0 | 0 |
| off | pass2 | stage | 119/120 | 66.65 | 64.94 | 55688 | 0 | 45.04 | 0 | 0 |
| off | pass2 | claim | 103/106 | 26.68 | 25.33 | 11517 | 0 | 21.72 | 0 | 0 |
| on | pass1 | evid | 103/105 | 859.05 | 801.2 | 640202 | 604534 | 628.76 | 0 | 0 |
| on | pass1 | stage | 119/119 | 1057.12 | 1054.03 | 1073471 | 963979 | 440.28 | 0 | 0 |
| on | pass1 | claim | 370/370 | 552.51 | 545.78 | 562529 | 523236 | 211.15 | 0 | 0 |

| 组 | 遍 | 合计调用 | 阶段墙钟合计秒 | 请求墙钟合计秒 | 输入 token | 输出 token | 其中思考 | 截断 | 最终失败 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| off | pass1 | 309 | 245.35 | 172.96 | 777472 | 79244 | 0 | 0 | 0 |
| off | pass2 | 325 | 268.08 | 215.06 | 911319 | 81867 | 0 | 0 | 0 |
| on | pass1 | 592 | 2468.68 | 2401.01 | 2062770 | 2276202 | 2091749 | 0 | 0 |

| 组 | 遍 | 阶段 | 首答有效 | 修复 | 重试 | 重试原因 | 最终失败调用 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| off | pass1 | evid | 102 | 0 | 1 | {"json:JSONDecodeError_after_repair": 1} | [] |
| off | pass1 | stage | 119 | 0 | 0 | {} | [] |
| off | pass1 | claim | 83 | 0 | 4 | {"json:JSONDecodeError_after_repair": 4} | [] |
| off | pass2 | evid | 103 | 0 | 0 | {} | [] |
| off | pass2 | stage | 118 | 0 | 1 | {"json:JSONDecodeError_after_repair": 1} | [] |
| off | pass2 | claim | 100 | 0 | 3 | {"json:JSONDecodeError_after_repair": 3} | [] |
| on | pass1 | evid | 101 | 0 | 2 | {"json:JSONDecodeError_after_repair": 2} | [] |
| on | pass1 | stage | 119 | 0 | 0 | {} | [] |
| on | pass1 | claim | 370 | 0 | 0 | {} | [] |

## 程序记录（仅条数）

| 组 | 遍 | 轨迹 | claim_log | missing_evid_calls | missing_stage_calls | program_flags | prop_flags | prop_log | stage_log |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| off | pass1 | new20c_06 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| off | pass1 | new20c_09 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| off | pass1 | new20c_10 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| off | pass1 | new20c_13 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| off | pass1 | new20c_15 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| off | pass1 | new20c_16 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| off | pass1 | new20c_18 | 0 | 0 | 0 | 4 | 0 | 0 | 0 |
| off | pass1 | new20c_19 | 3 | 0 | 0 | 3 | 0 | 0 | 0 |
| off | pass2 | new20c_06 | 0 | 0 | 0 | 3 | 2 | 0 | 0 |
| off | pass2 | new20c_09 | 0 | 0 | 0 | 3 | 7 | 0 | 0 |
| off | pass2 | new20c_10 | 1 | 0 | 0 | 3 | 1 | 0 | 2 |
| off | pass2 | new20c_13 | 0 | 0 | 0 | 2 | 1 | 0 | 3 |
| off | pass2 | new20c_15 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| off | pass2 | new20c_16 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| off | pass2 | new20c_18 | 0 | 0 | 0 | 5 | 8 | 0 | 0 |
| off | pass2 | new20c_19 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| on | pass1 | new20c_06 | 0 | 0 | 0 | 2 | 8 | 0 | 0 |
| on | pass1 | new20c_09 | 0 | 0 | 0 | 6 | 1 | 0 | 0 |
| on | pass1 | new20c_10 | 0 | 0 | 0 | 1 | 2 | 0 | 0 |
| on | pass1 | new20c_13 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| on | pass1 | new20c_15 | 0 | 0 | 0 | 6 | 0 | 0 | 0 |
| on | pass1 | new20c_16 | 0 | 0 | 0 | 0 | 13 | 0 | 0 |
| on | pass1 | new20c_18 | 0 | 0 | 0 | 3 | 3 | 0 | 0 |
| on | pass1 | new20c_19 | 0 | 0 | 0 | 1 | 3 | 0 | 0 |

### off: per_pass_totals_normalised（原样）

```json
{
  "pass1": {
    "n_calls": 119,
    "duplicate_calls": 0,
    "rows": 119,
    "plan_quotes": 211,
    "plan_here": 211,
    "plan_earlier": 0,
    "plan_future": 0,
    "plan_missing": 0,
    "plan_from_bad": 0,
    "rows_without_plan_quote": 0,
    "read_quotes": 546,
    "read_here": 546,
    "read_earlier": 0,
    "read_future": 0,
    "read_missing": 0,
    "prose_bracket_quotes": 0,
    "prose_english_runs": 10,
    "read_plan_rows": 23,
    "read_tag_bad": 0,
    "read_untagged_rows": 7,
    "empty_thought_rows": 3,
    "empty_thought_violations": 0,
    "targets": 213,
    "target_need_bad": 0,
    "target_empty": 0,
    "rows_without_targets": 0,
    "target_late_info": 0,
    "evidence": 259,
    "ev_new": 160,
    "ev_old": 99,
    "ev_kind_bad": 0,
    "ev_ok": 215,
    "ev_near": 0,
    "ev_leak": 0,
    "ev_missing": 44,
    "ev_unknown_doc": 0,
    "ev_bad": 0,
    "ev_bad_needs": 0,
    "ev_new_not_returned_here": 0,
    "ev_old_not_earlier": 0,
    "ev_old_from_call_bad": 0,
    "ev_old_no_use": 0,
    "ev_discussed_missing": 0,
    "ev_not_discussed": 139,
    "rows_returned_no_evidence": 63,
    "doc_refs_leak": 0,
    "year_order": 0,
    "repeats": 0,
    "repeat_seg_bad": 0,
    "claims": 87,
    "claim_call_bad": 0,
    "claim_type_bad": 0,
    "claim_quote_missing": 0,
    "claim_quote_future": 0,
    "claim_doc_unknown": 0,
    "claim_later_material": 0,
    "claims_direct": 40,
    "claims_derived": 1,
    "claims_partial": 12,
    "claims_contrary": 0,
    "claims_unsupported": 34,
    "identical_id_sets": 1,
    "why_borrowed_from_query": 2,
    "read_names_not_in_thinking": 2,
    "read_judgment_without_quote": 0,
    "read_plan_only_rows": 4,
    "old_use_seg_bad": 0,
    "old_use_seg_missing": 0,
    "leads": 270,
    "lead_status_bad": 0,
    "lead_untouched_but_discussed": 83,
    "lead_plan_without_intent": 0,
    "termination_wording": 0,
    "claim_type_bad43": 0,
    "claims_checked_none": 32,
    "claims_unlocatable": 2,
    "doc_ids_normalised": 0,
    "doc_ids_ambiguous": 0,
    "doc_ids_unknown": 0,
    "coverage_ok_trajs": 8
  },
  "pass2": {
    "n_calls": 119,
    "duplicate_calls": 0,
    "rows": 119,
    "plan_quotes": 197,
    "plan_here": 197,
    "plan_earlier": 0,
    "plan_future": 0,
    "plan_missing": 0,
    "plan_from_bad": 0,
    "rows_without_plan_quote": 0,
    "read_quotes": 424,
    "read_here": 424,
    "read_earlier": 0,
    "read_future": 0,
    "read_missing": 0,
    "prose_bracket_quotes": 0,
    "prose_english_runs": 15,
    "read_plan_rows": 21,
    "read_tag_bad": 0,
    "read_untagged_rows": 6,
    "empty_thought_rows": 3,
    "empty_thought_violations": 0,
    "targets": 202,
    "target_need_bad": 0,
    "target_empty": 0,
    "rows_without_targets": 0,
    "target_late_info": 0,
    "evidence": 361,
    "ev_new": 277,
    "ev_old": 84,
    "ev_kind_bad": 0,
    "ev_ok": 324,
    "ev_near": 1,
    "ev_leak": 0,
    "ev_missing": 36,
    "ev_unknown_doc": 0,
    "ev_bad": 0,
    "ev_bad_needs": 0,
    "ev_new_not_returned_here": 0,
    "ev_old_not_earlier": 0,
    "ev_old_from_call_bad": 0,
    "ev_old_no_use": 0,
    "ev_discussed_missing": 0,
    "ev_not_discussed": 251,
    "rows_returned_no_evidence": 78,
    "doc_refs_leak": 0,
    "year_order": 1,
    "repeats": 0,
    "repeat_seg_bad": 0,
    "claims": 103,
    "claim_call_bad": 0,
    "claim_type_bad": 0,
    "claim_quote_missing": 0,
    "claim_quote_future": 0,
    "claim_doc_unknown": 0,
    "claim_later_material": 0,
    "claims_direct": 53,
    "claims_derived": 0,
    "claims_partial": 12,
    "claims_contrary": 0,
    "claims_unsupported": 38,
    "identical_id_sets": 1,
    "why_borrowed_from_query": 0,
    "read_names_not_in_thinking": 2,
    "read_judgment_without_quote": 0,
    "read_plan_only_rows": 3,
    "old_use_seg_bad": 0,
    "old_use_seg_missing": 0,
    "leads": 377,
    "lead_status_bad": 0,
    "lead_untouched_but_discussed": 40,
    "lead_plan_without_intent": 0,
    "termination_wording": 0,
    "claim_type_bad43": 0,
    "claims_checked_none": 36,
    "claims_unlocatable": 2,
    "doc_ids_normalised": 0,
    "doc_ids_ambiguous": 0,
    "doc_ids_unknown": 0,
    "coverage_ok_trajs": 8
  }
}
```

### on: per_pass_totals_normalised（原样）

```json
{
  "pass1": {
    "n_calls": 119,
    "duplicate_calls": 0,
    "rows": 119,
    "plan_quotes": 225,
    "plan_here": 225,
    "plan_earlier": 0,
    "plan_future": 0,
    "plan_missing": 0,
    "plan_from_bad": 0,
    "rows_without_plan_quote": 0,
    "read_quotes": 729,
    "read_here": 729,
    "read_earlier": 0,
    "read_future": 0,
    "read_missing": 0,
    "prose_bracket_quotes": 1,
    "prose_english_runs": 29,
    "read_plan_rows": 16,
    "read_tag_bad": 0,
    "read_untagged_rows": 9,
    "empty_thought_rows": 3,
    "empty_thought_violations": 0,
    "targets": 632,
    "target_need_bad": 0,
    "target_empty": 0,
    "rows_without_targets": 0,
    "target_late_info": 0,
    "evidence": 762,
    "ev_new": 506,
    "ev_old": 256,
    "ev_kind_bad": 0,
    "ev_ok": 635,
    "ev_near": 17,
    "ev_leak": 0,
    "ev_missing": 110,
    "ev_unknown_doc": 0,
    "ev_bad": 0,
    "ev_bad_needs": 0,
    "ev_new_not_returned_here": 0,
    "ev_old_not_earlier": 0,
    "ev_old_from_call_bad": 0,
    "ev_old_no_use": 0,
    "ev_discussed_missing": 0,
    "ev_not_discussed": 451,
    "rows_returned_no_evidence": 12,
    "doc_refs_leak": 0,
    "year_order": 0,
    "repeats": 0,
    "repeat_seg_bad": 0,
    "claims": 370,
    "claim_call_bad": 0,
    "claim_type_bad": 0,
    "claim_quote_missing": 0,
    "claim_quote_future": 0,
    "claim_doc_unknown": 0,
    "claim_later_material": 0,
    "claims_direct": 71,
    "claims_derived": 82,
    "claims_partial": 137,
    "claims_contrary": 10,
    "claims_unsupported": 70,
    "identical_id_sets": 1,
    "why_borrowed_from_query": 0,
    "read_names_not_in_thinking": 1,
    "read_judgment_without_quote": 0,
    "read_plan_only_rows": 6,
    "old_use_seg_bad": 0,
    "old_use_seg_missing": 0,
    "leads": 578,
    "lead_status_bad": 0,
    "lead_untouched_but_discussed": 105,
    "lead_plan_without_intent": 0,
    "termination_wording": 0,
    "claim_type_bad43": 0,
    "claims_checked_none": 64,
    "claims_unlocatable": 6,
    "doc_ids_normalised": 0,
    "doc_ids_ambiguous": 0,
    "doc_ids_unknown": 0,
    "coverage_ok_trajs": 8
  }
}
```

## GPU

模型步骤 207439.6 已停止；四卡空闲读数 0 / 0 / 0 / 0 MiB，与加载前一致，无 GPU 计算进程。207439 一周分配保留。
