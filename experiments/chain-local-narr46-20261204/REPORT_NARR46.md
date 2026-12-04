链和账本的质量由 Claude 和用户对照参考稿评估；本报告只报运行、格式、记录规模和开销，程序疑点不等于错误。

# Narr v4.6 六条双遍效率报告

冻结文件、六条输入、驱动指纹和两项离线测试通过。窗口沿用 v4.5，12 个遍次组合的窗口行范围逐项一致。

## 冻结记录

```json
{
  "plan": {
    "CODEX_INSTRUCTION_NARR46.md": "04c2da6c9e24ac0e1711a4ca9e77dc7480a1ffdcd49ccad252a15989770dce1d",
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
    "PROMPT_V46_SYSTEM.md": "29cbdb232e1bbb1f753b7df28d1450fefabf871c0cd416514a042364f206c3bf",
    "make_prompt_v46.py": "af9255903fe9824b2b58f39807cd70d864273a18fe9b4cfa88debfbfc0f65373",
    "narr44.py": "654c7360ce41f26dfc707cdda4a746dfa2d6beb5a827eff6260dfd59dd681618",
    "narr46.py": "80e0cc35ca36dcd801d4611d8985bba8920b970dfe4c21dc2c2f64acc0052381",
    "stage_chain.py": "d282809dae998908552cdfc6f0ea496e6d16bc5d2880ed97c189f30841906368",
    "test_narr46.py": "c3ca6700c8ebc9eb8079b8095667b1475bd155691f1ce2af4065da2b0d6e8c4b"
  },
  "inputs": {
    "new20c_04.md": "7380b8606c7a4c075c6a8be0a1a5e35e406c290760263ccb5c4d8d5fc58adaf2",
    "new20c_08.md": "3161c3f875a2c2b68fa6172e82e325d33c99363025609293b40c13cb682c6cf7",
    "new20c_13.md": "e8ee11bba425936ad195e34efcf5343c2b4de8ba4e529f716e00d0bb590ace1c",
    "new20c_15.md": "e76c9c8457eee4f83394e5fce2124f68e4a44b59b12140ec54dd5ffa27e6f3df",
    "new20c_18.md": "9c96ddee0c2e94c2f47eea48dc395c93ffe8c600b53a274df24707a3caca6fbe",
    "new20c_19.md": "6727c73ca40ccb9965eaa9b86e0a9f793be906d49f409755d4563a561d53f078"
  },
  "manifest_sha256": "14b051de8536d1288da8e5473f372f1a6c83b7b3423e96afe10faf0ee60f3331",
  "preview_sha256": "8d04e0f4dd094ef596b2b77986dd736872701c65519aa99e8ce453ae0513d2d8",
  "jobs_sha256": "e710f46a55e23663718082ede719ad6bd4a4b89bcea63340a062781901983be8",
  "driver": {
    "run_narr46.py": "8f7e1601cf0249a07a5e6ab653564ce177f6fa07fec80a1ca14ab2e5498f5bed",
    "request_narr46.py": "fe4c972832f183f69c5b2ff481c3cf42958c16c127689a2bfdc860a10d53539b",
    "report_narr46.py": "2de2eef6cb5feab4f990d1e9410841d346345d320a06478e1130a66e2460ce29",
    "report_narr46_metrics.py": "0c1593a9374bdcf2aac27e053de6758bc3069b085ee4a1f9ef2b9f2aad8658ed",
    "service_backend_narr46.py": "30d01ab1cf35f66f128d6c576a839e6e096b5acf4d9e5fd2dc0742cbf770af42",
    "client_relay_narr46.py": "49882358f14dff2adda76e47d5e6ad3115f9a42dd0a1cd64848be17b1388c320",
    "relay_narr46.py": "d05159c4f1eb115d48b81eee77f4d0b25d8d841588e0548af7e0e0689cc35c04",
    "serve_narr46.sh": "8c39c438baf1c0e988672bcf3585f094a3e33145065529631a1b7d0e71584b90",
    "smoke_narr46.py": "c8d516ce74c666b77266b47fd0f40eb77876459c5114374e3bcc8f4bcae233da",
    "stop_narr46.py": "ce363fa31db0c1c8b5d9e9bc4d7789a91f6d8a06a43728373b4886751d296135"
  },
  "selection": "window:40000:6",
  "calls_per_pass": 18,
  "selection_origin": "v4.5 frozen window, exact 36 same-window baseline matches",
  "windows": {
    "new20c_04": [
      "1-1"
    ],
    "new20c_08": [
      "1-2",
      "3-5",
      "6-9",
      "10-14",
      "15-18"
    ],
    "new20c_13": [
      "1-5",
      "6-11",
      "12-17",
      "18-19"
    ],
    "new20c_15": [
      "1-1"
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

## 同六条、同窗口的效率对照

v4.5 墙钟为同一批 36 个窗口从最早发出到最晚结束的跨度，包含原试验其余窗口共享队列的影响。v4.6 墙钟为本轮 36 个窗口的正式派发跨度。思考与正文分别用服务端字段或同模型分词器回查，总输出含重试。

| 指标 | v4.5 | v4.6 | 差值 |
| --- | --- | --- | --- |
| 每遍调用 | {'pass1': 18, 'pass2': 18} | {'pass1': 18, 'pass2': 18} | — |
| 输入 token | 391204 | 365942 | -25262 |
| 思考 token | 746957 | 383858 | -363099 |
| 末次有效正文 token | 134266 | 118044 | -16222 |
| 含重试总输出 token | 882485 | 501992 | -380493 |
| 思考占总输出 | 0.85 | 0.76 | -0.08 |
| 墙钟秒 | 2985.36 | 652.90 | -2332.46 |
| 单轨迹单遍平均秒 | 1808.57 | 454.20 | -1354.37 |
| 单轨迹单遍中位秒 | 1949.50 | 502.11 | -1447.39 |
| 首答有效数 | 35 | 36 | 1 |
| 靠修复通过的尝试 | 0 | 0 | 0 |
| 重试次数 | 1 | 0 | -1 |
| 截断次数 | 0 | 0 | 0 |
| 最终失败窗口 | 0 | 0 | 0 |
| 缺失行 | 0 | 0 | 0 |
| 单次思考 token 最小/中位/最大 | {'minimum': 4377, 'median': 21255, 'maximum': 29136} | {'minimum': 1045, 'median': 10298.0, 'maximum': 20950} | — |

| 重试原因 | 次数 |
| --- | --- |
| 无 | 0 |

| 最终失败窗口 | 涉及行 | 原因 |
| --- | --- | --- |
| 无 | — | — |

## 每条轨迹、每遍的开销和记录计数

| 轨迹 | 遍 | 版本 | 调用 | 输入 | 思考 | 末次有效正文 | 总输出 | 墙钟秒 | 证据 | 认知 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| new20c_04 | pass1 | v45 | 1 | 7832 | 15046 | 3716 | 18764 | 491.89 | 8 | 21 |
| new20c_04 | pass1 | v46 | 1 | 7430 | 7084 | 2005 | 9091 | 195.25 | 3 | 2 |
| new20c_04 | pass2 | v45 | 1 | 7832 | 27814 | 5588 | 33403 | 798.03 | 8 | 34 |
| new20c_04 | pass2 | v46 | 1 | 7430 | 5543 | 2194 | 7739 | 176.83 | 3 | 4 |
| new20c_08 | pass1 | v45 | 5 | 53733 | 106756 | 20130 | 126895 | 2603.14 | 25 | 149 |
| new20c_08 | pass1 | v46 | 5 | 51612 | 42821 | 16272 | 59104 | 578.05 | 35 | 17 |
| new20c_08 | pass2 | v45 | 5 | 53733 | 94808 | 19273 | 114106 | 2578.48 | 21 | 142 |
| new20c_08 | pass2 | v46 | 5 | 51612 | 55819 | 13938 | 69769 | 630.08 | 30 | 17 |
| new20c_13 | pass1 | v45 | 4 | 35624 | 62517 | 9715 | 72243 | 1963.61 | 11 | 36 |
| new20c_13 | pass1 | v46 | 4 | 33887 | 41262 | 14758 | 56037 | 626.23 | 23 | 20 |
| new20c_13 | pass2 | v45 | 4 | 35624 | 68723 | 10344 | 79074 | 1935.40 | 12 | 37 |
| new20c_13 | pass2 | v46 | 4 | 33887 | 45196 | 14186 | 59390 | 652.00 | 29 | 18 |
| new20c_15 | pass1 | v45 | 1 | 18058 | 28299 | 4962 | 33266 | 973.52 | 16 | 31 |
| new20c_15 | pass1 | v46 | 1 | 17656 | 8495 | 2227 | 10723 | 268.72 | 5 | 3 |
| new20c_15 | pass2 | v45 | 1 | 18058 | 27021 | 5747 | 32770 | 974.56 | 8 | 46 |
| new20c_15 | pass2 | v46 | 1 | 17656 | 6781 | 1846 | 8629 | 212.22 | 4 | 3 |
| new20c_18 | pass1 | v45 | 3 | 41900 | 62796 | 12441 | 76428 | 2039.75 | 21 | 65 |
| new20c_18 | pass1 | v46 | 3 | 30750 | 30367 | 9050 | 39423 | 453.86 | 4 | 18 |
| new20c_18 | pass2 | v45 | 3 | 32084 | 60196 | 11405 | 71605 | 1695.73 | 14 | 58 |
| new20c_18 | pass2 | v46 | 3 | 30750 | 37240 | 12293 | 49544 | 466.67 | 24 | 18 |
| new20c_19 | pass1 | v45 | 4 | 43363 | 97330 | 16245 | 113586 | 2713.83 | 52 | 70 |
| new20c_19 | pass1 | v46 | 4 | 41636 | 50653 | 15412 | 66074 | 537.55 | 38 | 18 |
| new20c_19 | pass2 | v45 | 4 | 43363 | 95651 | 14700 | 110345 | 2934.90 | 34 | 59 |
| new20c_19 | pass2 | v46 | 4 | 41636 | 52597 | 13863 | 66469 | 652.89 | 30 | 18 |

| 遍 | v4.5 证据 | v4.6 证据 | v4.5 认知 | v4.6 认知 |
| --- | --- | --- | --- | --- |
| pass1 | 133 | 108 | 372 | 78 |
| pass2 | 97 | 120 | 376 | 78 |

## 两遍差异，第二遍减第一遍

| 轨迹 | 证据数差 | 认知数差 | 输入 token 差 | 思考 token 差 | 总输出 token 差 | 用时秒差 |
| --- | --- | --- | --- | --- | --- | --- |
| new20c_04 | 0 | 2 | 0 | -1541 | -1352 | -18.42 |
| new20c_08 | -5 | 0 | 0 | 12998 | 10665 | 52.04 |
| new20c_13 | 6 | -2 | 0 | 3934 | 3353 | 25.76 |
| new20c_15 | -1 | 0 | 0 | -1714 | -2094 | -56.49 |
| new20c_18 | 20 | 0 | 0 | 6873 | 10121 | 12.82 |
| new20c_19 | -8 | 0 | 0 | 1944 | 395 | 115.34 |

## 关联与程序核对

```json
{
  "per_pass_totals": {
    "pass1": {
      "rows_expected": 75,
      "rows_present": 75,
      "rows_missing": 0,
      "rows_extra": 0,
      "targets": 75,
      "evidence": 108,
      "understanding": 78,
      "bad_need": 0,
      "plan_quotes": 167,
      "plan_quote_missing": 13,
      "why_borrows_query": 1,
      "evidence_doc_not_returned_here": 0,
      "evidence_on_old_doc": 0,
      "evidence_no_quote": 0,
      "evidence_quotes": 268,
      "evidence_quote_exact": 266,
      "evidence_quote_near": 0,
      "evidence_quote_missing": 2,
      "evidence_name_not_in_doc": 65,
      "u_on_empty_segment": 0,
      "u_no_quote": 6,
      "u_quotes": 273,
      "u_quote_exact": 272,
      "u_quote_near": 0,
      "u_quote_missing": 1,
      "u_name_not_in_thinking": 10,
      "uses": 66
    },
    "pass2": {
      "rows_expected": 75,
      "rows_present": 75,
      "rows_missing": 0,
      "rows_extra": 0,
      "targets": 75,
      "evidence": 120,
      "understanding": 78,
      "bad_need": 0,
      "plan_quotes": 147,
      "plan_quote_missing": 5,
      "why_borrows_query": 1,
      "evidence_doc_not_returned_here": 0,
      "evidence_on_old_doc": 0,
      "evidence_no_quote": 0,
      "evidence_quotes": 252,
      "evidence_quote_exact": 251,
      "evidence_quote_near": 0,
      "evidence_quote_missing": 1,
      "evidence_name_not_in_doc": 88,
      "u_on_empty_segment": 0,
      "u_no_quote": 14,
      "u_quotes": 192,
      "u_quote_exact": 192,
      "u_quote_near": 0,
      "u_quote_missing": 0,
      "u_name_not_in_thinking": 11,
      "uses": 83
    }
  },
  "per_pass_merge": {
    "pass1": {
      "calls": 18,
      "calls_ok": 18,
      "evidence": 108,
      "cognition": 78,
      "association": {
        "uses": 66,
        "located_source": 41,
        "candidates": 25,
        "not_found": 0
      },
      "merge_problems": {
        "doc_leading_id": 13
      }
    },
    "pass2": {
      "calls": 18,
      "calls_ok": 18,
      "evidence": 120,
      "cognition": 78,
      "association": {
        "uses": 83,
        "located_source": 47,
        "candidates": 29,
        "not_found": 7
      },
      "merge_problems": {
        "doc_leading_id": 39
      }
    }
  }
}
```

| 轨迹 | 遍 | located_source | candidates | not_found | 程序疑点 | 合并疑点 |
| --- | --- | --- | --- | --- | --- | --- |
| new20c_04 | pass1 | 4 | 0 | 0 | 4 | 0 |
| new20c_04 | pass2 | 7 | 0 | 0 | 6 | 3 |
| new20c_08 | pass1 | 17 | 8 | 0 | 17 | 0 |
| new20c_08 | pass2 | 15 | 4 | 5 | 17 | 0 |
| new20c_13 | pass1 | 6 | 8 | 0 | 55 | 7 |
| new20c_13 | pass2 | 10 | 10 | 0 | 44 | 10 |
| new20c_15 | pass1 | 3 | 0 | 0 | 0 | 0 |
| new20c_15 | pass2 | 3 | 0 | 0 | 1 | 0 |
| new20c_18 | pass1 | 3 | 6 | 0 | 11 | 0 |
| new20c_18 | pass2 | 4 | 9 | 0 | 35 | 10 |
| new20c_19 | pass1 | 8 | 3 | 0 | 11 | 6 |
| new20c_19 | pass2 | 8 | 6 | 2 | 17 | 16 |

候选关联留在账本中，等待另行核验。

## 逐调用开销

| 调用 | 输入 | 末次思考 | 末次正文 | 含重试总输出 | 耗时秒 |
| --- | --- | --- | --- | --- | --- |
| pass1/new20c_04_w01 | 7430 | 7084 | 2005 | 9091 | 195.25 |
| pass1/new20c_08_w01 | 8730 | 8428 | 1534 | 9964 | 228.85 |
| pass1/new20c_08_w02 | 10691 | 7688 | 2097 | 9787 | 255.44 |
| pass1/new20c_08_w03 | 11292 | 9661 | 3351 | 13013 | 336.52 |
| pass1/new20c_08_w04 | 11545 | 4930 | 5640 | 10572 | 248.16 |
| pass1/new20c_08_w05 | 9354 | 12114 | 3650 | 15768 | 334.29 |
| pass1/new20c_13_w01 | 10779 | 12413 | 3349 | 15763 | 394.11 |
| pass1/new20c_13_w02 | 9961 | 14314 | 5119 | 19445 | 461.24 |
| pass1/new20c_13_w03 | 9196 | 13490 | 5266 | 18758 | 378.07 |
| pass1/new20c_13_w04 | 3951 | 1045 | 1024 | 2071 | 46.15 |
| pass1/new20c_15_w01 | 17656 | 8495 | 2227 | 10723 | 268.72 |
| pass1/new20c_18_w01 | 10127 | 15222 | 3813 | 19037 | 453.85 |
| pass1/new20c_18_w02 | 9372 | 8316 | 2472 | 10790 | 280.41 |
| pass1/new20c_18_w03 | 11251 | 6829 | 2765 | 9596 | 243.76 |
| pass1/new20c_19_w01 | 9832 | 9298 | 3376 | 12676 | 315.17 |
| pass1/new20c_19_w02 | 13081 | 14390 | 4193 | 18585 | 450.51 |
| pass1/new20c_19_w03 | 9993 | 17475 | 4786 | 22264 | 517.80 |
| pass1/new20c_19_w04 | 8730 | 9490 | 3057 | 12549 | 268.83 |
| pass2/new20c_04_w01 | 7430 | 5543 | 2194 | 7739 | 176.83 |
| pass2/new20c_08_w01 | 8730 | 3416 | 1361 | 4779 | 127.43 |
| pass2/new20c_08_w02 | 10691 | 9819 | 2435 | 12258 | 316.75 |
| pass2/new20c_08_w03 | 11292 | 6891 | 1964 | 8857 | 225.80 |
| pass2/new20c_08_w04 | 11545 | 20950 | 4998 | 25950 | 610.27 |
| pass2/new20c_08_w05 | 9354 | 14743 | 3180 | 17925 | 417.86 |
| pass2/new20c_13_w01 | 10779 | 13030 | 3748 | 16780 | 416.36 |
| pass2/new20c_13_w02 | 9961 | 14206 | 4291 | 18499 | 455.23 |
| pass2/new20c_13_w03 | 9196 | 14082 | 4988 | 19072 | 426.19 |
| pass2/new20c_13_w04 | 3951 | 3878 | 1159 | 5039 | 118.84 |
| pass2/new20c_15_w01 | 17656 | 6781 | 1846 | 8629 | 212.22 |
| pass2/new20c_18_w01 | 10127 | 12318 | 3769 | 16093 | 399.68 |
| pass2/new20c_18_w02 | 9372 | 10777 | 3581 | 14360 | 357.20 |
| pass2/new20c_18_w03 | 11251 | 14145 | 4943 | 19091 | 466.67 |
| pass2/new20c_19_w01 | 9832 | 8470 | 3742 | 12216 | 305.60 |
| pass2/new20c_19_w02 | 13081 | 17117 | 3119 | 20238 | 504.66 |
| pass2/new20c_19_w03 | 9993 | 14757 | 4268 | 19027 | 473.00 |
| pass2/new20c_19_w04 | 8730 | 12253 | 2734 | 14988 | 336.13 |

| MTP 接受率 | KV 峰值（双副本） | KV 均值（双副本） |
| --- | --- | --- |
| 0.83 | [0.2920656634746922, 0.292749658002736] | [0.1829187518398587, 0.2115534468129318] |

## 停服

四卡空闲读数 0 / 0 / 0 / 0 MiB，和加载前相同。原四卡分配保留。
