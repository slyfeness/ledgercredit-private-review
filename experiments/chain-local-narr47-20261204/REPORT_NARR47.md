链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式、记录规模、引用核对和开销，程序疑点不等于错误。

# Narr v4.7 三条双遍效率报告

冻结文件、三条输入及离线测试均通过。沿用 v4.6 的六行窗口。每遍 11 个窗口。

## 冻结记录

```json
{
  "plan": {
    "CODEX_INSTRUCTION_NARR47.md": "8ed3c23e228b7cf2998ad903707577f291876ffe21dd2463aa1b955f3e83fa11",
    "NEEDS_REF/new20c_01.json": "433918c473551b5421169f636926ef610714f1650bbba8c36525ced12666e428",
    "NEEDS_REF/new20c_02.json": "44d0b4870a553d7d46e4dbca3397e2a964887b9ed4d99dbf34d9295ffd366d9d",
    "NEEDS_REF/new20c_03.json": "bd8fe1643c1dabaf5b4c5391ed98eea4dba637eeb9eb8a0d7b0d6165026f8bc0",
    "NEEDS_REF/new20c_04.json": "69c82790e44d52bef7c039e274d80c9b399955f6dd089272e1c377828d53addd",
    "NEEDS_REF/new20c_05.json": "cf9cdb2c35b713f6035142a292ecb57761165ca73291a221729d8a5a385dc118",
    "NEEDS_REF/new20c_06.json": "eb9b632f17472ed39e296b1f09335ac8ba630588cca4efb2757eea614384fc53",
    "NEEDS_REF/new20c_07.json": "01288cf854e61cf90784ba5cf237ba91f8df12bcf7a7b2bd2c21be27220a44b3",
    "NEEDS_REF/new20c_08.json": "25eaa44337bd3a2ff5275796ccba1f40d1ff63a3a4c18b24840eb82c2c4af7cc",
    "NEEDS_REF/new20c_09.json": "02c709b1d8fca46796347f4ee7acc298cef9dceeb7a7247c991f5e4461fcf0dd",
    "NEEDS_REF/new20c_10.json": "64bafbd709a1071e24eb1070acb27215034b933e357a4cdbe0fa86723cfc403f",
    "NEEDS_REF/new20c_11.json": "ce1f42796475c24fbe26154c6c14a0a82bbdb0eb57dcebecbf5ccd92b450cd7c",
    "NEEDS_REF/new20c_12.json": "6f110fcf01162c24d6a6f51ab5323b5792827671929c497dd62dbec06a10ef87",
    "NEEDS_REF/new20c_13.json": "5220a04d47126f22a742fbb6adaf7fb6ed531792e03b59df75ffaac4d904ad13",
    "NEEDS_REF/new20c_14.json": "e10c4214c122e00f4847b6ab7393e97233bf3e492ebd82cd80e9dc154483123e",
    "NEEDS_REF/new20c_15.json": "c53b3486b5d7a110a8ace826c0518487006b333e0cd26ca0cdafbf7bc3720d1d",
    "NEEDS_REF/new20c_16.json": "867680603b640b3201347bd50ae1dbbc48e251b0a57708a214cc73ce826ba339",
    "NEEDS_REF/new20c_17.json": "9e2180102d1e9f32c686d6424c49ce1b12e975cee7906cb4473870afdb3a2f60",
    "NEEDS_REF/new20c_18.json": "34d59ecef625dae25030c4ecd2f736eed1cac693927c9a173f86973e4c08927e",
    "NEEDS_REF/new20c_19.json": "ff7d74693d3078439039e5e4b204a78139c76e598e3754b86f4c19d7aa0012fd",
    "NEEDS_REF/new20c_20.json": "19b68cd99315703b6ffc90e6ca81b22e34b51c491572632c3a123ff113eb7e31",
    "PROMPT_NARR_V46.json": "2464a28cbab5d07eb0e70e46312984e24a152724e34ae88f7884383591553cb8",
    "PROMPT_NARR_V47.json": "48d5e94e4b003a48333dc151a6f460394433315a51a7678a2728d27a9cf8c33a",
    "PROMPT_V46_SYSTEM.md": "29cbdb232e1bbb1f753b7df28d1450fefabf871c0cd416514a042364f206c3bf",
    "PROMPT_V47_SYSTEM.md": "e4374649c7bfe9fb61ef00830e68400850ce76cccca36d8275dbaa8b3c881daf",
    "make_prompt_v47.py": "63df160d808f4a01d8d2ca3c2dd5df7a297822dfd485194ec8fe26b729f5e3ec",
    "narr44.py": "654c7360ce41f26dfc707cdda4a746dfa2d6beb5a827eff6260dfd59dd681618",
    "narr46.py": "80e0cc35ca36dcd801d4611d8985bba8920b970dfe4c21dc2c2f64acc0052381",
    "narr47.py": "6e928f5409692f82ec1b1706d4575fedd3c1fbf9f88975aa397589837fb18b8f",
    "stage_chain.py": "d282809dae998908552cdfc6f0ea496e6d16bc5d2880ed97c189f30841906368",
    "test_narr47.py": "74fae638501ab6b3a3003c56b7d1dee79978025e90a7be1866894998fb6df717"
  },
  "inputs": {
    "new20c_13.md": "e8ee11bba425936ad195e34efcf5343c2b4de8ba4e529f716e00d0bb590ace1c",
    "new20c_18.md": "9c96ddee0c2e94c2f47eea48dc395c93ffe8c600b53a274df24707a3caca6fbe",
    "new20c_19.md": "6727c73ca40ccb9965eaa9b86e0a9f793be906d49f409755d4563a561d53f078"
  },
  "manifest_sha256": "14b051de8536d1288da8e5473f372f1a6c83b7b3423e96afe10faf0ee60f3331",
  "preview_sha256": "79ee4d5bcd7e42adce6243c752c125ea4ecc3b676c11c815702c9f435fd95430",
  "jobs_sha256": "e9c52999fc94128addc62ea9ec0864b0ed9e46b65bde316ff592748f17efe46b",
  "driver": {
    "run_narr47.py": "8a261018a599f1726cf0ce4521cc4fc0ba1d8fa5b6b046d55564753bd73b32ae",
    "request_narr47.py": "d8303c48d01ad0695094444e083bca257d8f18e11598283da58b8950b8e3671f",
    "report_narr47.py": "28fada30daf92b6801221d51ed39e2cbc9c4b19d09388f2b36ca78207034d8a3",
    "report_narr47_metrics.py": "d42277419fa6caaa003a3a9a819d55859a182455bf5c54a77e302a221f69cf5a",
    "service_backend_narr47.py": "c91b01ad404d36bb6565867694007632c70cf4b0eef29ef184383a2b230e247f",
    "client_relay_narr47.py": "45007ea801723c4691c1b2d3d05f5f4e772ae4674e2401b299548d57384fb804",
    "relay_narr47.py": "68f14fbbb2786ea3a9b7033ea941e4c220a8a4739ca2f5e9076cd5874af5a611",
    "serve_narr47.sh": "f8141ddcaed2831bcf2a0ccfaa06731b57a8014c9b1ac23949a7c9b9479610eb",
    "smoke_narr47.py": "160d2c3606db3bca73f26f8882c7f96b066162a1b2becad86976067b9c3b6c6f",
    "stop_narr47.py": "2cc674ad69f191420e22847519743f9a5b8e585228ac4c1b7e525709d1725c0d"
  },
  "selection": "window:40000:6",
  "calls_per_pass": 11,
  "selection_origin": "v4.6 frozen windows; 22 corresponding windows matched in each of v4.6 and v4.5",
  "windows": {
    "new20c_13": [
      "1-5",
      "6-11",
      "12-17",
      "18-19"
    ],
    "new20c_18": [
      "1-6",
      "7-12",
      "13-18"
    ],
    "new20c_19": [
      "1-3",
      "4-8",
      "9-14",
      "15-18"
    ]
  },
  "revision_sha256": "b86cd953646c85c345a0be088db85fc1dc28a06dacaea585deabd3b6343f8d5f",
  "service": {
    "allocation": 207439,
    "model": "Qwen3.8-27B",
    "replicas": 2,
    "tp": 2,
    "mtp": 2,
    "context": 98304,
    "temperature": 0.6,
    "top_p": 0.95,
    "thinking": true,
    "cuda_graph_cap": 512,
    "prefix_caching": true,
    "max_parallel_per_replica": 12,
    "output_context_reserve": 0
  }
}
```

## 三版同窗口对照

基线墙钟取对应 22 个窗口的首发到末收跨度，包含旧试验与其他窗口共享队列的影响。当前墙钟从本轮正式派发起算。思考和正文取服务字段或同一模型分词器分开计数，总输出含重试。

| 指标 | v45 | v46 | v47 |
| --- | --- | --- | --- |
| calls | 22 | 22 | 22 |
| input_tokens | 231958 | 212546 | 231620 |
| reasoning_tokens | 447213 | 257315 | 258945 |
| final_json_text_tokens | 74850 | 79562 | 63078 |
| all_output_tokens | 523281 | 336937 | 322083 |
| wall_seconds | 2934.91 | 652.89 | 473.71 |
| mean_trace_seconds | 2213.87 | 564.87 | 420.56 |
| median_trace_seconds | 2001.68 | 581.89 | 422.77 |
| first_valid | 21 | 22 | 22 |
| repaired_attempts | 0 | 0 | 1 |
| retries | 1 | 0 | 0 |
| truncations | 0 | 0 | 0 |
| missing_rows | 0 | 0 | 0 |

| 版本 | 思考占输出 | 思考 token 最小 | 中位 | 最大 | 最终失败窗口 |
| --- | --- | --- | --- | --- | --- |
| v45 | 0.85 | 4377 | 21255 | 29136 | 0 |
| v46 | 0.76 | 1045 | 12721.50 | 17475 | 0 |
| v47 | 0.80 | 3068 | 12774.00 | 19037 | 0 |

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

| 失败窗口 | 涉及行 | 原因 |
| --- | --- | --- |
| 无 | — | — |

## 记录规模与引用回查

v4.5 和 v4.6 的引用从各自的 NORMALISED 回查，v4.5 的单字段引用按一段原文计。同一口径统计已出现行内的空 evidence 和空 needs。

| 版本 | 证据数 | 认知数 | 空 needs 证据 | 空 evidence 行 | understanding_without_quote | plan_quotes_not_found | evidence_quotes_not_found | understanding_quotes_not_found | evidence_quotes_near_only | understanding_quotes_near_only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v45 | 144 | 325 | 0 | 75 | 2 | 5 | 1 | 1 | 0 | 0 |
| v46 | 148 | 110 | 47 | 41 | 12 | 17 | 3 | 0 | 0 | 0 |
| v47 | 33 | 108 | 2 | 88 | 0 | 8 | 0 | 1 | 0 | 0 |

| 轨迹 | 遍 | 版本 | 调用 | 证据 | 认知 | 空 needs | 空 evidence 行 | 输入 | 思考 | 末次有效正文 | 总输出 | 轨迹秒 | understanding_without_quote | plan_quotes_not_found | evidence_quotes_not_found | understanding_quotes_not_found | evidence_quotes_near_only | understanding_quotes_near_only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| new20c_13 | pass1 | v45 | 4 | 11 | 36 | 0 | 15 | 35624 | 62517 | 9715 | 72243 | 1963.61 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_13 | pass1 | v46 | 4 | 23 | 20 | 13 | 5 | 33887 | 41262 | 14758 | 56037 | 626.23 | 0 | 13 | 2 | 0 | 0 | 0 |
| new20c_13 | pass1 | v47 | 4 | 4 | 18 | 0 | 15 | 37355 | 51806 | 11715 | 63542 | 473.70 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_13 | pass2 | v45 | 4 | 12 | 37 | 0 | 15 | 35624 | 68723 | 10344 | 79074 | 1935.40 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_13 | pass2 | v46 | 4 | 29 | 18 | 8 | 4 | 33887 | 45196 | 14186 | 59390 | 652.00 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_13 | pass2 | v47 | 4 | 3 | 18 | 0 | 16 | 37355 | 39655 | 10193 | 49856 | 408.52 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_18 | pass1 | v45 | 3 | 21 | 65 | 0 | 16 | 41900 | 62796 | 12441 | 76428 | 2039.75 | 0 | 2 | 0 | 0 | 0 | 0 |
| new20c_18 | pass1 | v46 | 3 | 4 | 18 | 0 | 15 | 30750 | 30367 | 9050 | 39423 | 453.86 | 6 | 0 | 0 | 0 | 0 | 0 |
| new20c_18 | pass1 | v47 | 3 | 3 | 18 | 0 | 16 | 33351 | 31296 | 10174 | 41477 | 463.15 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_18 | pass2 | v45 | 3 | 14 | 58 | 0 | 16 | 32084 | 60196 | 11405 | 71605 | 1695.73 | 0 | 2 | 0 | 1 | 0 | 0 |
| new20c_18 | pass2 | v46 | 3 | 24 | 18 | 21 | 8 | 30750 | 37240 | 12293 | 49544 | 466.67 | 0 | 4 | 0 | 0 | 0 | 0 |
| new20c_18 | pass2 | v47 | 3 | 3 | 18 | 0 | 16 | 33351 | 31124 | 9473 | 40603 | 360.70 | 0 | 0 | 0 | 1 | 0 | 0 |
| new20c_19 | pass1 | v45 | 4 | 52 | 70 | 0 | 6 | 43363 | 97330 | 16245 | 113586 | 2713.83 | 2 | 0 | 0 | 0 | 0 | 0 |
| new20c_19 | pass1 | v46 | 4 | 38 | 18 | 5 | 3 | 41636 | 50653 | 15412 | 66074 | 537.55 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_19 | pass1 | v47 | 4 | 10 | 18 | 0 | 12 | 45104 | 57309 | 10808 | 68126 | 437.01 | 0 | 0 | 0 | 0 | 0 | 0 |
| new20c_19 | pass2 | v45 | 4 | 34 | 59 | 0 | 7 | 43363 | 95651 | 14700 | 110345 | 2934.90 | 0 | 1 | 1 | 0 | 0 | 0 |
| new20c_19 | pass2 | v46 | 4 | 30 | 18 | 0 | 6 | 41636 | 52597 | 13863 | 66469 | 652.89 | 6 | 0 | 1 | 0 | 0 | 0 |
| new20c_19 | pass2 | v47 | 4 | 10 | 18 | 2 | 13 | 45104 | 47755 | 10715 | 58479 | 380.29 | 0 | 8 | 0 | 0 | 0 | 0 |

## 两遍差异，第二遍减第一遍

| 轨迹 | 证据差 | 认知差 | 输入差 | 思考差 | 总输出差 | 秒差 |
| --- | --- | --- | --- | --- | --- | --- |
| new20c_13 | -1 | 0 | 0 | -12151 | -13686 | -65.18 |
| new20c_18 | 0 | 0 | 0 | -172 | -874 | -102.44 |
| new20c_19 | 0 | 0 | 0 | -9554 | -9647 | -56.72 |

## 关联对照

对每个 v4.6 窗口只读现存 RAW46，在内存重建并核对关联以外的字段一致，再运行 v4.7 associate()。候选链接按每条采用条目携带的候选数组计数。

| 口径 | uses | located_source | candidates | not_found | candidate_links |
| --- | --- | --- | --- | --- | --- |
| v46_original | 83 | 39 | 42 | 2 | 188 |
| v46_with_v47_program | 83 | 39 | 41 | 3 | 145 |
| v47 | 106 | 32 | 65 | 9 | 167 |

| 轨迹 | 遍 | 口径 | uses | located_source | candidates | not_found | candidate_links | 核对疑点 | 合并疑点 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| new20c_13 | pass1 | v46_original | 14 | 6 | 8 | 0 | 41 | — | — |
| new20c_13 | pass1 | v46_with_v47_program | 14 | 6 | 8 | 0 | 33 | — | — |
| new20c_13 | pass1 | v47 | 21 | 6 | 15 | 0 | 33 | 2 | 0 |
| new20c_13 | pass2 | v46_original | 20 | 10 | 10 | 0 | 50 | — | — |
| new20c_13 | pass2 | v46_with_v47_program | 20 | 10 | 10 | 0 | 45 | — | — |
| new20c_13 | pass2 | v47 | 9 | 5 | 3 | 1 | 5 | 3 | 0 |
| new20c_18 | pass1 | v46_original | 9 | 3 | 6 | 0 | 18 | — | — |
| new20c_18 | pass1 | v46_with_v47_program | 9 | 3 | 6 | 0 | 16 | — | — |
| new20c_18 | pass1 | v47 | 21 | 5 | 13 | 3 | 27 | 3 | 0 |
| new20c_18 | pass2 | v46_original | 13 | 4 | 9 | 0 | 30 | — | — |
| new20c_18 | pass2 | v46_with_v47_program | 13 | 4 | 8 | 1 | 15 | — | — |
| new20c_18 | pass2 | v47 | 25 | 4 | 16 | 5 | 29 | 6 | 0 |
| new20c_19 | pass1 | v46_original | 11 | 8 | 3 | 0 | 16 | — | — |
| new20c_19 | pass1 | v46_with_v47_program | 11 | 8 | 3 | 0 | 14 | — | — |
| new20c_19 | pass1 | v47 | 16 | 6 | 10 | 0 | 46 | 4 | 0 |
| new20c_19 | pass2 | v46_original | 16 | 8 | 6 | 2 | 33 | — | — |
| new20c_19 | pass2 | v46_with_v47_program | 16 | 8 | 6 | 2 | 22 | — | — |
| new20c_19 | pass2 | v47 | 14 | 6 | 8 | 0 | 27 | 8 | 0 |

| 遍 | uses | located_source | candidates | not_found | candidate_links |
| --- | --- | --- | --- | --- | --- |
| pass1 | 58 | 17 | 38 | 3 | 106 |
| pass2 | 48 | 15 | 27 | 6 | 61 |

这些是程序回查状态，文档定位不等于语义支持核验。

## 引用与程序核对原表

```json
{
  "per_pass_quote_report": {
    "pass1": {
      "understanding_records": 54,
      "understanding_without_quote": 0,
      "plan_quotes": 134,
      "plan_quotes_not_found": 0,
      "evidence_quotes": 48,
      "evidence_quotes_not_found": 0,
      "evidence_quotes_near_only": 0,
      "understanding_quotes": 203,
      "understanding_quotes_not_found": 0,
      "understanding_quotes_near_only": 0,
      "note": "near = 近似匹配，不是逐字原文；不自动生成替代引用，不因引用问题重新调用模型"
    },
    "pass2": {
      "understanding_records": 54,
      "understanding_without_quote": 0,
      "plan_quotes": 111,
      "plan_quotes_not_found": 8,
      "evidence_quotes": 44,
      "evidence_quotes_not_found": 0,
      "evidence_quotes_near_only": 0,
      "understanding_quotes": 182,
      "understanding_quotes_not_found": 1,
      "understanding_quotes_near_only": 0,
      "note": "near = 近似匹配，不是逐字原文；不自动生成替代引用，不因引用问题重新调用模型"
    }
  },
  "per_pass_totals": {
    "pass1": {
      "rows_expected": 55,
      "rows_present": 55,
      "rows_missing": 0,
      "rows_extra": 0,
      "targets": 55,
      "evidence": 17,
      "understanding": 54,
      "bad_need": 0,
      "plan_quotes": 134,
      "plan_quote_missing": 0,
      "why_borrows_query": 0,
      "evidence_doc_not_returned_here": 0,
      "evidence_on_old_doc": 0,
      "evidence_no_quote": 0,
      "evidence_quotes": 48,
      "evidence_quote_exact": 48,
      "evidence_quote_near": 0,
      "evidence_quote_missing": 0,
      "evidence_name_not_in_doc": 5,
      "u_on_empty_segment": 0,
      "u_no_quote": 0,
      "u_quotes": 203,
      "u_quote_exact": 203,
      "u_quote_near": 0,
      "u_quote_missing": 0,
      "u_name_not_in_thinking": 4,
      "uses": 58
    },
    "pass2": {
      "rows_expected": 55,
      "rows_present": 55,
      "rows_missing": 0,
      "rows_extra": 0,
      "targets": 55,
      "evidence": 16,
      "understanding": 54,
      "bad_need": 0,
      "plan_quotes": 111,
      "plan_quote_missing": 8,
      "why_borrows_query": 3,
      "evidence_doc_not_returned_here": 0,
      "evidence_on_old_doc": 0,
      "evidence_no_quote": 0,
      "evidence_quotes": 44,
      "evidence_quote_exact": 44,
      "evidence_quote_near": 0,
      "evidence_quote_missing": 0,
      "evidence_name_not_in_doc": 1,
      "u_on_empty_segment": 0,
      "u_no_quote": 0,
      "u_quotes": 182,
      "u_quote_exact": 181,
      "u_quote_near": 0,
      "u_quote_missing": 1,
      "u_name_not_in_thinking": 4,
      "uses": 48
    }
  },
  "per_pass_merge": {
    "pass1": {
      "calls": 11,
      "calls_ok": 11,
      "evidence": 17,
      "cognition": 54,
      "association": {
        "uses": 58,
        "located_source": 17,
        "candidates": 38,
        "not_found": 3
      },
      "merge_problems": {}
    },
    "pass2": {
      "calls": 11,
      "calls_ok": 11,
      "evidence": 16,
      "cognition": 54,
      "association": {
        "uses": 48,
        "located_source": 15,
        "candidates": 27,
        "not_found": 6
      },
      "merge_problems": {}
    }
  }
}
```

## 逐调用开销

| 调用 | 输入 | 末次思考 | 末次正文 | 含重试输出 | 秒 |
| --- | --- | --- | --- | --- | --- |
| pass1/new20c_13_w01 | 11646 | 19037 | 2797 | 21837 | 473.70 |
| pass1/new20c_13_w02 | 10828 | 9626 | 3292 | 12932 | 274.00 |
| pass1/new20c_13_w03 | 10063 | 15527 | 4733 | 20262 | 425.71 |
| pass1/new20c_13_w04 | 4818 | 7616 | 893 | 8511 | 203.41 |
| pass1/new20c_18_w01 | 10994 | 18081 | 3719 | 21802 | 463.14 |
| pass1/new20c_18_w02 | 10239 | 3708 | 2182 | 5893 | 129.66 |
| pass1/new20c_18_w03 | 12118 | 9507 | 4273 | 13782 | 286.11 |
| pass1/new20c_19_w01 | 10699 | 8149 | 2088 | 10239 | 234.39 |
| pass1/new20c_19_w02 | 13948 | 15649 | 3415 | 19067 | 408.41 |
| pass1/new20c_19_w03 | 10860 | 17022 | 2798 | 19822 | 437.00 |
| pass1/new20c_19_w04 | 9597 | 16489 | 2507 | 18998 | 406.82 |
| pass2/new20c_13_w01 | 11646 | 14391 | 2537 | 16930 | 350.28 |
| pass2/new20c_13_w02 | 10828 | 3954 | 2766 | 6724 | 141.80 |
| pass2/new20c_13_w03 | 10063 | 16364 | 4105 | 20469 | 408.52 |
| pass2/new20c_13_w04 | 4818 | 4946 | 785 | 5733 | 139.29 |
| pass2/new20c_18_w01 | 10994 | 14317 | 3597 | 17916 | 360.70 |
| pass2/new20c_18_w02 | 10239 | 3068 | 2055 | 5125 | 113.10 |
| pass2/new20c_18_w03 | 12118 | 13739 | 3821 | 17562 | 348.57 |
| pass2/new20c_19_w01 | 10699 | 11809 | 2437 | 14248 | 308.88 |
| pass2/new20c_19_w02 | 13948 | 15008 | 3133 | 18143 | 380.29 |
| pass2/new20c_19_w03 | 10860 | 10229 | 2630 | 12862 | 273.11 |
| pass2/new20c_19_w04 | 9597 | 10709 | 2515 | 13226 | 274.77 |

| MTP 接受率 | 双副本 KV 峰值 | 双副本 KV 均值 |
| --- | --- | --- |
| 0.81 | [0.22777017783857734, 0.2175102599179206] | [0.17575090703622198, 0.13933563314102182] |

## 停服

四卡空闲读数 0 / 0 / 0 / 0 MiB，和加载前一致。原四卡作业保留。
