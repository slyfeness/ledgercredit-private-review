链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式和开销，程序疑点不等于错误。

# Narr v4.4 运行与效率

方案、副本与 20 条输入校验通过。离线测试和驱动自检全部通过。正式调用 20 条 × 2 遍。

## 冻结记录

```json
{
  "plan": {
    "CODEX_INSTRUCTION_NARR44.md": "b49d8209d7f550b1c514fcbe561886b65d331d8580ee58440997a7d55a3169cf",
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
    "PROMPT_NARR_V44.json": "b69c1645254edddd5bb552d8f6bf783b158717a0ca2a8cd9e886d066f64bc363",
    "PROMPT_V44_SYSTEM.md": "7c6f01fdb11aa886358801a0fb83eb2a1127621d22a81b0626111525460b0589",
    "extract_needs_ref.py": "4b3ea82b32e8110a7e193ed7a3c326c0fe0800814b1b2a538cb20da9f55ce4a6",
    "make_prompt_v44.py": "94ee92e9838eb276e757c18df4d4219d97ea8bb0fe4d593da46341b8a551da84",
    "narr44.py": "654c7360ce41f26dfc707cdda4a746dfa2d6beb5a827eff6260dfd59dd681618",
    "stage_chain.py": "d282809dae998908552cdfc6f0ea496e6d16bc5d2880ed97c189f30841906368",
    "test_narr44.py": "911a617c5bd60e610528cf599570fb3a57b3d0c51b34e953e25ff11ef7be3199"
  },
  "inputs": {
    "new20c_01.md": "5d5e1826f81a1821bafc64358a86eae8c3c1a81abb81930271cd15069ec546ff",
    "new20c_02.md": "6aae6355d4bd8858af456767d4d0b2e78cb858ac39c556ae6e6d0f925fb93458",
    "new20c_03.md": "81f48d858dfb741adf234b13200f480e3eb1e363f45565a9ce1b24d3c0706863",
    "new20c_04.md": "7380b8606c7a4c075c6a8be0a1a5e35e406c290760263ccb5c4d8d5fc58adaf2",
    "new20c_05.md": "6a502232c93f029f52323642aa0e2ba76ffe8ee80ed50895f2bcf7922430f26a",
    "new20c_06.md": "38330f16783dc7e53b4c87c09446263b37ef2e6beb4f08722c38a73d20d2294c",
    "new20c_07.md": "2637e5409ef2e5f516c0ba276b6233ff5a2a09f13fcf14e368c79a72d5ece300",
    "new20c_08.md": "3161c3f875a2c2b68fa6172e82e325d33c99363025609293b40c13cb682c6cf7",
    "new20c_09.md": "0a3d3dfda38c08d35999bc1f94aa543e7a746dddd0464d14ce0703d4f7669d8c",
    "new20c_10.md": "247a2c4fcacb8dc8bfcc796fb1c1ce7081c5eda6fe442922dde3444f862fed5c",
    "new20c_11.md": "94d5de138127706c73e4a8de3e2b09d9ca4577719f8a56edf80cd048298d9e2c",
    "new20c_12.md": "e6f2b8028fd0754bee2538c040454a74e0730a3716847ec71086e658a81404ba",
    "new20c_13.md": "e8ee11bba425936ad195e34efcf5343c2b4de8ba4e529f716e00d0bb590ace1c",
    "new20c_14.md": "0685ef5b22bbf5ede066d618396d355532afde43500b1cddf0352c0dd7bb81b7",
    "new20c_15.md": "e76c9c8457eee4f83394e5fce2124f68e4a44b59b12140ec54dd5ffa27e6f3df",
    "new20c_16.md": "e85b23230ca681b803f8ec5dfc847a786e31004a2476a478d837ea3a78025a17",
    "new20c_17.md": "d158c4c8741a7fb00fc65edb4cf7e07a7c826fa3e320adc19a1d2a5dc9cb8aba",
    "new20c_18.md": "9c96ddee0c2e94c2f47eea48dc395c93ffe8c600b53a274df24707a3caca6fbe",
    "new20c_19.md": "6727c73ca40ccb9965eaa9b86e0a9f793be906d49f409755d4563a561d53f078",
    "new20c_20.md": "4a273cc79d9808a331dfd7cf2aa029522a74c2cf2a1afdc25e25d3fc996b0100"
  },
  "manifest_sha256": "14b051de8536d1288da8e5473f372f1a6c83b7b3423e96afe10faf0ee60f3331",
  "driver": {
    "run_narr44.py": "8116f81aa761f42056f64696f550349efb362d0878591e465b2643a5685d50b0",
    "request_narr44.py": "59ddfa95878fb0773aa0c46fb7aa8f8addb25331e0e6833c22ac0a2f833591d8",
    "report_narr44.py": "173aac17988e5eeba6dc0640f0a566ddb17c86088395f91d9736fff9be3a02fe",
    "serve_narr44.sh": "d233b97d534daed31a43f867243130f3fe1535443716a6312872b9bf37038069",
    "service_backend_narr44.py": "1b967a8236b3b2ff724a23bd60f5af53a689ec5106e70b93d374ed0a5d72e370",
    "relay_narr44.py": "6a364e59112b2c4832c3045ae2db02595b3ace0e59f687fd9a23e77e5afa5eae",
    "client_relay_narr44.py": "fc81ea347b00409c6c1d205a8cd1f5908e5052e114d73377de9b37e68d7ca56c",
    "smoke_narr44.py": "21dd39f039ca8306e1808c481d3078f628ab46f28457bbe65ca9d1aef7279df9",
    "stop_narr44.py": "56430c9d036dd1925822919a98152a4c5d931495f4d23a0d2cdeeac3f71507c2"
  },
  "configuration": {
    "job": 207439,
    "model": "Qwen3.8-27B",
    "replicas": 2,
    "tp": 2,
    "context": 98304,
    "mtp": 2,
    "cuda_graph_cap": 512,
    "thinking": true,
    "temperature": 0.6,
    "top_p": 0.95,
    "parallel_limit_per_replica": 12,
    "max_output": 49152
  }
}
```

## 格式与开销

| 调用 | 首答有效 | 修复后可解析尝试 | 重试 | 截断 | 最终有效 |
| --- | --- | --- | --- | --- | --- |
| 40 | 36 | 1 | 8 | 9 | 38 |

| 重试原因 | 次数 |
| --- | --- |
| finish_reason:length | 7 |
| json:JSONDecodeError_after_repair | 6 |
| json:no_object | 2 |

| 最终失败 | 原因 |
| --- | --- |
| narr/pass1/new20c_06 | finish_reason:length, json:JSONDecodeError_after_repair |
| narr/pass2/new20c_08 | finish_reason:length, json:JSONDecodeError_after_repair |

| 正式墙钟秒 | 输入 token | 思考 token | 正文 token | 总输出 token | 单条轨迹两遍累计秒（均值/中位） |
| --- | --- | --- | --- | --- | --- |
| 6028.59 | 1184892 | 1335787 | 290016 | 1625925 | 3052.33 / 2508.03 |

总量含全部有回执的尝试。思考与正文分别取服务端字段或同模型分词器复数，分词器口径可能与服务端总量略有差异。逐次拆分来源在 JSON。

| 调用 | 输入 token | 末次思考 token | 末次正文 token | 含重试总输出 token | 耗时秒 |
| --- | --- | --- | --- | --- | --- |
| narr/pass1/new20c_01 | 11185 | 28371 | 5173 | 33546 | 1170.36 |
| narr/pass2/new20c_01 | 11185 | 28125 | 5310 | 33437 | 1318.18 |
| narr/pass1/new20c_02 | 10172 | 7658 | 1238 | 8898 | 384.15 |
| narr/pass2/new20c_02 | 10172 | 5881 | 1102 | 6986 | 303.23 |
| narr/pass1/new20c_03 | 47063 | 27395 | 6147 | 33547 | 1400.08 |
| narr/pass2/new20c_03 | 47063 | 21283 | 6164 | 27446 | 1127.43 |
| narr/pass1/new20c_04 | 8719 | 20452 | 3900 | 24354 | 728.41 |
| narr/pass2/new20c_04 | 8719 | 18141 | 4756 | 22899 | 788.87 |
| narr/pass1/new20c_05 | 10905 | 23107 | 2662 | 25771 | 900.47 |
| narr/pass2/new20c_05 | 10905 | 20612 | 2725 | 23339 | 896.10 |
| narr/pass1/new20c_06 | 33905 | 48462 | 683 | 196608 | 6028.56 |
| narr/pass2/new20c_06 | 33905 | 36688 | 11859 | 97716 | 3459.10 |
| narr/pass1/new20c_07 | 16722 | 27784 | 7567 | 35350 | 1473.46 |
| narr/pass2/new20c_07 | 16722 | 34988 | 7126 | 42123 | 1735.64 |
| narr/pass1/new20c_08 | 40934 | 35107 | 11886 | 46997 | 1893.61 |
| narr/pass2/new20c_08 | 40934 | 34542 | 14609 | 158020 | 5232.92 |
| narr/pass1/new20c_09 | 17645 | 39725 | 9021 | 48746 | 1994.65 |
| narr/pass2/new20c_09 | 17645 | 31924 | 9275 | 41197 | 1652.36 |
| narr/pass1/new20c_10 | 36785 | 22181 | 6898 | 29080 | 1131.55 |
| narr/pass2/new20c_10 | 36785 | 33945 | 9728 | 43676 | 1782.76 |
| narr/pass1/new20c_11 | 11115 | 14302 | 2745 | 17048 | 726.89 |
| narr/pass2/new20c_11 | 11115 | 19215 | 2321 | 21534 | 923.14 |
| narr/pass1/new20c_12 | 10839 | 6623 | 1031 | 7656 | 332.85 |
| narr/pass2/new20c_12 | 10839 | 11702 | 1410 | 13114 | 548.09 |
| narr/pass1/new20c_13 | 26823 | 31946 | 9188 | 41136 | 1664.22 |
| narr/pass2/new20c_13 | 26823 | 32718 | 8480 | 41200 | 1672.97 |
| narr/pass1/new20c_14 | 15607 | 11439 | 2880 | 14322 | 577.44 |
| narr/pass2/new20c_14 | 15607 | 23546 | 3605 | 27153 | 1149.91 |
| narr/pass1/new20c_15 | 18931 | 21917 | 4331 | 26252 | 1092.93 |
| narr/pass2/new20c_15 | 18931 | 22187 | 3233 | 25423 | 1065.51 |
| narr/pass1/new20c_16 | 41166 | 34110 | 5529 | 39641 | 1519.07 |
| narr/pass2/new20c_16 | 41166 | 18241 | 6788 | 25031 | 943.76 |
| narr/pass1/new20c_17 | 12506 | 26155 | 4253 | 30410 | 1134.65 |
| narr/pass2/new20c_17 | 12506 | 28023 | 5104 | 33129 | 1314.22 |
| narr/pass1/new20c_18 | 26508 | 22014 | 7567 | 29592 | 1144.04 |
| narr/pass2/new20c_18 | 26508 | 29963 | 9827 | 39795 | 1592.94 |
| narr/pass1/new20c_19 | 34056 | 36822 | 11105 | 47929 | 1919.79 |
| narr/pass2/new20c_19 | 34056 | 36265 | 10056 | 95479 | 3403.80 |
| narr/pass1/new20c_20 | 14621 | 30401 | 6098 | 36501 | 1509.39 |
| narr/pass2/new20c_20 | 14621 | 28489 | 5354 | 33844 | 1409.05 |

## 服务端

| MTP 接受率 | 两副本 KV 峰值 | 两副本 KV 均值 |
| --- | --- | --- |
| 0.85 | [0.6443228454172367, 0.619015047879617] | [0.21363256604263534, 0.24319416036143512] |

## 程序核对

```json
{
  "pass1": {
    "rows_expected": 173,
    "rows_present": 153,
    "rows_missing": 20,
    "rows_extra": 0,
    "targets": 272,
    "targets_bad_need": 0,
    "evidence": 206,
    "evidence_bad_id": 0,
    "evidence_dup_id": 0,
    "evidence_bad_need": 0,
    "evidence_doc_not_returned_here": 4,
    "evidence_quote_exact": 201,
    "evidence_quote_near": 1,
    "evidence_quote_missing": 4,
    "evidence_seen_earlier": 1,
    "plan_quotes": 185,
    "plan_quote_missing": 0,
    "plan_from_bad": 0,
    "why_borrows_query": 1,
    "understanding": 528,
    "u_bad_act": 0,
    "u_bad_need": 0,
    "u_quote_exact": 523,
    "u_quote_near": 2,
    "u_quote_missing": 2,
    "u_no_quote": 0,
    "u_uses_unknown": 0,
    "u_uses_future": 0,
    "u_name_not_in_thinking": 29,
    "u_on_empty_segment": 0
  },
  "pass2": {
    "rows_expected": 173,
    "rows_present": 155,
    "rows_missing": 18,
    "rows_extra": 0,
    "targets": 286,
    "targets_bad_need": 0,
    "evidence": 233,
    "evidence_bad_id": 0,
    "evidence_dup_id": 0,
    "evidence_bad_need": 0,
    "evidence_doc_not_returned_here": 0,
    "evidence_quote_exact": 232,
    "evidence_quote_near": 0,
    "evidence_quote_missing": 1,
    "evidence_seen_earlier": 1,
    "plan_quotes": 187,
    "plan_quote_missing": 0,
    "plan_from_bad": 0,
    "why_borrows_query": 9,
    "understanding": 488,
    "u_bad_act": 0,
    "u_bad_need": 0,
    "u_quote_exact": 485,
    "u_quote_near": 1,
    "u_quote_missing": 1,
    "u_no_quote": 0,
    "u_uses_unknown": 0,
    "u_uses_future": 0,
    "u_name_not_in_thinking": 20,
    "u_on_empty_segment": 0
  }
}
```

| 轨迹 | 第一遍疑点 | 第二遍疑点 |
| --- | --- | --- |
| new20c_01 | 1 | 1 |
| new20c_02 | 0 | 0 |
| new20c_03 | 0 | 0 |
| new20c_04 | 0 | 1 |
| new20c_05 | 0 | 0 |
| new20c_06 | 20 | 0 |
| new20c_07 | 0 | 0 |
| new20c_08 | 6 | 18 |
| new20c_09 | 12 | 13 |
| new20c_10 | 4 | 2 |
| new20c_11 | 0 | 0 |
| new20c_12 | 1 | 1 |
| new20c_13 | 1 | 1 |
| new20c_14 | 0 | 0 |
| new20c_15 | 0 | 2 |
| new20c_16 | 1 | 9 |
| new20c_17 | 0 | 0 |
| new20c_18 | 15 | 2 |
| new20c_19 | 0 | 0 |
| new20c_20 | 0 | 0 |

| 遍 | leading_id | title | ambiguous | unknown |
| --- | --- | --- | --- | --- |
| pass1 | 0 | 0 | 0 | 0 |
| pass2 | 0 | 0 | 0 | 0 |

## 同轨迹、同遍次开销对照

v4.4 使用 NEEDS_REF，历史版本使用旧需求表或自行拆需求，需求条数不同。下表主对照只统计建链，拆需求的调用和开销在 JSON 单列。历史共享运行的整体墙钟与 GPU 指标无法拆到同一子集，完整运行回执单列于 JSON。

| 版本 | 轨迹 | 调用 | 首次有效 | 修复 | 重试 | 截断 | 最终有效 | 输入 token | 思考 token | 正文 token | 总输出 token | 平均秒 | 中位秒 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v2 | 20 | 40 | 40 | 3 | 0 | 0 | 40 | 848590 | 未记录 | 未记录 | 640802 | 546.53 | 439.25 |
| v4.4 对照 v2 | 20 | 40 | 36 | 1 | 8 | 9 | 38 | 1184892 | 1335787 | 290016 | 1625925 | 1526.16 | 1242.29 |
| v3 | 10 | 20 | 18 | 0 | 3 | 3 | 19 | 641778 | 643775 | 未记录 | 769429 | 1142.84 | 1004.38 |
| v4.4 对照 v3 | 10 | 20 | 17 | 0 | 7 | 8 | 18 | 833532 | 851809 | 186223 | 1038099 | 1911.80 | 1585.71 |
| v3-lite | 4 | 8 | 8 | 0 | 0 | 0 | 8 | 169430 | 180225 | 未记录 | 224149 | 705.70 | 717.57 |
| v4.4 对照 v3-lite | 4 | 8 | 6 | 0 | 4 | 5 | 7 | 314176 | 438471 | 77211 | 515713 | 2283.55 | 1668.59 |
| v4 自拆 | 20 | 40 | 40 | 0 | 0 | 0 | 40 | 894688 | 未记录 | 未记录 | 826038 | 716.03 | 718.51 |
| v4.4 对照 v4 自拆 | 20 | 40 | 36 | 1 | 8 | 9 | 38 | 1184892 | 1335787 | 290016 | 1625925 | 1526.16 | 1242.29 |
| v4.1 | 20 | 40 | 39 | 0 | 1 | 0 | 40 | 921154 | 773804 | 未记录 | 958169 | 921.45 | 967.54 |
| v4.4 对照 v4.1 | 20 | 40 | 36 | 1 | 8 | 9 | 38 | 1184892 | 1335787 | 290016 | 1625925 | 1526.16 | 1242.29 |
| v4.2 | 20 | 40 | 40 | 0 | 0 | 0 | 40 | 876832 | 740587 | 未记录 | 964318 | 947.00 | 976.39 |
| v4.4 对照 v4.2 | 20 | 40 | 36 | 1 | 8 | 9 | 38 | 1184892 | 1335787 | 290016 | 1625925 | 1526.16 | 1242.29 |
| v4.3 | 8 | 16 | 13 | 0 | 3 | 3 | 16 | 588252 | 600350 | 未记录 | 771772 | 1473.59 | 1313.23 |
| v4.4 对照 v4.3 | 8 | 16 | 13 | 1 | 5 | 6 | 15 | 641314 | 713669 | 154765 | 868501 | 2004.25 | 1658.29 |

| 历史版本 | system 字符数 | 同轨迹和遍次 | 另有拆需求调用 |
| --- | --- | --- | --- |
| v2 | 4153 | new20c_01/pass1, new20c_01/pass2, new20c_02/pass1, new20c_02/pass2, new20c_03/pass1, new20c_03/pass2, new20c_04/pass1, new20c_04/pass2, new20c_05/pass1, new20c_05/pass2, new20c_06/pass1, new20c_06/pass2, new20c_07/pass1, new20c_07/pass2, new20c_08/pass1, new20c_08/pass2, new20c_09/pass1, new20c_09/pass2, new20c_10/pass1, new20c_10/pass2, new20c_11/pass1, new20c_11/pass2, new20c_12/pass1, new20c_12/pass2, new20c_13/pass1, new20c_13/pass2, new20c_14/pass1, new20c_14/pass2, new20c_15/pass1, new20c_15/pass2, new20c_16/pass1, new20c_16/pass2, new20c_17/pass1, new20c_17/pass2, new20c_18/pass1, new20c_18/pass2, new20c_19/pass1, new20c_19/pass2, new20c_20/pass1, new20c_20/pass2 | 0 |
| v3 | 6870 | new20c_03/pass1, new20c_03/pass2, new20c_05/pass1, new20c_05/pass2, new20c_06/pass1, new20c_06/pass2, new20c_07/pass1, new20c_07/pass2, new20c_08/pass1, new20c_08/pass2, new20c_09/pass1, new20c_09/pass2, new20c_10/pass1, new20c_10/pass2, new20c_13/pass1, new20c_13/pass2, new20c_14/pass1, new20c_14/pass2, new20c_16/pass1, new20c_16/pass2 | 10 |
| v3-lite | 3651 | new20c_05/pass1, new20c_05/pass2, new20c_06/pass1, new20c_06/pass2, new20c_09/pass1, new20c_09/pass2, new20c_13/pass1, new20c_13/pass2 | 4 |
| v4 自拆 | 6652 | new20c_01/pass1, new20c_01/pass2, new20c_02/pass1, new20c_02/pass2, new20c_03/pass1, new20c_03/pass2, new20c_04/pass1, new20c_04/pass2, new20c_05/pass1, new20c_05/pass2, new20c_06/pass1, new20c_06/pass2, new20c_07/pass1, new20c_07/pass2, new20c_08/pass1, new20c_08/pass2, new20c_09/pass1, new20c_09/pass2, new20c_10/pass1, new20c_10/pass2, new20c_11/pass1, new20c_11/pass2, new20c_12/pass1, new20c_12/pass2, new20c_13/pass1, new20c_13/pass2, new20c_14/pass1, new20c_14/pass2, new20c_15/pass1, new20c_15/pass2, new20c_16/pass1, new20c_16/pass2, new20c_17/pass1, new20c_17/pass2, new20c_18/pass1, new20c_18/pass2, new20c_19/pass1, new20c_19/pass2, new20c_20/pass1, new20c_20/pass2 | 0 |
| v4.1 | 6207 | new20c_01/pass1, new20c_01/pass2, new20c_02/pass1, new20c_02/pass2, new20c_03/pass1, new20c_03/pass2, new20c_04/pass1, new20c_04/pass2, new20c_05/pass1, new20c_05/pass2, new20c_06/pass1, new20c_06/pass2, new20c_07/pass1, new20c_07/pass2, new20c_08/pass1, new20c_08/pass2, new20c_09/pass1, new20c_09/pass2, new20c_10/pass1, new20c_10/pass2, new20c_11/pass1, new20c_11/pass2, new20c_12/pass1, new20c_12/pass2, new20c_13/pass1, new20c_13/pass2, new20c_14/pass1, new20c_14/pass2, new20c_15/pass1, new20c_15/pass2, new20c_16/pass1, new20c_16/pass2, new20c_17/pass1, new20c_17/pass2, new20c_18/pass1, new20c_18/pass2, new20c_19/pass1, new20c_19/pass2, new20c_20/pass1, new20c_20/pass2 | 0 |
| v4.2 | 4627 | new20c_01/pass1, new20c_01/pass2, new20c_02/pass1, new20c_02/pass2, new20c_03/pass1, new20c_03/pass2, new20c_04/pass1, new20c_04/pass2, new20c_05/pass1, new20c_05/pass2, new20c_06/pass1, new20c_06/pass2, new20c_07/pass1, new20c_07/pass2, new20c_08/pass1, new20c_08/pass2, new20c_09/pass1, new20c_09/pass2, new20c_10/pass1, new20c_10/pass2, new20c_11/pass1, new20c_11/pass2, new20c_12/pass1, new20c_12/pass2, new20c_13/pass1, new20c_13/pass2, new20c_14/pass1, new20c_14/pass2, new20c_15/pass1, new20c_15/pass2, new20c_16/pass1, new20c_16/pass2, new20c_17/pass1, new20c_17/pass2, new20c_18/pass1, new20c_18/pass2, new20c_19/pass1, new20c_19/pass2, new20c_20/pass1, new20c_20/pass2 | 0 |
| v4.3 | 5866 | new20c_06/pass1, new20c_06/pass2, new20c_09/pass1, new20c_09/pass2, new20c_10/pass1, new20c_10/pass2, new20c_13/pass1, new20c_13/pass2, new20c_15/pass1, new20c_15/pass2, new20c_16/pass1, new20c_16/pass2, new20c_18/pass1, new20c_18/pass2, new20c_19/pass1, new20c_19/pass2 | 0 |

## 常驻服务

按本轮运行中的最新指示，实验结束后继续保留 207439.27 的 Qwen3.8 双 TP2 服务。两个副本均通过模型列表检查，推理队列为空。四卡继续承载已加载模型。

## 去掉固定输出上限的补跑

仅补跑原版最后一次仍截断的两个位置。保留 98,304 上下文与 512 token 余量。两份均首答有效、正常结束，补跑结果与原版对照分开统计。40 个位置现均有有效结果。

| 位置 | 输出上限 | 输入 token | 思考 token | 正文 token | 服务端总输出 | 秒 |
| --- | --- | --- | --- | --- | --- | --- |
| narr/pass1/new20c_06 | 63887 | 33905 | 38217 | 11886 | 50105 | 1324.58 |
| narr/pass2/new20c_08 | 56858 | 40934 | 37020 | 11951 | 48973 | 1376.46 |

补跑墙钟 1376.50 秒。
