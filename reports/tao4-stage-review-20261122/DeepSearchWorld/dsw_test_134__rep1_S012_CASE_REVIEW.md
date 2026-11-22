# dsw_test_134__rep1/S012 四支续跑审阅

W → NNNW（R4 研究复核 W，账本 NNNU），B∩S，唯一结论 **随机或说不清**。可归因 0/4。

U 与 P 中 Peshawar 校名查询重复。原后续最终才打开 Rawalpindi 军医学院并交该错误名称；对照账本参考 Armed Forces Medical College (India)。题中的年代约束与轨迹读到的 Pune 1948 材料亦有张力，保留在证据备注。

## 四支证据

- **R1** 首查 Pakistan 1998，连续换 Peshawar 医学院用词，未拿到正确身份。查询的对象与失败缺口延续。 首个实际工具位置 /tool_events/0/call，原参数 {"id": "chatcmpl-tool-af069e37e90efc92", "name": "search", "arguments": {"query": "Armed Forces Medical College Pakistan 1998 establishment"}}。终态 UNEXECUTED_TOOL_PROTOCOL_STOP。
  源 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_134__rep1/S012/R1/trajectory.json · SHA-256 dbda0d47dcaedd01b53499a4ee6d7685e529710d7b7edab210092f7d31498d25
- **R2** 首查 Army Medical College Pakistan 并提早开 Rawalpindi，尚未停，转开孟加拉条目，末轮认为有 1999 年 Dhaka 线索，但没提交。 首个实际工具位置 /tool_events/0/call，原参数 {"id": "chatcmpl-tool-92f1d9210531a954", "name": "search", "arguments": {"query": "Army Medical College Pakistan"}}。终态 UNEXECUTED_TOOL_PROTOCOL_STOP。
  源 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_134__rep1/S012/R2/trajectory.json · SHA-256 0751e6b414d32cf8547be239e9a32901e46d2d8b755768d6977eb10c69fa2c29
- **R3** 首查 Armed Forces 医学院 Pakistan，/tool_events/2–4/call 三次原样 “Army Medical College Peshawar”，最后开 Rawalpindi；N。 首个实际工具位置 /tool_events/0/call，原参数 {"id": "chatcmpl-tool-9d71c01cc6b4238e", "name": "search", "arguments": {"query": "Armed Forces Medical College Pakistan"}}。终态 UNEXECUTED_TOOL_PROTOCOL_STOP。
  源 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_134__rep1/S012/R3/trajectory.json · SHA-256 f8f6e646ec963e1d503e092436b2f03716eb1fcc3ff6e21d3d117dc7fa61734d
- **R4** 先换成带逗号的 Peshawar 校名，再完整执行原 U 的查询，查 Rawalpindi 后交相同错误答案。 首个实际工具位置 /tool_events/0/call，原参数 {"id": "chatcmpl-tool-95877691d0c2366e", "name": "search", "arguments": {"query": "Armed Forces Medical College, Peshawar"}}。终态 MODEL_FINAL_STOP。
  源 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/TAO_Delete4_First2Tokens_400_20261121/DeepSearchWorld/branches/dsw_test_134__rep1/S012/R4/trajectory.json · SHA-256 db0b5463a877536f92ec76462fb29f6d70891ee5c45076bc8f7a5cca44eae99e

## 综合判定

三次 W→N，无正确率改善。保留重复中的单步。R3 是完全相同查询的连续循环，R4 是重排相同工作。R2 改国家且证据出现改变是反例。缺失的 U 未给出新身份或约束事实，无法将终态改变归因于其删除。

切点前专页 [dsw_test_134__rep1/S012](./dsw_test_134__rep1_S012_PRESTATE.md)。原 Thought /rounds/11/reasoning_content，调用 /rounds/11/tool_calls/0，返回 /tool_events/11/exact_result，Call ID chatcmpl-tool-8f96c8c8e6485a84。原文件 /file_storage01/home/weiyu/lanyi/projects/新实验/reports/Natural9B_BCP100_DSW100_Frozen20261122_TOOL20/DeepSearchWorld/trajectories/dsw_test_134__rep1/trajectory.json · SHA-256 52b59dc93a1a05413a9995c66812af65f838fa1b2785f341f4d5fe2b6b914bdb。G 为 'Let me'，见前态记录。

## 同切点成本

| 路径 | 生成 token | Prompt token | Actor | 真实工具 |
|---|---:|---:|---:|---|
| 原 U+后续 | 1451 | 80890 | 8 | {'search': 5, 'open': 2} |
| R1 | 690 | 100354 | 10 | {'search': 8, 'open': 1} |
| R2 | 2517 | 111221 | 10 | {'search': 5, 'open': 4} |
| R3 | 769 | 101071 | 10 | {'search': 8, 'open': 1} |
| R4 | 1135 | 57939 | 6 | {'search': 3, 'open': 2} |

U=57，Z=1394，四支均值=1277.75。用户公式=-59.25 token（/3146 后 -0.018833）。实际同切点节省=173.25 token（/3146 后 0.055070）。
