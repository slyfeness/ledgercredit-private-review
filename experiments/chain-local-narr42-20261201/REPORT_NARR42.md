链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。

# narr v4.2 运行回执

20 条轨迹各跑两遍，40 个新请求。34 个封存文件、20 条输入和 20 份需求副本的哈希均已逐个核对。Qwen3.8-27B 双 TP2，MTP=2，CUDA 图捕获上限 512。

| 调用 | 首次有效 | 靠修复才有效 | 最终有效 | 重试 | 截断 |
| --- | --- | --- | --- | --- | --- |
| 40 | 40/40（100.0%） | 0 | 40/40 | 0 | 0 |

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

| 最终失败调用 | 原因 |
| --- | --- |
| 无 | — |

有效 JSON 中缺 claim_checks 的份数为 0。

证据 kind 不合法 0 条。

## 原始返回片段核实

20 条原始日志均已找到且通过来源哈希核验。全文逐字比较，按工具返回的每次出现计数。该统计描述日志返回，不代表语义进展或实际采用。

完整文档编号相同的重复返回 374 次，与首次正文不同为 0 次；去除末尾数字 @offset 后，同一文档重复返回 384 次，其中与首次片段不同为 10 次。输入保持封存版本，详见 INPUT_FRAGMENT_AUDIT.json。

## 思考长度

| 遍 | 返回尝试数 | 字符中位数（最小–最大） |
| --- | --- | --- |
| pass1 | 20 | 57892（9480–98269） |
| pass2 | 20 | 63584（3140–100040） |

| 轨迹 | 调用次数 | 第一遍输入字符 | 第二遍输入字符 | 第一遍思考字符 | 第二遍思考字符 |
| --- | --- | --- | --- | --- | --- |
| new20c_01 | 2 | 35155 | 35155 | 57900 | 47509 |
| new20c_02 | 2 | 33259 | 33259 | 13294 | 19429 |
| new20c_03 | 2 | 178251 | 178251 | 57884 | 71904 |
| new20c_04 | 2 | 27586 | 27586 | 41056 | 34353 |
| new20c_05 | 2 | 34602 | 34602 | 39016 | 44320 |
| new20c_06 | 2 | 110382 | 110382 | 97527 | 99487 |
| new20c_07 | 2 | 57939 | 57939 | 9480 | 91365 |
| new20c_08 | 2 | 158532 | 158532 | 66428 | 72348 |
| new20c_09 | 2 | 59244 | 59244 | 67011 | 70288 |
| new20c_10 | 2 | 144198 | 144198 | 58134 | 70290 |
| new20c_11 | 2 | 35450 | 35450 | 22922 | 24279 |
| new20c_12 | 2 | 34206 | 34206 | 10082 | 3140 |
| new20c_13 | 2 | 94868 | 94868 | 91706 | 63852 |
| new20c_14 | 2 | 51890 | 51890 | 42429 | 40706 |
| new20c_15 | 2 | 60952 | 60952 | 21621 | 27455 |
| new20c_16 | 2 | 151618 | 151618 | 94021 | 86906 |
| new20c_17 | 2 | 41683 | 41683 | 26966 | 46385 |
| new20c_18 | 2 | 91566 | 91566 | 98269 | 99216 |
| new20c_19 | 2 | 116955 | 116955 | 98113 | 100040 |
| new20c_20 | 2 | 50253 | 50253 | 61974 | 63315 |

每次尝试的思考字符数见 JSON 报告。

## 程序核对

以下为 `NARR42_CHECKS.json` 的全部 `per_pass_totals` 和 `normalized_totals`。

```json
{
  "per_pass_totals": {
    "pass1": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "plan_quotes": 181,
      "plan_here": 181,
      "plan_earlier": 0,
      "plan_future": 0,
      "plan_missing": 0,
      "plan_from_bad": 0,
      "rows_without_plan_quote": 0,
      "read_quotes": 257,
      "read_here": 256,
      "read_earlier": 0,
      "read_future": 0,
      "read_missing": 1,
      "prose_bracket_quotes": 0,
      "prose_english_runs": 2,
      "read_plan_rows": 31,
      "read_tag_bad": 3,
      "read_untagged_rows": 6,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "targets": 320,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 402,
      "ev_new": 331,
      "ev_old": 71,
      "ev_kind_bad": 0,
      "ev_ok": 381,
      "ev_near": 1,
      "ev_leak": 0,
      "ev_missing": 1,
      "ev_unknown_doc": 19,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_new_not_returned_here": 15,
      "ev_old_not_earlier": 0,
      "ev_old_from_call_bad": 0,
      "ev_old_no_use": 0,
      "ev_discussed_missing": 0,
      "ev_not_discussed": 241,
      "rows_returned_no_evidence": 22,
      "doc_refs_leak": 0,
      "year_order": 1,
      "repeats": 32,
      "repeat_seg_bad": 0,
      "claims": 93,
      "claim_call_bad": 0,
      "claim_type_bad": 0,
      "claim_quote_missing": 1,
      "claim_quote_future": 0,
      "claim_doc_unknown": 8,
      "claim_later_material": 0,
      "claims_direct": 38,
      "claims_derived": 9,
      "claims_partial": 24,
      "claims_contrary": 3,
      "claims_unsupported": 19,
      "identical_id_sets": 3,
      "coverage_ok_trajs": 20
    },
    "pass2": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "plan_quotes": 187,
      "plan_here": 186,
      "plan_earlier": 0,
      "plan_future": 1,
      "plan_missing": 0,
      "plan_from_bad": 0,
      "rows_without_plan_quote": 0,
      "read_quotes": 268,
      "read_here": 267,
      "read_earlier": 0,
      "read_future": 1,
      "read_missing": 0,
      "prose_bracket_quotes": 0,
      "prose_english_runs": 3,
      "read_plan_rows": 34,
      "read_tag_bad": 0,
      "read_untagged_rows": 21,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "targets": 330,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 322,
      "ev_new": 254,
      "ev_old": 68,
      "ev_kind_bad": 0,
      "ev_ok": 269,
      "ev_near": 2,
      "ev_leak": 0,
      "ev_missing": 1,
      "ev_unknown_doc": 50,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_new_not_returned_here": 42,
      "ev_old_not_earlier": 0,
      "ev_old_from_call_bad": 0,
      "ev_old_no_use": 0,
      "ev_discussed_missing": 0,
      "ev_not_discussed": 162,
      "rows_returned_no_evidence": 39,
      "doc_refs_leak": 0,
      "year_order": 1,
      "repeats": 34,
      "repeat_seg_bad": 0,
      "claims": 98,
      "claim_call_bad": 0,
      "claim_type_bad": 0,
      "claim_quote_missing": 0,
      "claim_quote_future": 0,
      "claim_doc_unknown": 15,
      "claim_later_material": 0,
      "claims_direct": 34,
      "claims_derived": 12,
      "claims_partial": 34,
      "claims_contrary": 1,
      "claims_unsupported": 17,
      "identical_id_sets": 3,
      "coverage_ok_trajs": 20
    }
  },
  "normalized_totals": {
    "pass1": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "plan_quotes": 181,
      "plan_here": 181,
      "plan_earlier": 0,
      "plan_future": 0,
      "plan_missing": 0,
      "plan_from_bad": 0,
      "rows_without_plan_quote": 0,
      "read_quotes": 257,
      "read_here": 256,
      "read_earlier": 0,
      "read_future": 0,
      "read_missing": 1,
      "prose_bracket_quotes": 0,
      "prose_english_runs": 2,
      "read_plan_rows": 31,
      "read_tag_bad": 3,
      "read_untagged_rows": 5,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "targets": 320,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 402,
      "ev_new": 331,
      "ev_old": 71,
      "ev_kind_bad": 0,
      "ev_ok": 381,
      "ev_near": 1,
      "ev_leak": 0,
      "ev_missing": 1,
      "ev_unknown_doc": 19,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_new_not_returned_here": 15,
      "ev_old_not_earlier": 0,
      "ev_old_from_call_bad": 0,
      "ev_old_no_use": 0,
      "ev_discussed_missing": 0,
      "ev_not_discussed": 241,
      "rows_returned_no_evidence": 22,
      "doc_refs_leak": 0,
      "year_order": 1,
      "repeats": 32,
      "repeat_seg_bad": 0,
      "claims": 93,
      "claim_call_bad": 0,
      "claim_type_bad": 0,
      "claim_quote_missing": 1,
      "claim_quote_future": 0,
      "claim_doc_unknown": 8,
      "claim_later_material": 0,
      "claims_direct": 38,
      "claims_derived": 9,
      "claims_partial": 24,
      "claims_contrary": 3,
      "claims_unsupported": 19,
      "identical_id_sets": 3,
      "coverage_ok_trajs": 20
    },
    "pass2": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "plan_quotes": 187,
      "plan_here": 186,
      "plan_earlier": 0,
      "plan_future": 1,
      "plan_missing": 0,
      "plan_from_bad": 0,
      "rows_without_plan_quote": 0,
      "read_quotes": 268,
      "read_here": 267,
      "read_earlier": 0,
      "read_future": 1,
      "read_missing": 0,
      "prose_bracket_quotes": 0,
      "prose_english_runs": 3,
      "read_plan_rows": 34,
      "read_tag_bad": 0,
      "read_untagged_rows": 5,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "targets": 330,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 322,
      "ev_new": 254,
      "ev_old": 68,
      "ev_kind_bad": 0,
      "ev_ok": 269,
      "ev_near": 2,
      "ev_leak": 0,
      "ev_missing": 1,
      "ev_unknown_doc": 50,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_new_not_returned_here": 42,
      "ev_old_not_earlier": 0,
      "ev_old_from_call_bad": 0,
      "ev_old_no_use": 0,
      "ev_discussed_missing": 0,
      "ev_not_discussed": 162,
      "rows_returned_no_evidence": 39,
      "doc_refs_leak": 0,
      "year_order": 1,
      "repeats": 34,
      "repeat_seg_bad": 0,
      "claims": 98,
      "claim_call_bad": 0,
      "claim_type_bad": 0,
      "claim_quote_missing": 0,
      "claim_quote_future": 0,
      "claim_doc_unknown": 15,
      "claim_later_material": 0,
      "claims_direct": 34,
      "claims_derived": 12,
      "claims_partial": 34,
      "claims_contrary": 1,
      "claims_unsupported": 17,
      "identical_id_sets": 3,
      "coverage_ok_trajs": 20
    }
  }
}
```

| 轨迹 | 原样第一遍 | 原样第二遍 | 规整第一遍 | 规整第二遍 |
| --- | --- | --- | --- | --- |
| new20c_01 | 0 | 0 | 0 | 0 |
| new20c_02 | 0 | 0 | 0 | 0 |
| new20c_03 | 1 | 0 | 1 | 0 |
| new20c_04 | 0 | 18 | 0 | 18 |
| new20c_05 | 2 | 0 | 2 | 0 |
| new20c_06 | 1 | 47 | 1 | 47 |
| new20c_07 | 0 | 0 | 0 | 0 |
| new20c_08 | 0 | 0 | 0 | 0 |
| new20c_09 | 0 | 1 | 0 | 1 |
| new20c_10 | 0 | 0 | 0 | 0 |
| new20c_11 | 0 | 0 | 0 | 0 |
| new20c_12 | 4 | 3 | 4 | 3 |
| new20c_13 | 38 | 0 | 38 | 0 |
| new20c_14 | 0 | 0 | 0 | 0 |
| new20c_15 | 0 | 0 | 0 | 0 |
| new20c_16 | 0 | 1 | 0 | 1 |
| new20c_17 | 0 | 0 | 0 | 0 |
| new20c_18 | 0 | 1 | 0 | 1 |
| new20c_19 | 1 | 40 | 1 | 40 |
| new20c_20 | 2 | 0 | 2 | 0 |

## 成本

| 墙钟秒 | 单次中位秒 | 单次最长秒 | 输入 token | 输出 token | 思考 token | 思考占比 | 输出 token/秒 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,904.31 | 976.39 | 1,768.57 | 876832 | 964318 | 740587 | 76.80% | 506.39 |

MTP 接受率 83.35%。两副本 KV 峰值分别为 58.34%、64.98%。
墙钟从首个正式请求发出算到最后完成。token 计入所有返回的尝试。服务未给出思考 token 时，用同模型 tokenizer 估算。

## GPU

模型服务步骤 205054.102 已停，原四卡作业仍在。四卡空闲显存分别为 0、0、0、0 MiB，与加载前一致。GPU 计算进程为 0。
