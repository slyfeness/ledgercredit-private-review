链的质量由 Claude 判断；程序核对通过只代表出处和结构没问题。

# narr v3-lite 运行回执

4 条轨迹各跑两遍。原样复用 v3 的 4 份信息需求。Qwen3.8-27B 双 TP2，MTP=2，CUDA 图捕获上限 512。

| 调用 | 首次有效 | 靠修复才有效 | 最终有效 | 重试 | 截断 |
| --- | --- | --- | --- | --- | --- |
| 8 | 8/8（100.0%） | 0 | 8/8 | 0 | 0 |

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

| 最终失败调用 | 原因 |
| --- | --- |
| 无 | — |

## 思考长度

| 遍 | 返回尝试数 | 字符中位数（最小–最大） |
| --- | --- | --- |
| pass1 | 4 | 79887（33746–92931） |
| pass2 | 4 | 75563（35623–88856） |

| 轨迹 | 调用次数 | 第一遍输入字符 | 第二遍输入字符 | 第一遍思考字符 | 第二遍思考字符 |
| --- | --- | --- | --- | --- | --- |
| new20c_05 | 2 | 33829 | 33829 | 33746 | 35623 |
| new20c_09 | 2 | 58342 | 58342 | 67682 | 62439 |
| new20c_13 | 2 | 94055 | 94055 | 92931 | 88687 |
| new20c_06 | 2 | 109889 | 109889 | 92092 | 88856 |

每次尝试的思考字符数见 JSON 报告。

## 程序核对

以下为 `NARR3L_CHECKS.json` 的全部 `per_pass_totals`。

```json
{
  "pass1": {
    "n_calls": 51,
    "duplicate_calls": 0,
    "rows": 51,
    "why_quotes": 42,
    "why_quotes_ok": 42,
    "und_items": 151,
    "und_quotes": 145,
    "und_quotes_ok": 145,
    "und_need_bad": 0,
    "targets": 63,
    "target_need_bad": 0,
    "target_empty": 0,
    "rows_without_targets": 0,
    "target_late_info": 0,
    "evidence": 40,
    "ev_ok": 40,
    "ev_near": 0,
    "ev_leak": 0,
    "ev_missing": 0,
    "ev_unknown_doc": 0,
    "ev_bad": 0,
    "ev_bad_needs": 0,
    "ev_not_discussed": 14,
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
    "why_quotes": 51,
    "why_quotes_ok": 51,
    "und_items": 114,
    "und_quotes": 111,
    "und_quotes_ok": 111,
    "und_need_bad": 0,
    "targets": 60,
    "target_need_bad": 0,
    "target_empty": 0,
    "rows_without_targets": 0,
    "target_late_info": 0,
    "evidence": 46,
    "ev_ok": 46,
    "ev_near": 0,
    "ev_leak": 0,
    "ev_missing": 0,
    "ev_unknown_doc": 0,
    "ev_bad": 0,
    "ev_bad_needs": 0,
    "ev_not_discussed": 17,
    "doc_refs_leak": 0,
    "program_phrase_quoted": 0,
    "empty_thought_rows": 2,
    "empty_thought_violations": 0,
    "empty_placeholders": 0,
    "coverage_ok_trajs": 4
  },
  "needs": {
    "valid": 4,
    "trajectories": 4
  }
}
```

| 轨迹 | 第一遍问题数 | 第二遍问题数 |
| --- | --- | --- |
| new20c_05 | 0 | 0 |
| new20c_09 | 0 | 0 |
| new20c_13 | 0 | 0 |
| new20c_06 | 0 | 0 |

## 成本

| 墙钟秒 | 单次中位秒 | 单次最长秒 | 输入 token | 输出 token | 思考 token | 思考占比 | 输出 token/秒 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000.44 | 717.57 | 1,000.44 | 169430 | 224149 | 180225 | 80.40% | 224.05 |

MTP 接受率 86.00%。两副本 KV 峰值分别为 14.84%、15.18%。
墙钟从首个正式请求发出算到最后完成。token 计入所有返回的尝试。服务未给出思考 token 时，用同模型 tokenizer 估算。

| 同样本对照 | 最终有效 | 输出 token（所有已返回尝试） |
| --- | --- | --- |
| narr v3 | 7/8 | 376870 |
| narr v3-lite | 8/8 | 224149 |

输出 token 变化 -40.52%。v3 有一次取消的尝试无用量回执。

## GPU

模型服务步骤 205054.88 已停，原四卡作业仍在。四卡空闲显存分别为 0、0、0、0 MiB，与加载前一致。GPU 计算进程为 0。
