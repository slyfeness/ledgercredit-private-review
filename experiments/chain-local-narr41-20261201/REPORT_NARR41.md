链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。

# narr v4.1 运行回执

20 条轨迹各跑两遍，40 个新请求。32 个封存文件、20 条输入和 20 份需求副本的哈希均已逐个核对。Qwen3.8-27B 双 TP2，MTP=2，CUDA 图捕获上限 512。

| 调用 | 首次有效 | 靠修复才有效 | 最终有效 | 重试 | 截断 |
| --- | --- | --- | --- | --- | --- |
| 40 | 39/40（97.5%） | 0 | 40/40 | 1 | 0 |

| 重试原因 | 次数 |
| --- | --- |
| json:no_object | 1 |

| 最终失败调用 | 原因 |
| --- | --- |
| 无 | — |

有效 JSON 中缺 claim_checks 的份数为 0。

## 思考长度

| 遍 | 返回尝试数 | 字符中位数（最小–最大） |
| --- | --- | --- |
| pass1 | 20 | 61603（11600–110467） |
| pass2 | 21 | 63786（12380–99017） |

| 轨迹 | 调用次数 | 第一遍输入字符 | 第二遍输入字符 | 第一遍思考字符 | 第二遍思考字符 |
| --- | --- | --- | --- | --- | --- |
| new20c_01 | 2 | 36735 | 36735 | 80251 | 72228 |
| new20c_02 | 2 | 34839 | 34839 | 16532 | 14358 |
| new20c_03 | 2 | 179741 | 179741 | 63278 | 67858 |
| new20c_04 | 2 | 29166 | 29166 | 46233 | 39511 |
| new20c_05 | 2 | 36164 | 36164 | 44135 | 33747 |
| new20c_06 | 2 | 111962 | 111962 | 110467 | 77598 |
| new20c_07 | 2 | 59519 | 59519 | 54417 | 55487 |
| new20c_08 | 2 | 160112 | 160112 | 66295 | 97908 |
| new20c_09 | 2 | 60806 | 60806 | 71010 | 67625 |
| new20c_10 | 2 | 145778 | 145778 | 89116 | 79913 |
| new20c_11 | 2 | 37012 | 37012 | 61635 | 37886 |
| new20c_12 | 2 | 35786 | 35786 | 11600 | 12380 |
| new20c_13 | 2 | 96448 | 96448 | 65206 | 68667 |
| new20c_14 | 2 | 53452 | 53452 | 45607 | 49652 |
| new20c_15 | 2 | 62532 | 62532 | 31368 | 37556 |
| new20c_16 | 2 | 153198 | 153198 | 61571 | 64663 |
| new20c_17 | 2 | 43245 | 43245 | 61098 | 61291 |
| new20c_18 | 2 | 93146 | 93146 | 75395 | 99017 |
| new20c_19 | 2 | 118535 | 118535 | 70299 | 71719 |
| new20c_20 | 2 | 51833 | 51833 | 39581 | 63786 |

每次尝试的思考字符数见 JSON 报告。

## 程序核对

以下为 `NARR41_CHECKS.json` 的全部 `per_pass_totals` 和 `normalized_totals`。

```json
{
  "per_pass_totals": {
    "pass1": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 185,
      "why_here": 184,
      "why_earlier": 0,
      "why_future": 0,
      "why_missing": 1,
      "read_quotes": 280,
      "read_here": 275,
      "read_earlier": 0,
      "read_future": 0,
      "read_missing": 5,
      "read_tags": 471,
      "read_tag_bad": 1,
      "read_untagged_rows": 6,
      "targets": 319,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 266,
      "ev_ok": 262,
      "ev_near": 2,
      "ev_leak": 0,
      "ev_missing": 2,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 126,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "claims": 168,
      "claim_call_bad": 0,
      "claim_status_bad": 0,
      "claim_later_material": 1,
      "claim_doc_unknown": 0,
      "claims_located": 99,
      "claims_partial": 30,
      "claims_unlocated": 39,
      "identical_returns": 3,
      "coverage_ok_trajs": 20
    },
    "pass2": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 197,
      "why_here": 196,
      "why_earlier": 0,
      "why_future": 1,
      "why_missing": 0,
      "read_quotes": 217,
      "read_here": 211,
      "read_earlier": 0,
      "read_future": 1,
      "read_missing": 5,
      "read_tags": 490,
      "read_tag_bad": 0,
      "read_untagged_rows": 5,
      "targets": 325,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 2,
      "evidence": 238,
      "ev_ok": 238,
      "ev_near": 0,
      "ev_leak": 0,
      "ev_missing": 0,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 77,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "claims": 182,
      "claim_call_bad": 0,
      "claim_status_bad": 0,
      "claim_later_material": 0,
      "claim_doc_unknown": 0,
      "claims_located": 106,
      "claims_partial": 45,
      "claims_unlocated": 31,
      "identical_returns": 3,
      "coverage_ok_trajs": 20
    }
  },
  "normalized_totals": {
    "pass1": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 185,
      "why_here": 184,
      "why_earlier": 0,
      "why_future": 0,
      "why_missing": 1,
      "read_quotes": 280,
      "read_here": 275,
      "read_earlier": 0,
      "read_future": 0,
      "read_missing": 5,
      "read_tags": 474,
      "read_tag_bad": 1,
      "read_untagged_rows": 5,
      "targets": 319,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 0,
      "evidence": 266,
      "ev_ok": 262,
      "ev_near": 2,
      "ev_leak": 0,
      "ev_missing": 2,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 126,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "claims": 168,
      "claim_call_bad": 0,
      "claim_status_bad": 0,
      "claim_later_material": 1,
      "claim_doc_unknown": 0,
      "claims_located": 99,
      "claims_partial": 30,
      "claims_unlocated": 39,
      "identical_returns": 3,
      "coverage_ok_trajs": 20
    },
    "pass2": {
      "n_calls": 173,
      "duplicate_calls": 0,
      "rows": 173,
      "why_quotes": 197,
      "why_here": 196,
      "why_earlier": 0,
      "why_future": 1,
      "why_missing": 0,
      "read_quotes": 217,
      "read_here": 211,
      "read_earlier": 0,
      "read_future": 1,
      "read_missing": 5,
      "read_tags": 490,
      "read_tag_bad": 0,
      "read_untagged_rows": 5,
      "targets": 325,
      "target_need_bad": 0,
      "target_empty": 0,
      "rows_without_targets": 0,
      "target_late_info": 2,
      "evidence": 238,
      "ev_ok": 238,
      "ev_near": 0,
      "ev_leak": 0,
      "ev_missing": 0,
      "ev_unknown_doc": 0,
      "ev_bad": 0,
      "ev_bad_needs": 0,
      "ev_not_discussed": 77,
      "doc_refs_leak": 0,
      "program_phrase_quoted": 0,
      "empty_thought_rows": 5,
      "empty_thought_violations": 0,
      "empty_placeholders": 0,
      "claims": 182,
      "claim_call_bad": 0,
      "claim_status_bad": 0,
      "claim_later_material": 0,
      "claim_doc_unknown": 0,
      "claims_located": 106,
      "claims_partial": 45,
      "claims_unlocated": 31,
      "identical_returns": 3,
      "coverage_ok_trajs": 20
    }
  }
}
```

| 轨迹 | 原样第一遍 | 原样第二遍 | 规整第一遍 | 规整第二遍 |
| --- | --- | --- | --- | --- |
| new20c_01 | 0 | 1 | 0 | 1 |
| new20c_02 | 0 | 0 | 0 | 0 |
| new20c_03 | 1 | 0 | 1 | 0 |
| new20c_04 | 0 | 0 | 0 | 0 |
| new20c_05 | 1 | 0 | 1 | 0 |
| new20c_06 | 0 | 2 | 0 | 2 |
| new20c_07 | 1 | 0 | 1 | 0 |
| new20c_08 | 0 | 0 | 0 | 0 |
| new20c_09 | 1 | 1 | 1 | 1 |
| new20c_10 | 1 | 1 | 1 | 1 |
| new20c_11 | 0 | 1 | 0 | 1 |
| new20c_12 | 0 | 0 | 0 | 0 |
| new20c_13 | 0 | 0 | 0 | 0 |
| new20c_14 | 0 | 0 | 0 | 0 |
| new20c_15 | 1 | 0 | 1 | 0 |
| new20c_16 | 3 | 0 | 3 | 0 |
| new20c_17 | 0 | 1 | 0 | 1 |
| new20c_18 | 0 | 2 | 0 | 2 |
| new20c_19 | 1 | 0 | 1 | 0 |
| new20c_20 | 0 | 0 | 0 | 0 |

## 成本

| 墙钟秒 | 单次中位秒 | 单次最长秒 | 输入 token | 输出 token | 思考 token | 思考占比 | 输出 token/秒 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,935.09 | 967.54 | 1,748.46 | 921154 | 958169 | 773804 | 80.76% | 495.16 |

MTP 接受率 83.61%。两副本 KV 峰值分别为 60.60%、59.51%。
墙钟从首个正式请求发出算到最后完成。token 计入所有返回的尝试。服务未给出思考 token 时，用同模型 tokenizer 估算。

## GPU

模型服务步骤 205054.97 已停，原四卡作业仍在。四卡空闲显存分别为 0、0、0、0 MiB，与加载前一致。GPU 计算进程为 0。
