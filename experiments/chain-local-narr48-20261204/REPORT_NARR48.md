链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式、记录规模、引用核对、回查统计和开销，程序疑点不等于错误。

# Narr v4.8 B/C 独立证据提取效率报告

第一、二、四列一致性 True。A 原账本重算一致性 True。

冻结文件、三条输入、A 回执和离线测试均已核对。B/C 各 22 次，A 复用 v4.7 的 22 次历史调用。

## 冻结记录

```json
{
  "plan": {
    "CODEX_INSTRUCTION_NARR48.md": "b6fca56bc85c6ede9d1fd37357671d9b49231edc83763c1ab171b46ce50e469a",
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
    "PROMPT_NARR_V47.json": "48d5e94e4b003a48333dc151a6f460394433315a51a7678a2728d27a9cf8c33a",
    "PROMPT_NARR_V48B.json": "f226eb150128eaecadffd5d63408567c76dde7271371247097c50f3a10ec37bd",
    "PROMPT_NARR_V48C.json": "748ec340c8d598a3fa371d5c12cc0d1287ecc8fd164405e4d1376981309df03f",
    "PROMPT_V48B_SYSTEM.md": "b4e5da34e950152efaa9aa5ffc65534b53f38581cc30beda1d8b49c9e0ed6db7",
    "PROMPT_V48C_SYSTEM.md": "477d4d2b81af143988a5784f61fb91dc718026e1ad04e74e84e29d5125f97099",
    "PROMPT_V48_COMMON.md": "9e8f001605a691d333f68556eb4e24c6766dd04867f246612e78ec6230c54617",
    "make_prompt_v48.py": "1a8b11078f422d887f00c1bc515a8c88abef848afd5acaaf5570a97c9919adc9",
    "narr44.py": "654c7360ce41f26dfc707cdda4a746dfa2d6beb5a827eff6260dfd59dd681618",
    "narr47.py": "6e928f5409692f82ec1b1706d4575fedd3c1fbf9f88975aa397589837fb18b8f",
    "narr48.py": "131e4cb1103721d3cec32b68a569206d43b39fd607399fe8efb903895cf83fab",
    "stage_chain.py": "d282809dae998908552cdfc6f0ea496e6d16bc5d2880ed97c189f30841906368",
    "test_narr48.py": "5797352590df58a930d2707ac8b9f141b6816c28be28c14b0070f45192f2847e"
  },
  "inputs": {
    "new20c_13.md": "e8ee11bba425936ad195e34efcf5343c2b4de8ba4e529f716e00d0bb590ace1c",
    "new20c_18.md": "9c96ddee0c2e94c2f47eea48dc395c93ffe8c600b53a274df24707a3caca6fbe",
    "new20c_19.md": "6727c73ca40ccb9965eaa9b86e0a9f793be906d49f409755d4563a561d53f078"
  },
  "manifest_sha256": "14b051de8536d1288da8e5473f372f1a6c83b7b3423e96afe10faf0ee60f3331",
  "preview_sha256": "4dddbf3716efb99fdc5c69a649e48c734a6372b7706f8c174a1619d7c64639f7",
  "jobs_sha256": "f82f187835c8e6dd1e93058b12079f9b5ebdf6916c7157243a0e37a0d756cf21",
  "driver": {
    "run_narr48.py": "f53a42a2cfa6d1e7c4b149433d0a6f0c4499b52e1b4cce18260a243808e1f524",
    "request_narr48.py": "b0f13ac5280c95c32e92838819fb8a773a16dee7e7d9a8792c38c322107b62fb",
    "report_narr48.py": "b265d5447cfd6ffd8a5f21fd4519db98a02d5072334166cc495db3f094cf3a9a",
    "report_narr48_metrics.py": "3e405a1cc548b999189f3982717ed6adbda86327e593d3a47c01ff879c3b61fc",
    "service_backend_narr48.py": "1a22e98315d6bc9bc81894a4de0aa28719380ac070e8d702690acb5cba2afdac",
    "client_relay_narr48.py": "d01659aa7261c1fabdf6e39a35995ca67b4568a5380a1e798461f8fd1086f111",
    "relay_narr48.py": "d8b36b60ac799965694fd0d64e9a08884cd146ece02db139e71c5b9722c4f8e2",
    "serve_narr48.sh": "53c890d9d169151f1b1adb1f1501c97add7cd16b7fe4d5e9719c4ac7ccb02121",
    "smoke_narr48.py": "d357c1856edb5a16566b92574ecf27158a1444871546915daebb7f038634fdba",
    "stop_narr48.py": "f1441f51a16dae77b1f88abd812c05208a314cb73906d51a18218755dd6f6d02"
  },
  "selection": "window:40000:6 (from v4.7, fixed row ranges)",
  "calls_per_config_per_pass": 11,
  "system_chars": {
    "B": 1761,
    "C": 1867
  },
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
  "baseline_files": {
    "FROZEN_NARR47.json": "9fc6ef43e2d09fbd3aca269c49f7e1dced1547e83e9d886fb8ab54e35da4f36a",
    "JOBS.jsonl": "e9c52999fc94128addc62ea9ec0864b0ed9e46b65bde316ff592748f17efe46b",
    "OUT/LEDGERS/pass1/new20c_13.json": "4d5836986272bc7a07c6b61a975ef4c19132877c77040bc8cc571f9edaba978b",
    "OUT/LEDGERS/pass1/new20c_18.json": "6ef4d9f21cac88dc030de96ef1189649abfa429906f24334562b9eaa073182ec",
    "OUT/LEDGERS/pass1/new20c_19.json": "2794806b492e69a1f0ae100017c83345e20c723714f80295673c148a356a8676",
    "OUT/LEDGERS/pass2/new20c_13.json": "94691d77f4c3964dae1651ea8355dfce15903b43520d341c5ea4cb0d11f57335",
    "OUT/LEDGERS/pass2/new20c_18.json": "be0108de31375fedadd22913ae39851dacdd0ae5e4b9226b97abbbd853539eac",
    "OUT/LEDGERS/pass2/new20c_19.json": "38c45313381358fcf87967da7b216f3be27106d41469cedaada4c1c14cd03eee",
    "RAW47/pass1/new20c_13_w01.json": "812152f587ae0ff4b89f286587a1df8fd5158a4f9b39d3fdfaf56ebcac18000a",
    "RAW47/pass1/new20c_13_w02.json": "20b30b92b19670ed82d845cf60820850b38716c0866ade648e32616848c8728e",
    "RAW47/pass1/new20c_13_w03.json": "a02ffd41d06528bd785bbd41317ef66c4b55962a97a4f4cffe1e8c456a750015",
    "RAW47/pass1/new20c_13_w04.json": "6a38f72c347443347255a6587a0439ee9ad175302381c72bd7040356a00009e5",
    "RAW47/pass1/new20c_18_w01.json": "aeaa57b19580b2b2502d0282eb1d5c8f3a5f4cf94cf2359bac2dff6159399b2b",
    "RAW47/pass1/new20c_18_w02.json": "8eff5357073af2a9f6c01c91b40220fd8dab0f912dc4d6750fc4473131a8345b",
    "RAW47/pass1/new20c_18_w03.json": "6b50394c5fdede19a5f69fa49eeaa8632f0236f2f3181ab8ab387acb7bc40986",
    "RAW47/pass1/new20c_19_w01.json": "a6c21f9d2cac2cbaccdf7adfe5f6bcbaea535a25e892783f76e854a356e1c1af",
    "RAW47/pass1/new20c_19_w02.json": "b78dcca832d178fbc186116649c0e2b00461f40273ac4995dec8e6dbec0e5344",
    "RAW47/pass1/new20c_19_w03.json": "ffc45760a48ef13321430a890dd238b54c7b132ef96d722bd390e22987d98e1c",
    "RAW47/pass1/new20c_19_w04.json": "33d510293d8ecda97038e0e03d094d85cc3a634ab4000559333aeede3f95103d",
    "RAW47/pass2/new20c_13_w01.json": "74ef730ede0a3631f2bc11e98283f339a9e3600f408a11af019e843825aeadb1",
    "RAW47/pass2/new20c_13_w02.json": "e7f8b132725ccc5ea650f286928dafa8c8b5a172b85f23491f7596927dbff3bf",
    "RAW47/pass2/new20c_13_w03.json": "c9fc46d36f024102e69ace3a54c4224615045e5b8ef713aeadb9cb98aebef473",
    "RAW47/pass2/new20c_13_w04.json": "4950627f862555f895d7c45b23d2e7fa421192147c1f1e355cb513a448a94005",
    "RAW47/pass2/new20c_18_w01.json": "4984e5dd030a18f7ce553b7cbd5d776a34cd38463ca9765c9982e3ca9adf1cf6",
    "RAW47/pass2/new20c_18_w02.json": "6b20e507975e69269025f1bb52396622399760fdd41e925557d10704f4a478d3",
    "RAW47/pass2/new20c_18_w03.json": "5ef3c7be8097a31a7325612acf405233c96cb68fc347638b714fad5cacdb76dc",
    "RAW47/pass2/new20c_19_w01.json": "00029d16c35312cdcc84ad979f96c9bffe8a1764ea14c1b79cc6f5b08caf16eb",
    "RAW47/pass2/new20c_19_w02.json": "f0d8bcad664a5aa62a1d87286593a1c8ab027ce371ab8bd2f761f28316e94e24",
    "RAW47/pass2/new20c_19_w03.json": "3a7c1cde4af5ed34bc91f68b08f78861b66d55db81f80cb34aac46a522ff7a62",
    "RAW47/pass2/new20c_19_w04.json": "5f09fa16dcf1101b7e8cae54be78b081ced9e14f9cfeb9e9584e8c9a00d45ba5",
    "REPORT_NARR47.json": "ce11f1cb62fdbac48be5e42709dc71d48d93eb235b8de0159235c59b2a69c3bd"
  },
  "baseline_commit": "ee7ce5e9a22a20f2eedd63ad10f7017e253016da",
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

## A / B / C 开销与格式

A 每次产出四列，B 和 C 每次只产出第三列。此表不能用于判断完整 M2 的端到端成本。B/C 共用本轮队列，每组墙钟是最早发出至最后结束的跨度。

思考与正文分别取服务字段或同模型分词结果。总输出含重试，A 取 v4.7 报告。

| 指标 | A | B | C |
| --- | --- | --- | --- |
| calls | 22 | 22 | 22 |
| input_tokens | 231620 | 161054 | 162352 |
| reasoning_tokens | 258945 | 152490 | 142826 |
| final_json_text_tokens | 63078 | 16851 | 16051 |
| all_output_tokens | 322083 | 169388 | 158926 |
| wall_seconds | 473.71 | 411.08 | 470.05 |
| mean_trace_seconds | 420.56 | 308.37 | 315.14 |
| median_trace_seconds | 422.77 | 320.29 | 305.03 |
| first_valid | 22 | 22 | 22 |
| repaired_attempts | 1 | 0 | 0 |
| retries | 0 | 0 | 0 |
| truncations | 0 | 0 | 0 |
| missing_rows | 0 | 0 | 0 |

| 配置 | 思考占总输出 | 单次思考最小 | 中位 | 最大 | 最终失败 | 多出字段 | 字段顺序一致／证据条数 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0.80 | 3068 | 12774.00 | 19037 | 0 | 未记录 | — |
| B | 0.90 | 428 | 6087.50 | 18171 | 0 | 0 | 60 / 60 |
| C | 0.90 | 521 | 6356.50 | 14922 | 0 | 0 | 57 / 57 |

| 配置 | 重试原因 | 次数 |
| --- | --- | --- |
| B | 无 | 0 |
| C | 无 | 0 |

| 配置 | 最终失败窗口 | 涉及缺失行 | 原因 |
| --- | --- | --- | --- |
| B、C | 无 | — | — |

| 缺行窗口 | 行号 |
| --- | --- |
| 无 | — |

## 四套账本的证据、引用、关联和回查

| 版本 | evidence | evidence_needs_empty | rows_with_empty_evidence | evidence_doc_count | quotes | quote_exact | quote_near | quote_missing | evidence_on_old_doc | evidence_doc_not_returned_here |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_V47 | 33 | 2 | 88 | 33 | 92 | 92 | 0 | 0 | 0 | 0 |
| A_V47_RAW | 33 | 2 | 88 | 33 | 92 | 92 | 0 | 0 | 0 | 0 |
| B | 60 | 1 | 75 | 59 | 180 | 179 | 1 | 0 | 0 | 2 |
| C | 57 | 1 | 77 | 54 | 153 | 152 | 1 | 0 | 0 | 0 |

| 版本 | located_source | candidates | not_found | raw_candidates | raw_not_found | raw_no_terms |
| --- | --- | --- | --- | --- | --- | --- |
| A_V47 | 32 | 65 | 9 | 未记录 | 未记录 | 未记录 |
| A_V47_RAW | 32 | 65 | 9 | 98 | 1 | 7 |
| B | 32 | 60 | 14 | 98 | 1 | 7 |
| C | 32 | 72 | 2 | 98 | 1 | 7 |

原始材料回查是字符串检索，供回查使用。

## 逐轨迹、逐遍计数

| 版本 | 轨迹 | 遍 | evidence | evidence_needs_empty | rows_with_empty_evidence | evidence_doc_count | quotes | quote_exact | quote_near | quote_missing | evidence_on_old_doc | evidence_doc_not_returned_here | located_source | candidates | not_found | raw_candidates | raw_not_found | raw_no_terms | 疑点按类型 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_V47 | new20c_13 | pass1 | 4 | 0 | 15 | 4 | 9 | 9 | 0 | 0 | 0 | 0 | 6 | 15 | 0 | 未记录 | 未记录 | 未记录 | {'evidence_name_not_in_doc': 1, 'u_name_not_in_thinking': 1} |
| A_V47 | new20c_13 | pass2 | 3 | 0 | 16 | 3 | 6 | 6 | 0 | 0 | 0 | 0 | 5 | 3 | 1 | 未记录 | 未记录 | 未记录 | {'why_borrows_query': 2, 'u_name_not_in_thinking': 1} |
| A_V47 | new20c_18 | pass1 | 3 | 0 | 16 | 3 | 12 | 12 | 0 | 0 | 0 | 0 | 5 | 13 | 3 | 未记录 | 未记录 | 未记录 | {'u_name_not_in_thinking': 3} |
| A_V47 | new20c_18 | pass2 | 3 | 0 | 16 | 3 | 12 | 12 | 0 | 0 | 0 | 0 | 4 | 16 | 5 | 未记录 | 未记录 | 未记录 | {'evidence_name_not_in_doc': 1, 'u_name_not_in_thinking': 3, 'u_quote_missing': 1, 'why_borrows_query': 1} |
| A_V47 | new20c_19 | pass1 | 10 | 0 | 12 | 10 | 27 | 27 | 0 | 0 | 0 | 0 | 6 | 10 | 0 | 未记录 | 未记录 | 未记录 | {'evidence_name_not_in_doc': 4} |
| A_V47 | new20c_19 | pass2 | 10 | 2 | 13 | 10 | 26 | 26 | 0 | 0 | 0 | 0 | 6 | 8 | 0 | 未记录 | 未记录 | 未记录 | {'plan_quote_missing': 8} |
| A_V47_RAW | new20c_13 | pass1 | 4 | 0 | 15 | 4 | 9 | 9 | 0 | 0 | 0 | 0 | 6 | 15 | 0 | 21 | 0 | 0 | {'evidence_name_not_in_doc': 1, 'u_name_not_in_thinking': 1} |
| A_V47_RAW | new20c_13 | pass2 | 3 | 0 | 16 | 3 | 6 | 6 | 0 | 0 | 0 | 0 | 5 | 3 | 1 | 9 | 0 | 0 | {'why_borrows_query': 2, 'u_name_not_in_thinking': 1} |
| A_V47_RAW | new20c_18 | pass1 | 3 | 0 | 16 | 3 | 12 | 12 | 0 | 0 | 0 | 0 | 5 | 13 | 3 | 18 | 0 | 3 | {'u_name_not_in_thinking': 3} |
| A_V47_RAW | new20c_18 | pass2 | 3 | 0 | 16 | 3 | 12 | 12 | 0 | 0 | 0 | 0 | 4 | 16 | 5 | 20 | 1 | 4 | {'evidence_name_not_in_doc': 1, 'u_name_not_in_thinking': 3, 'u_quote_missing': 1, 'why_borrows_query': 1} |
| A_V47_RAW | new20c_19 | pass1 | 10 | 0 | 12 | 10 | 27 | 27 | 0 | 0 | 0 | 0 | 6 | 10 | 0 | 16 | 0 | 0 | {'evidence_name_not_in_doc': 4} |
| A_V47_RAW | new20c_19 | pass2 | 10 | 2 | 13 | 10 | 26 | 26 | 0 | 0 | 0 | 0 | 6 | 8 | 0 | 14 | 0 | 0 | {'plan_quote_missing': 8} |
| B | new20c_13 | pass1 | 8 | 0 | 12 | 8 | 19 | 19 | 0 | 0 | 0 | 1 | 6 | 4 | 11 | 21 | 0 | 0 | {'evidence_name_not_in_doc': 4, 'evidence_doc_not_returned_here': 1, 'u_name_not_in_thinking': 1} |
| B | new20c_13 | pass2 | 6 | 0 | 14 | 5 | 22 | 22 | 0 | 0 | 0 | 0 | 5 | 4 | 0 | 9 | 0 | 0 | {'evidence_name_not_in_doc': 3, 'why_borrows_query': 2, 'bad_need': 3, 'u_name_not_in_thinking': 1} |
| B | new20c_18 | pass1 | 3 | 0 | 16 | 3 | 13 | 12 | 1 | 0 | 0 | 0 | 5 | 13 | 3 | 18 | 0 | 3 | {'evidence_name_not_in_doc': 1, 'u_name_not_in_thinking': 3} |
| B | new20c_18 | pass2 | 5 | 1 | 14 | 5 | 25 | 25 | 0 | 0 | 0 | 0 | 4 | 21 | 0 | 20 | 1 | 4 | {'u_name_not_in_thinking': 3, 'u_quote_missing': 1, 'why_borrows_query': 1, 'bad_need': 1} |
| B | new20c_19 | pass1 | 19 | 0 | 9 | 19 | 53 | 53 | 0 | 0 | 0 | 1 | 6 | 10 | 0 | 16 | 0 | 0 | {'evidence_name_not_in_doc': 7, 'evidence_doc_not_returned_here': 1} |
| B | new20c_19 | pass2 | 19 | 0 | 10 | 19 | 48 | 48 | 0 | 0 | 0 | 0 | 6 | 8 | 0 | 14 | 0 | 0 | {'evidence_name_not_in_doc': 1, 'bad_need': 2, 'plan_quote_missing': 8} |
| C | new20c_13 | pass1 | 8 | 0 | 13 | 7 | 22 | 22 | 0 | 0 | 0 | 0 | 6 | 15 | 0 | 21 | 0 | 0 | {'evidence_name_not_in_doc': 4, 'bad_need': 5, 'u_name_not_in_thinking': 1} |
| C | new20c_13 | pass2 | 8 | 1 | 14 | 6 | 18 | 17 | 1 | 0 | 0 | 0 | 5 | 4 | 0 | 9 | 0 | 0 | {'evidence_name_not_in_doc': 5, 'why_borrows_query': 2, 'bad_need': 3, 'u_name_not_in_thinking': 1} |
| C | new20c_18 | pass1 | 3 | 0 | 16 | 3 | 15 | 15 | 0 | 0 | 0 | 0 | 5 | 14 | 2 | 18 | 0 | 3 | {'u_name_not_in_thinking': 3} |
| C | new20c_18 | pass2 | 3 | 0 | 16 | 3 | 15 | 15 | 0 | 0 | 0 | 0 | 4 | 21 | 0 | 20 | 1 | 4 | {'u_name_not_in_thinking': 3, 'u_quote_missing': 1, 'why_borrows_query': 1} |
| C | new20c_19 | pass1 | 14 | 0 | 11 | 14 | 32 | 32 | 0 | 0 | 0 | 0 | 6 | 10 | 0 | 16 | 0 | 0 | {'bad_need': 12, 'evidence_name_not_in_doc': 1} |
| C | new20c_19 | pass2 | 21 | 0 | 7 | 21 | 51 | 51 | 0 | 0 | 0 | 0 | 6 | 8 | 0 | 14 | 0 | 0 | {'evidence_name_not_in_doc': 3, 'bad_need': 8, 'plan_quote_missing': 8} |

| 版本 | 轨迹和遍次 | 输入 | 思考 | 末次有效正文 | 总输出 | 用时秒 |
| --- | --- | --- | --- | --- | --- | --- |
| A | pass1/new20c_13 | 37355 | 51806 | 11715 | 63542 | 473.70 |
| A | pass1/new20c_18 | 33351 | 31296 | 10174 | 41477 | 463.15 |
| A | pass1/new20c_19 | 45104 | 57309 | 10808 | 68126 | 437.01 |
| A | pass2/new20c_13 | 37355 | 39655 | 10193 | 49856 | 408.52 |
| A | pass2/new20c_18 | 33351 | 31124 | 9473 | 40603 | 360.70 |
| A | pass2/new20c_19 | 45104 | 47755 | 10715 | 58479 | 380.29 |
| B | pass1/new20c_13 | 25143 | 33972 | 2217 | 36198 | 411.08 |
| B | pass1/new20c_18 | 23826 | 9384 | 1554 | 10946 | 155.23 |
| B | pass1/new20c_19 | 31558 | 30084 | 4296 | 34388 | 312.55 |
| B | pass2/new20c_13 | 25143 | 26181 | 2162 | 28351 | 297.41 |
| B | pass2/new20c_18 | 23826 | 23643 | 2461 | 26110 | 345.92 |
| B | pass2/new20c_19 | 31558 | 29226 | 4161 | 33395 | 328.03 |
| C | pass1/new20c_13 | 25379 | 25950 | 2442 | 28401 | 300.80 |
| C | pass1/new20c_18 | 24003 | 12150 | 1625 | 13781 | 215.70 |
| C | pass1/new20c_19 | 31794 | 29876 | 3147 | 33031 | 309.27 |
| C | pass2/new20c_13 | 25379 | 24147 | 2188 | 26344 | 352.96 |
| C | pass2/new20c_18 | 24003 | 15794 | 1659 | 17459 | 242.09 |
| C | pass2/new20c_19 | 31794 | 34909 | 4990 | 39910 | 470.04 |

## 两遍差异，第二遍减第一遍

| 配置 | 轨迹 | 证据差 | 文档差 | 输入差 | 思考差 | 输出差 | 秒差 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | new20c_13 | -1 | -1 | 0 | -12151 | -13686 | -65.18 |
| A | new20c_18 | 0 | 0 | 0 | -172 | -874 | -102.44 |
| A | new20c_19 | 0 | 0 | 0 | -9554 | -9647 | -56.72 |
| B | new20c_13 | -2 | -3 | 0 | -7791 | -7847 | -113.66 |
| B | new20c_18 | 2 | 2 | 0 | 14259 | 15164 | 190.69 |
| B | new20c_19 | 0 | 0 | 0 | -858 | -993 | 15.48 |
| C | new20c_13 | 0 | -1 | 0 | -1803 | -2057 | 52.16 |
| C | new20c_18 | 0 | 0 | 0 | 3644 | 3678 | 26.39 |
| C | new20c_19 | 7 | 7 | 0 | 5033 | 6879 | 160.78 |

## B/C 逐调用开销

| 配置 | 调用 | 输入 | 末次思考 | 末次正文 | 含重试输出 | 秒 |
| --- | --- | --- | --- | --- | --- | --- |
| B | B/pass1/new20c_13_w01 | 8867 | 11912 | 625 | 12539 | 285.81 |
| B | B/pass1/new20c_13_w02 | 7916 | 18171 | 1023 | 19198 | 411.08 |
| B | B/pass1/new20c_13_w03 | 6244 | 3461 | 512 | 3975 | 89.93 |
| B | B/pass1/new20c_13_w04 | 2116 | 428 | 57 | 486 | 11.36 |
| B | B/pass1/new20c_18_w01 | 8397 | 5688 | 1262 | 6953 | 155.23 |
| B | B/pass1/new20c_18_w02 | 7600 | 1709 | 142 | 1853 | 42.63 |
| B | B/pass1/new20c_18_w03 | 7829 | 1987 | 150 | 2140 | 59.01 |
| B | B/pass1/new20c_19_w01 | 8062 | 12291 | 1734 | 14027 | 312.55 |
| B | B/pass1/new20c_19_w02 | 10989 | 10899 | 1535 | 12436 | 284.57 |
| B | B/pass1/new20c_19_w03 | 7452 | 4806 | 593 | 5401 | 126.23 |
| B | B/pass1/new20c_19_w04 | 5055 | 2088 | 434 | 2524 | 56.75 |
| B | B/pass2/new20c_13_w01 | 8867 | 10069 | 977 | 11049 | 259.05 |
| B | B/pass2/new20c_13_w02 | 7916 | 12156 | 494 | 12652 | 297.41 |
| B | B/pass2/new20c_13_w03 | 6244 | 3095 | 634 | 3731 | 82.92 |
| B | B/pass2/new20c_13_w04 | 2116 | 861 | 57 | 919 | 20.76 |
| B | B/pass2/new20c_18_w01 | 8397 | 14690 | 1608 | 16300 | 345.92 |
| B | B/pass2/new20c_18_w02 | 7600 | 1112 | 142 | 1256 | 30.58 |
| B | B/pass2/new20c_18_w03 | 7829 | 7841 | 711 | 8554 | 207.26 |
| B | B/pass2/new20c_19_w01 | 8062 | 9645 | 1870 | 11517 | 269.09 |
| B | B/pass2/new20c_19_w02 | 10989 | 10252 | 1274 | 11526 | 270.71 |
| B | B/pass2/new20c_19_w03 | 7452 | 6487 | 548 | 7038 | 162.80 |
| B | B/pass2/new20c_19_w04 | 5055 | 2842 | 469 | 3314 | 68.97 |
| C | C/pass1/new20c_13_w01 | 8926 | 10719 | 1157 | 11878 | 277.95 |
| C | C/pass1/new20c_13_w02 | 7975 | 8726 | 562 | 9291 | 226.80 |
| C | C/pass1/new20c_13_w03 | 6303 | 5984 | 666 | 6652 | 145.56 |
| C | C/pass1/new20c_13_w04 | 2175 | 521 | 57 | 580 | 14.18 |
| C | C/pass1/new20c_18_w01 | 8456 | 8621 | 1338 | 9961 | 215.70 |
| C | C/pass1/new20c_18_w02 | 7659 | 1547 | 142 | 1691 | 39.75 |
| C | C/pass1/new20c_18_w03 | 7888 | 1982 | 145 | 2129 | 57.16 |
| C | C/pass1/new20c_19_w01 | 8121 | 11257 | 1218 | 12478 | 291.23 |
| C | C/pass1/new20c_19_w02 | 11048 | 6729 | 887 | 7617 | 179.95 |
| C | C/pass1/new20c_19_w03 | 7511 | 8930 | 634 | 9566 | 212.35 |
| C | C/pass1/new20c_19_w04 | 5114 | 2960 | 408 | 3370 | 75.43 |
| C | C/pass2/new20c_13_w01 | 8926 | 14636 | 1093 | 15731 | 352.96 |
| C | C/pass2/new20c_13_w02 | 7975 | 4171 | 451 | 4624 | 106.61 |
| C | C/pass2/new20c_13_w03 | 6303 | 4515 | 587 | 5105 | 111.15 |
| C | C/pass2/new20c_13_w04 | 2175 | 825 | 57 | 884 | 21.34 |
| C | C/pass2/new20c_18_w01 | 8456 | 9888 | 1372 | 11262 | 242.09 |
| C | C/pass2/new20c_18_w02 | 7659 | 1396 | 142 | 1540 | 34.79 |
| C | C/pass2/new20c_18_w03 | 7888 | 4510 | 145 | 4657 | 114.01 |
| C | C/pass2/new20c_19_w01 | 8121 | 10092 | 1789 | 11883 | 280.67 |
| C | C/pass2/new20c_19_w02 | 11048 | 7869 | 1376 | 9247 | 210.42 |
| C | C/pass2/new20c_19_w03 | 7511 | 14922 | 1357 | 16284 | 328.64 |
| C | C/pass2/new20c_19_w04 | 5114 | 2026 | 468 | 2496 | 56.66 |

| B/C 整体墙钟秒 | MTP 接受率 | 双副本 KV 峰值 | 双副本 KV 均值 |
| --- | --- | --- | --- |
| 470.05 | 0.76 | [0.23529411764705888, 0.2455540355677155] | [0.13246094031247752, 0.14538183694530443] |

## 停服

四卡空闲读数 0 / 0 / 0 / 0 MiB，与启动前相同。原作业保留。
